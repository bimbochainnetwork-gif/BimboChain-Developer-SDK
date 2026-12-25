import time
import sqlite3
from bimbo_sdk import BimboWallet, BimboClient

DB_SUBS = "bimbo_subscriptions.db"
NODE_URL = "https://bimbochain.com"
SECONDS_30_DAYS = 30 * 24 * 3600

class BimboSubscriptionManager:
    def __init__(self, monthly_price_bmc: float = 0.01, db_path: str = DB_SUBS):
        self.monthly_price_bmc = monthly_price_bmc
        self.db_path = db_path
        self.client = BimboClient(NODE_URL)
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subscribers (
                user_id TEXT PRIMARY KEY,
                deposit_address TEXT,
                private_key TEXT,
                cycles_paid INTEGER DEFAULT 0,
                expires_at INTEGER DEFAULT 0
            )
        """)
        conn.commit()
        conn.close()

    def register_subscriber(self, user_id: str) -> str:
        """Genereaza o adresa unica bm2c pentru platile recurente ale abonatului."""
        conn = sqlite3.connect(self.db_path)
        row = conn.execute("SELECT deposit_address FROM subscribers WHERE user_id = ?", (user_id,)).fetchone()
        if row:
            conn.close()
            return row[0]

        wallet = BimboWallet()
        conn.execute(
            "INSERT INTO subscribers (user_id, deposit_address, private_key, cycles_paid, expires_at) VALUES (?, ?, ?, 0, 0)",
            (user_id, wallet.address, wallet.private_key)
        )
        conn.commit()
        conn.close()
        return wallet.address

    def check_and_renew(self, user_id: str) -> dict:
        """Verifica soldul adresei abonatului si prelungeste abonamentul cu 30 de zile per ciclu platit."""
        conn = sqlite3.connect(self.db_path)
        row = conn.execute(
            "SELECT deposit_address, cycles_paid, expires_at FROM subscribers WHERE user_id = ?", (user_id,)
        ).fetchone()
        if not row:
            conn.close()
            raise ValueError("Subscriber not found")

        addr, cycles_paid, expires_at = row
        state = self.client.get_wallet_state(addr)
        total_cycles_funded = int(state["balance"] // self.monthly_price_bmc)

        now = int(time.time())
        if total_cycles_funded > cycles_paid:
            new_cycles = total_cycles_funded - cycles_paid
            base_time = max(expires_at, now)
            expires_at = base_time + (new_cycles * SECONDS_30_DAYS)
            cycles_paid = total_cycles_funded
            conn.execute(
                "UPDATE subscribers SET cycles_paid = ?, expires_at = ? WHERE user_id = ?",
                (cycles_paid, expires_at, user_id)
            )
            conn.commit()

        conn.close()
        return {
            "user_id": user_id,
            "deposit_address": addr,
            "active": expires_at > now,
            "expires_at": expires_at,
            "cycles_paid": cycles_paid,
            "monthly_price_bmc": self.monthly_price_bmc
        }

if __name__ == "__main__":
    mgr = BimboSubscriptionManager(monthly_price_bmc=0.01)
    addr = mgr.register_subscriber("user_101")
    print(f"Subscriber Address: {addr} | Monthly Price: 0.01 BMC")
    print("Status:", mgr.check_and_renew("user_101"))
