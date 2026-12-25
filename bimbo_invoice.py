import time
from bimbo_sdk import BimboClient

def generate_bmc_invoice_html(
    invoice_id: str,
    merchant_name: str,
    customer_name: str,
    payment_address: str,
    amount_bmc: float,
    output_file: str = "invoice_bmc.html"
) -> str:
    """Genereaza o factura/chitanta HTML verificabila pe Bimbo Chain Mainnet."""
    client = BimboClient("https://bimbochain.com")
    try:
        state = client.get_wallet_state(payment_address)
        is_paid = state["balance"] >= amount_bmc
        confirmed_bal = state["balance"]
    except Exception:
        is_paid = False
        confirmed_bal = 0.0

    status_badge = "✅ PAID ON-CHAIN" if is_paid else "⏳ AWAITING PAYMENT"
    status_color = "#27ae60" if is_paid else "#e67e22"
    date_str = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Invoice {invoice_id} — {merchant_name}</title>
<style>
  body {{ font-family: Arial, sans-serif; background: #f4f6f9; padding: 30px; color: #222; }}
  .invoice-box {{ max-width: 650px; margin: auto; background: #fff; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); }}
  .header {{ display: flex; justify-content: space-between; border-bottom: 2px solid #eee; padding-bottom: 15px; }}
  .badge {{ background: {status_color}; color: #fff; padding: 6px 12px; border-radius: 6px; font-weight: bold; font-size: 13px; }}
  .details {{ margin: 20px 0; line-height: 1.7; }}
  .addr {{ background: #f1f3f5; padding: 10px; border-radius: 6px; font-family: monospace; word-break: break-all; }}
  .total {{ font-size: 22px; font-weight: bold; margin-top: 20px; color: #111; }}
</style>
</head>
<body>
<div class="invoice-box">
  <div class="header">
    <div><h2>{merchant_name}</h2><small>Invoice #{invoice_id} • {date_str}</small></div>
    <div><span class="badge">{status_badge}</span></div>
  </div>
  <div class="details">
    <p><strong>Billed To:</strong> {customer_name}</p>
    <p><strong>Payment Network:</strong> Bimbo Chain Mainnet ($BMC)</p>
    <p><strong>Destination Address:</strong></p>
    <div class="addr">{payment_address}</div>
    <p class="total">Total Due: {amount_bmc:.8f} BMC</p>
    <p><small>Confirmed On-Chain Balance: {confirmed_bal:.8f} BMC | Verify on <a href="https://bimboscan.com">BimboScan</a></small></p>
  </div>
</div>
</body>
</html>"""

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)
    return output_file

if __name__ == "__main__":
    file_created = generate_bmc_invoice_html(
        invoice_id="INV-2026-001",
        merchant_name="Bimbo Chain Services",
        customer_name="Developer Client",
        payment_address="bm2cOrderAddressHere...",
        amount_bmc=0.05
    )
    print("Generated invoice:", file_created)
