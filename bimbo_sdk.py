import time
import hashlib
import requests
import ecdsa
import base58

DEFAULT_NODE_URL = "https://bimbochain.com"
TX_FEE_BMC = 0.00010000


class BimboWallet:
    """Genereaza portofele bm2c si semneaza tranzactii 100% offline."""

    def __init__(self, private_key_hex: str = None):
        if private_key_hex:
            clean_key = private_key_hex.strip().lower()
            self.sk = ecdsa.SigningKey.from_string(
                bytes.fromhex(clean_key), curve=ecdsa.SECP256k1
            )
        else:
            self.sk = ecdsa.SigningKey.generate(curve=ecdsa.SECP256k1)

        self.vk = self.sk.get_verifying_key()
        self.private_key = self.sk.to_string().hex()
        self.public_key = self.vk.to_string().hex()
        self.address = self._derive_address()

    def _derive_address(self) -> str:
        pub_bytes = b"\x04" + bytes.fromhex(self.public_key)
        sha = hashlib.sha256(pub_bytes).digest()
        rip = hashlib.new("ripemd160", sha).digest()
        addr_version = b"\x16" + rip
        addr_b58 = base58.b58encode_check(addr_version).decode("utf-8")
        return "bm2c" + addr_b58[1:36]

    def sign_transaction(self, to_address: str, amount_bmc: float, timestamp: int = None) -> dict:
        if not to_address.startswith("bm2c"):
            raise ValueError("Adresa destinatarului trebuie sa inceapa cu 'bm2c'")
        if amount_bmc <= 0:
            raise ValueError("Suma trebuie sa fie mai mare decat 0")

        ts = timestamp or int(time.time())
        msg = f"SEND:{self.address}:{to_address}:{amount_bmc}:{ts}"
        sig = self.sk.sign(msg.encode("utf-8"), hashfunc=hashlib.sha256).hex()

        return {
            "public_key": self.public_key,
            "signature": sig,
            "timestamp": ts,
            "to": to_address,
            "amount": amount_bmc,
        }


class BimboClient:
    """Client HTTP pentru interactiunea cu nodurile RPC Bimbo Chain."""

    def __init__(self, node_url: str = DEFAULT_NODE_URL):
        self.node_url = node_url.rstrip("/")

    def get_network_stats(self) -> dict:
        resp = requests.get(f"{self.node_url}/api/stats", timeout=10)
        resp.raise_for_status()
        return resp.json()

    def get_wallet_state(self, address: str) -> dict:
        resp = requests.get(
            f"{self.node_url}/api/wallet/state",
            params={"address": address.strip()},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        return {
            "address": address.strip(),
            "balance": float(data.get("balance", 0)),
            "pending": float(data.get("pending", 0)),
            "session_end": int(data.get("session_end", 0)),
        }

    def get_latest_blocks(self) -> list:
        resp = requests.get(f"{self.node_url}/api/latest-blocks", timeout=10)
        resp.raise_for_status()
        return resp.json()

    def get_blocks_range(self, start_height: int, end_height: int) -> list:
        resp = requests.get(
            f"{self.node_url}/api/blocks",
            params={"from": start_height, "to": end_height},
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json()

    def send_bmc(self, wallet: BimboWallet, to_address: str, amount_bmc: float) -> tuple:
        payload = wallet.sign_transaction(to_address, amount_bmc)
        resp = requests.post(f"{self.node_url}/api/wallet/send", json=payload, timeout=10)
        return resp.status_code, resp.json()
