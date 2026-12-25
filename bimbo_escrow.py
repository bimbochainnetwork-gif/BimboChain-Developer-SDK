import sqlite3
from bimbo_sdk import BimboWallet, BimboClient, TX_FEE_BMC

DB_ESCROW = "bimbo_escrow.db"
NODE_URL = "https://bimbochain.com"

class BimboEscrowService:
    def __init__(self, db_path: str = DB_ESCROW):
        self.db_path = db_path
        self.client = BimboClient(NODE_URL)
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS escrows (
                deal_id TEXT PRIMARY KEY,
                buyer_addr TEXT,
                seller_addr TEXT,
                amount_bmc REAL,
                escrow_addr TEXT,
                escrow_privkey TEXT,
                status TEXT
            )
        """)
        conn.commit()
        conn.close()

    def create_deal(self, deal_id: str, buyer_addr: str, seller_addr: str, amount_bmc: float) -> str:
        """Genereaza o adresa temporara de Escrow pentru tranzactie."""
        wallet = BimboWallet()
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO escrows VALUES (?, ?, ?, ?, ?, ?, ?)",
            (deal_id, buyer_addr, seller_addr, amount_bmc, wallet.address, wallet.private_key, "AWAITING_DEPOSIT")
        )
        conn.commit()
        conn.close()
        return wallet.address

    def verify_deposit(self, deal_id: str) -> bool:
        """Verifica daca cumparatorul a depus suma + taxa de eliberare in adresa Escrow."""
        conn = sqlite3.connect(self.db_path)
        row = conn.execute("SELECT escrow_addr, amount_bmc, status FROM escrows WHERE deal_id = ?", (deal_id,)).fetchone()
        if not row:
            conn.close()
            raise ValueError("Deal not found")

        escrow_addr, amount_bmc, status = row
        state = self.client.get_wallet_state(escrow_addr)
        required_total = round(amount_bmc + TX_FEE_BMC, 8)

        if state["balance"] >= required_total and status == "AWAITING_DEPOSIT":
            conn.execute("UPDATE escrows SET status = 'FUNDED' WHERE deal_id = ?", (deal_id,))
            conn.commit()
            conn.close()
            return True
        conn.close()
        return status == "FUNDED"

    def release_to_seller(self, deal_id: str) -> tuple[int, dict]:
        """Elibereaza fondurile catre vanzator dupa confirmarea livrarii."""
        return self._settle_deal(deal_id, to_seller=True)

    def refund_to_buyer(self, deal_id: str) -> tuple[int, dict]:
        """Returneaza fondurile catre cumparator in caz de anulare."""
        return self._settle_deal(deal_id, to_seller=False)

    def _settle_deal(self, deal_id: str, to_seller: bool) -> tuple[int, dict]:
        conn = sqlite3.connect(self.db_path)
        row = conn.execute(
            "SELECT buyer_addr, seller_addr, amount_bmc, escrow_privkey, status FROM escrows WHERE deal_id = ?",
            (deal_id,)
        ).fetchone()
        if not row:
            conn.close()
            raise ValueError("Deal not found")

        buyer_addr, seller_addr, amount_bmc, privkey, status = row
        if status != "FUNDED":
            conn.close()
            raise ValueError(f"Cannot settle deal in status: {status}")

        escrow_wallet = BimboWallet(privkey)
        destination = seller_addr if to_seller else buyer_addr
        code, res = self.client.send_bmc(escrow_wallet, destination, amount_bmc)

        if code == 200:
            new_status = "RELEASED" if to_seller else "REFUNDED"
            conn.execute("UPDATE escrows SET status = ? WHERE deal_id = ?", (new_status, deal_id))
            conn.commit()
        conn.close()
        return code, res

if __name__ == "__main__":
    escrow = BimboEscrowService()
    addr = escrow.create_deal("DEAL-001", "bm2cBuyerAddress...", "bm2cSellerAddress...", 0.05)
    print(f"Escrow Address Created: {addr} (Deposit 0.0501 BMC to cover 0.0001 release fee)")
