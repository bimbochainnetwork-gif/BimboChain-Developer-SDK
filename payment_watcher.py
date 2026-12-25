import time
import requests
from bimbo_sdk import BimboClient

# Configurare monitorizare plati (Webhook Worker)
NODE_URL = "https://bimbochain.com"
CHECK_INTERVAL_SECONDS = 30

# Lista comenzilor active de monitorizat: {"address": "bm2c...", "expected": 0.05, "webhook": "https://site.com"}
ACTIVE_ORDERS = [
    {
        "order_id": "ORD-1001",
        "address": "bm2cOrderAddressHere...",
        "expected_bmc": 0.05,
        "webhook_url": "https://your-store.com",
        "paid": False
    }
]

def run_payment_watcher():
    client = BimboClient(NODE_URL)
    print(f"[Bimbo Payment Watcher] Monitoring {len(ACTIVE_ORDERS)} orders every {CHECK_INTERVAL_SECONDS}s...")

    while True:
        for order in ACTIVE_ORDERS:
            if order["paid"]:
                continue
            try:
                state = client.get_wallet_state(order["address"])
                if state["balance"] >= order["expected_bmc"]:
                    print(f"[PAID] Order {order['order_id']} confirmed! Received {state['balance']} BMC.")
                    order["paid"] = True
                    # Trimite notificare automata catre magazin/joc
                    if order.get("webhook_url"):
                        try:
                            requests.post(order["webhook_url"], json={
                                "order_id": order["order_id"],
                                "address": order["address"],
                                "received_bmc": state["balance"],
                                "status": "confirmed"
                            }, timeout=10)
                        except Exception as wh_err:
                            print(f"[WEBHOOK ERROR] {wh_err}")
            except Exception as e:
                print(f"[RPC ERROR] Checking {order['order_id']}: {e}")

        time.sleep(CHECK_INTERVAL_SECONDS)

if __name__ == "__main__":
    run_payment_watcher()
