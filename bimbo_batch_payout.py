import csv
import time
from bimbo_sdk import BimboWallet, BimboClient, TX_FEE_BMC

NODE_URL = "https://bimbochain.com"

def run_batch_payout(private_key_hex: str, csv_path: str, delay_seconds: float = 1.5):
    """
    Citeste un fisier CSV cu coloanele: address,amount
    si trimite platile in masa pe Bimbo Chain Mainnet.
    """
    wallet = BimboWallet(private_key_hex)
    client = BimboClient(NODE_URL)

    recipients = []
    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            addr = row["address"].strip()
            amt = float(row["amount"])
            if addr.startswith("bm2c") and amt > 0:
                recipients.append((addr, amt))

    total_needed = sum(amt + TX_FEE_BMC for _, amt in recipients)
    state = client.get_wallet_state(wallet.address)
    print(f"Sender: {wallet.address} | Balance: {state['balance']:.8f} BMC")
    print(f"Recipients: {len(recipients)} | Total Required (incl. fees): {total_needed:.8f} BMC\n")

    if state["balance"] < total_needed:
        print("❌ Insufficient balance for full batch payout.")
        return

    for idx, (to_addr, amt) in enumerate(recipients, 1):
        code, res = client.send_bmc(wallet, to_addr, amt)
        status = "✅ OK" if code == 200 else f"❌ ERR ({res})"
        print(f"[{idx}/{len(recipients)}] {to_addr} -> {amt:.8f} BMC | {status}")
        time.sleep(delay_seconds)

if __name__ == "__main__":
    print("Usage: Import run_batch_payout(private_key, 'payouts.csv') in your backend script.")
