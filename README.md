
# Bimbo Chain (\$BMC) — Official Python SDK & Developer API

Build applications, payment gateways, bots, and tools on top of **Bimbo Chain** (Layer 1 Non-EVM Blockchain).

- **Explorer:** https://bimboscan.com
- **Primary Seed RPC:** https://bimbochain.com
- **Address Prefix:** `bm2c` (Base58Check, SECP256k1)
- **Fixed Network Fee:** `0.00010000 BMC`
- **Transaction Timestamp Window:** `±300 seconds`

---

## 1. Installation

```bash
git clone https://github.com/bimbochainnetwork-gif/BimboChain-Developer-SDK

cd BimboChain-Developer-SDK
pip install -r requirements.txt
```

---

## 2. Quick Start Examples

### Create a New Wallet & Check Balance
```python
from bimbo_sdk import BimboWallet, BimboClient

client = BimboClient("https://bimbochain.com") # Or local node: "http://127.0.0.1:15497"

# Generate offline wallet
wallet = BimboWallet()
print("Address:", wallet.address)
print("Private Key (KEEP SAFE):", wallet.private_key)

# Query balance
state = client.get_wallet_state(wallet.address)
print("Confirmed Balance:", state["balance"], "BMC")
```

### Send a Signed Transaction (Offline Signing)
Your private key never leaves your machine. The SDK signs the payload locally and broadcasts only the cryptographic signature.
```python
from bimbo_sdk import BimboWallet, BimboClient

wallet = BimboWallet("YOUR_PRIVATE_KEY_HEX")
client = BimboClient("https://bimbochain.com")

status_code, response = client.send_bmc(
    wallet=wallet,
    to_address="bm2cRecipientAddressHere...",
    amount_bmc=0.05
)
print(status_code, response)
```

### Accept BMC Payments (Merchant Verification)
```python
from bimbo_sdk import BimboClient

client = BimboClient("https://bimbochain.com")

def check_order_payment(order_address: str, expected_bmc: float) -> bool:
    state = client.get_wallet_state(order_address)
    return state["balance"] >= expected_bmc
```

---

## 3. REST API Reference

| Endpoint | Method | Parameters / JSON Body | Description |
| :--- | :--- | :--- | :--- |
| `/api/stats` | `GET` | — | Network height, distributed & remaining supply, active SuperNodes. |
| `/api/wallet/state` | `GET` | `?address=bm2c...` | Returns confirmed `balance`, `pending` rewards, and `session_end`. |
| `/api/wallet/derive` | `POST` | `{"public_key": "hex"}` | Derives the native `bm2c` address from a SECP256k1 public key. |
| `/api/wallet/send` | `POST` | `{"public_key", "signature", "timestamp", "to", "amount"}` | Verifies signature (`SEND:from:to:amount:ts`) and broadcasts TX. |
| `/api/latest-blocks` | `GET` | — | Returns the last 10 mined blocks. |
| `/api/blocks` | `GET` | `?from=0&to=100` | Fetches a range of blocks for indexing or explorers. |
| `/api/peers` | `GET` | — | Lists active network peers seen in the last 5 minutes. |
