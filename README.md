[![CodeQL](https://github.com/bimbochainnetwork-gif/BimboChain-Developer-SDK/actions/workflows/github-code-scanning/codeql/badge.svg)](https://github.com/bimbochainnetwork-gif/BimboChain-Developer-SDK/actions/workflows/github-code-scanning/codeql)


[![Official Automated Code Audit](https://github.com/bimbochainnetwork-gif/BimboChain-Developer-SDK/actions/workflows/auto-audit.yml/badge.svg)](https://github.com/bimbochainnetwork-gif/BimboChain-Developer-SDK/actions/workflows/auto-audit.yml)

 # Bimbo Chain ($BMC) — Official Python & JavaScript SDK + Developer API

Build applications, payment gateways, bots, and tools on top of **Bimbo Chain** (Layer 1 Non-EVM Blockchain).

- **Explorer:** https://bimboscan.com
- **Primary Seed RPC:** https://bimbochain.com
- **Address Prefix:** `bm2c` (Base58Check, SECP256k1)
- **Fixed Network Fee:** `0.00010000 BMC`
- **Transaction Timestamp Window:** `±300 seconds`
- **Ecosystem Hub & Apps Directory:** [Bimbo Chain Ecosystem Hub](https://bimbochainnetwork-gif.github.io/BimboChain-Developer-SDK/ecosystem.html)
- **Live Developer Docs:** https://bimbochainnetwork-gif.github.io/BimboChain-Developer-SDK/
- **[Partner Badges & Live Widgets](widgets.html)** — Embeddable HTML "We Accept $BMC" badges & live block tickers
- **[SECP256k1 Time Capsule](time_capsule.html)** — Eternal elliptic-curve encrypted vault & 0.001 BMC on-chain seal
- **[Bimbo Dead-Drop Chat](dead_drop.html)** — Peer-to-peer SECP256k1 + BimboHash encrypted wallet messaging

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

### JavaScript / Node.js Integration (`bimbo_sdk.js`)
Install dependencies via `npm install` (using `package.json`), then generate local `bm2c` wallets (storing `privateKey` strictly on the user's device) and send signed `$BMC` transactions:

```javascript
const { BimboWalletJS, BimboClientJS } = require("./bimbo_sdk.js");

// Generate local wallet (keep privateKey strictly on user's local device!)
const wallet = new BimboWalletJS();
console.log("New Address:", wallet.address);

const client = new BimboClientJS("https://bimbochain.com");

async function run() {
    // Check balance / order payment
    const isPaid = await client.checkOrderPayment(wallet.address, 0.05);
    console.log("Order Paid:", isPaid);

    // Send signed transaction
    // const res = await client.sendBmc(wallet, "bm2cRecipientAddressHere...", 0.05);
    // console.log(res);
}
run();
```
### PHP Integration (`bimbo_sdk.php`) — WordPress & E-Commerce
Zero external libraries required. Drop `bimbo_sdk.php` into any PHP website to verify `$BMC` payments and generate standard QR payment URIs (`bimbochain:<address>?amount=<bmc>`):

```php
<?php
require_once "bimbo_sdk.php";

$client = new BimboClientPHP("https://bimbochain.com");
$uri = client->generatePaymentUri("bm2cOrderAddressHere...", 0.05); // bimbochain:bm2c...?amount=0.05000000
$isPaid = client->checkOrderPayment("bm2cOrderAddressHere...", 0.05);

echo "Payment URI: " . $uri . " | Paid: " . ($isPaid ? "YES" : "NO");
?>
```

### Automated Payment Watcher (`payment_watcher.py`)
Run `python payment_watcher.py` in the background to monitor active `bm2c` order addresses every 30 seconds and trigger instant HTTP POST webhooks to your store or game backend once confirmed.

---
### Embeddable Payment Widget (`bimbo_pay_button.html`)
Add a ready-to-use **"Pay with Bimbo Coin ($BMC)"** checkout box to any website or landing page. It displays your `bm2c` address, expected `$BMC` amount, and automatically verifies network confirmation every 15 seconds.

### Web dApp Starter Boilerplate (`starter_app.html`)
Copy-paste HTML/JS starter template demonstrating `bm2c` wallet connection, live balance lookup, and on-chain `$BMC` paywall verification in under 60 lines of code.


### WordPress / WooCommerce Plugin (`bimbo-woocommerce.php`)
Drop `bimbo-woocommerce.php` into your WordPress `wp-content/plugins/` directory and activate it to accept native `$BMC` payments directly at WooCommerce checkout with zero third-party fees.

### Blockchain Notary / Proof-of-Existence (`bimbo_notary.py`)
Certify the existence and timestamp of any file (contracts, source code, media) on Bimbo Chain Mainnet without bloating the chain:
```bash
python bimbo_notary.py path/to/document.pdf
```
### Provably Fair Gaming Engine (`bimbo_provably_fair.py`)
Generate mathematically verifiable random outcomes (`HMAC-SHA256`) seeded by the latest confirmed Bimbo Chain block hash for games, raffles, and dApps.

### Recurring Subscriptions Manager (`bimbo_subscriptions.py`)
Accept monthly `$BMC` recurring subscriptions (30-day billing cycles with customizable pricing) using dedicated `bm2c` deposit addresses per subscriber.

### On-Chain Invoice Generator (`bimbo_invoice.py`)
Generate clean, printable HTML receipts and invoices showing exact `$BMC` totals, destination `bm2c` address, and live Mainnet confirmation status.

### P2P Escrow Service (`bimbo_escrow.py`)
Hold `$BMC` funds in a temporary local escrow address for marketplaces, freelance work, or P2P trades until delivery is confirmed (`release_to_seller` or `refund_to_buyer`).

### CSV Batch Payouts & Payroll (`bimbo_batch_payout.py`)
Automate mass `$BMC` distributions (tournament prizes, creator payouts, or payroll) directly from a standard `address,amount` CSV file.

### Crypto Gift Vouchers & Claim Codes (`bimbo_gift.py`)
Generate shareable `BMC-GIFT-...` claim vouchers to send `$BMC` via WhatsApp, Telegram, or email to new users, and claim funds directly on-chain (`python bimbo_gift.py --help`).

### Postman API Collection (`bimbochain_api.postman_collection.json`) & Brand Kit (`BRAND_GUIDELINES.md`)
Import the ready-made Postman collection to test all REST API endpoints in one click, and grab official brand colors and "We Accept $BMC" badges from `BRAND_GUIDELINES.md`.

### Standard Aggregator Metadata (`coin_metadata.json`)
Machine-readable JSON specification containing official `$BMC` supply, consensus, RPC, explorer, and social links for crypto data aggregators and exchanges.

### Live Web Tools (100% Client-Side)
- **[Ecosystem Hub](ecosystem.html)** — Central directory of all live apps, wallets & tools
- **[Independent Network Auditor](auditor.html)** — Live Mainnet supply cap & block hash verification
- **[Web Blockchain Notary](notary.html)** — Client-side SHA-256 Proof-of-Existence with $BMC burn
- **[Offline Paper Wallet](paper_wallet.html)** — Printable cold storage bm2c generator
- **[Cryptographic Message Signer](sign_message.html)** — SECP256k1 message signing & verification
- **[Payment QR & Tip Button](payment_link.html)** — No-code QR & HTML checkout button generator
- **[Crypto Gift Card Generator](gift_card.html)** — Printable $BMC gift vouchers with live balance check
- **[On-Chain Invoice Generator](invoice_generator.html)** — Printable PDF/web invoices with live payment check
- **[DIY Physical & NFC Card](nfc_card.html)** — Non-custodial Tap-to-Pay & Cold Card generator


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

---

## 4. Ecosystem Economics & Building Games / Apps ($BMC)

**Bimbo Chain is strictly a Single-Asset Layer 1 network.** There are no secondary tokens, meme coins, or smart-contract spam on the chain—100% of network utility, liquidity, and value is concentrated in native **Bimbo Coin ($BMC)** (21,000,000 max supply).

### How Developers Monetize Apps & Games on Bimbo Chain
Because individual miners accumulate small fractions of $BMC over long periods, developers building games, reward apps, or web services can fund their reward pools using three proven models:

1. **Ad-Supported Games (Ad-to-BMC):** Monetize your game or app via ad networks (AdSense, Unity Ads, AdMob) and use a portion of your ad revenue to acquire $BMC liquidity for player rewards.
2. **PvP & Tournament Prize Pools:** Players enter matches using small $BMC entry fees; your backend distributes 90–95% to the winner via `client.send_bmc()` and keeps 5–10% as platform revenue.
3. **Paid Services & AI/API Gateways:** Charge users in $BMC for premium features, API credits, or digital goods.

> **Developer Best Practice (Withdraw Batching):** To optimize the fixed `0.00010000 BMC` network transaction fee, track micro-rewards in your app's local database and trigger an on-chain `send_bmc()` payout once a user reaches a minimum withdrawal threshold (e.g., `0.005 BMC`).

### Builder Liquidity Packages (Direct $BMC Allocation)

Because whole $BMC coins are scarce on the open market during the early organic mining phase (while the 13,500,000 BMC Mining Pool remains 100% locked for miners), verified developers, game studios, and merchants building on Bimbo Chain can acquire **Builder Liquidity Packages** from a dedicated **500,000 BMC Ecosystem Builder Reserve**.

- **Reference Allocation Rate:** **$10 USD per 1 $BMC**
- **Package Tiers:** Minimum **10 BMC ($100)** up to a strict anti-whale cap of **1,000 BMC ($10,000)** per verified project
- **Use of Proceeds:** 100% reinvested into core Mainnet infrastructure, node operations, AI/API development, and upcoming exchange listings

- **Official Contact for Builder Packages & Grants:** Reach out via our official Telegram (`https://t.me/bimbocoinbmc`), X (`https://x.com/bimbocoinBMC`), or Bitcointalk thread with a link to your project or GitHub prototype.

---

### Security & Neutral Infrastructure Disclaimer
- **Key Management:** Private keys generated via `BimboWallet` or `BimboWalletJS` remain 100% client-side. Never expose private keys in public frontend HTML/JS code or share them with third parties.
- **Neutral Layer-1 Protocol:** Bimbo Chain is an open-source, decentralized infrastructure protocol. Independent developers and merchants building games, platforms, or financial services on top of Bimbo Chain are solely responsible for complying with applicable laws and regulations in their respective jurisdictions.
