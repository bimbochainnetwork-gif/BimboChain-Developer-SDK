import sys
import hashlib
import base58
from bimbo_sdk import BimboWallet, BimboClient

def file_to_proof_address(file_path: str) -> tuple[str, str]:
    """
    Calculeaza SHA-256 al oricarui fisier si il transforma intr-o adresa valida bm2c
    (Proof-of-Existence Burn Address).
    """
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha256.update(chunk)
    
    file_hash_hex = sha256.hexdigest()
    rip = hashlib.new("ripemd160", sha256.digest()).digest()
    addr_version = b"\x16" + rip
    addr_b58 = base58.b58encode_check(addr_version).decode("utf-8")
    proof_address = "bm2c" + addr_b58[1:36]
    return file_hash_hex, proof_address

def notarize_file(file_path: str, private_key_hex: str = None):
    file_hash, proof_addr = file_to_proof_address(file_path)
    client = BimboClient("https://bimbochain.com")
    state = client.get_wallet_state(proof_addr)

    print("==========================================")
    print("  BIMBO CHAIN BLOCKCHAIN NOTARY (PoE)")
    print("==========================================")
    print(f"File:          {file_path}")
    print(f"SHA-256 Hash:  {file_hash}")
    print(f"Proof Address: {proof_addr}")
    print(f"On-Chain Proof Balance: {state['balance']:.8f} BMC")

    if state["balance"] > 0:
        print("\n✅ VERIFIED: This exact file is ALREADY notarized on Bimbo Chain!")
        print(f"🔍 Verify on BimboScan: https://bimboscan.com")
        return

    if private_key_hex:
        wallet = BimboWallet(private_key_hex)
        print("\n⏳ Anchoring proof on-chain (sending 0.0001 BMC)...")
        status, res = client.send_bmc(wallet, proof_addr, 0.0001)
        print(f"Result ({status}): {res}")
    else:
        print("\nℹ️ To notarize this file, send 0.0001 BMC to the Proof Address above")
        print("   or run: python bimbo_notary.py <file> <YOUR_PRIVATE_KEY_HEX>")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python bimbo_notary.py <path_to_file> [optional_private_key_hex]")
        sys.exit(1)
    pk = sys.argv[2] if len(sys.argv) >= 3 else None
    notarize_file(sys.argv[1], pk)
