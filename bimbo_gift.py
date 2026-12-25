import sys
import base64
from bimbo_sdk import BimboWallet, BimboClient, TX_FEE_BMC

NODE_URL = "https://bimbochain.com"

def create_gift_voucher(sender_privkey: str, gift_amount_bmc: float) -> dict:
    """
    Genereaza un portofel temporar de tip Gift/Voucher si il alimenteaza cu suma dorita
    + taxa fixa de retea (0.0001 BMC) necesara la revendicare.
    """
    sender = BimboWallet(sender_privkey)
    client = BimboClient(NODE_URL)

    gift_wallet = BimboWallet()
    total_to_fund = round(gift_amount_bmc + TX_FEE_BMC, 8)

    code, res = client.send_bmc(sender, gift_wallet.address, total_to_fund)
    if code != 200:
        raise RuntimeError(f"Failed to fund gift voucher ({code}): {res}")

    voucher_code = "BMC-GIFT-" + base64.urlsafe_b64encode(gift_wallet.private_key.encode("utf-8")).decode("utf-8")
    return {
        "voucher_code": voucher_code,
        "gift_address": gift_wallet.address,
        "claimable_bmc": gift_amount_bmc,
        "tx_response": res
    }

def claim_gift_voucher(voucher_code: str, recipient_bm2c_address: str) -> tuple[int, dict]:
    """
    Revendica fondurile dintr-un cod BMC-GIFT-... si le trimite direct in portofelul destinatarului.
    """
    if not voucher_code.startswith("BMC-GIFT-"):
        raise ValueError("Invalid voucher format. Must start with BMC-GIFT-")
    if not recipient_bm2c_address.startswith("bm2c"):
        raise ValueError("Invalid recipient address. Must start with bm2c")

    encoded_pk = voucher_code.replace("BMC-GIFT-", "", 1)
    gift_privkey = base64.urlsafe_b64decode(encoded_pk.encode("utf-8")).decode("utf-8")

    gift_wallet = BimboWallet(gift_privkey)
    client = BimboClient(NODE_URL)
    state = client.get_wallet_state(gift_wallet.address)

    available = state["balance"]
    sendable = round(available - TX_FEE_BMC, 8)
    if sendable <= 0:
        raise ValueError(f"Voucher already claimed or insufficient balance ({available:.8f} BMC)")

    return client.send_bmc(gift_wallet, recipient_bm2c_address, sendable)

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Create voucher: python bimbo_gift.py create <SENDER_PRIVKEY> <AMOUNT_BMC>")
        print("Claim voucher:  python bimbo_gift.py claim <BMC-GIFT-CODE> <YOUR_bm2c_ADDRESS>")
        sys.exit(1)

    action = sys.argv[1].lower()
    if action == "create":
        info = create_gift_voucher(sys.argv[2], float(sys.argv[3]))
        print("\n🎁 BIMBO GIFT VOUCHER CREATED!")
        print(f"Claimable Amount: {info['claimable_bmc']:.8f} BMC")
        print(f"Share this Voucher Code:\n{info['voucher_code']}\n")
    elif action == "claim":
        status, result = claim_gift_voucher(sys.argv[2], sys.argv[3])
        print(f"\n✅ Claim Result ({status}): {result}")
