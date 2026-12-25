import hmac
import hashlib
import requests

NODE_URL = "https://bimbochain.com"

def get_latest_block_hash(node_url: str = NODE_URL) -> tuple[int, str]:
    """Preia inaltimea si hash-ul celui mai recent bloc confirmat din Bimbo Chain."""
    res = requests.get(f"{node_url.rstrip('/')}/api/latest-blocks", timeout=10)
    res.raise_for_status()
    blocks = res.json()
    if not blocks:
        raise ValueError("No blocks returned from node")
    latest = blocks[0]
    return int(latest.get("index", 0)), str(latest.get("hash", ""))

def generate_provably_fair_roll(client_seed: str, nonce: int = 1, max_number: int = 100) -> dict:
    """
    Combina hash-ul ultimului bloc Bimbo Chain (server/chain entropy) cu client_seed
    pentru a genera un rezultat verificabil matematic (1 - max_number).
    """
    block_height, block_hash = get_latest_block_hash()
    message = f"{client_seed}:{nonce}".encode("utf-8")
    digest = hmac.new(block_hash.encode("utf-8"), message, hashlib.sha256).hexdigest()

    # Convertim primii 8 bytes din HMAC-SHA256 intr-un numar determinist
    roll_int = int(digest[:16], 16)
    result = (roll_int % max_number) + 1

    return {
        "block_height": block_height,
        "block_hash": block_hash,
        "client_seed": client_seed,
        "nonce": nonce,
        "hmac_sha256": digest,
        "result": result,
        "max_number": max_number
    }

if __name__ == "__main__":
    outcome = generate_provably_fair_roll(client_seed="player_alice_2026", nonce=1, max_number=100)
    print("=== BIMBO CHAIN PROVABLY FAIR VERIFICATION ===")
    for k, v in outcome.items():
        print(f"{k}: {v}")
