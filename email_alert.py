"""
email_alert.py
Sends one consolidated low-stock summary email.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECEIVER, SMTP_SERVER, SMTP_PORT


def send_low_stock_summary_email(products):
    if not products:
        return False

    count   = len(products)
    subject = f"Low Stock Alert: {count} product(s) need restocking"

    # ---- Plain text version ----
    text_lines = [
        "Hello Store Owner,",
        "",
        f"The following {count} product(s) have reached a low stock level:",
        "",
        "{:<20}{:<15}{:<16}{:<12}".format(
            "Product", "Category", "Available Qty", "Min Required"
        ),
        "-" * 63,
    ]
    for p in products:
        text_lines.append("{:<20}{:<15}{:<16}{:<12}".format(
            p["product_name"],
            p.get("category") or "-",
            p["quantity"],
            p["minimum_stock"]
        ))
    text_lines += [
        "",
        "Please restock these items soon to avoid running out.",
        "",
        "- Automated Inventory System"
    ]
    text_body = "\n".join(text_lines)

    # ---- HTML version ----
    rows_html = ""
    for p in products:
        rows_html += f"""
        <tr>
            <td>{p['product_name']}</td>
            <td>{p.get('category') or '-'}</td>
            <td style='text-align:center;color:red;font-weight:bold;'>{p['quantity']}</td>
            <td style='text-align:center;'>{p['minimum_stock']}</td>
        </tr>"""

    html_body = f"""
    <html>
      <body style="font-family:Arial,sans-serif;">
        <p>Hello Store Owner,</p>
        <p>The following <b>{count}</b> product(s) have reached a low stock level:</p>
        <table border="1" cellpadding="8" cellspacing="0"
               style="border-collapse:collapse;width:100%;max-width:550px;">
          <tr style="background-color:#f2f2f2;text-align:center;">
            <th>Product</th>
            <th>Category</th>
            <th>Available Qty</th>
            <th>Min Required</th>
          </tr>
          {rows_html}
        </table>
        <p>Please restock these items soon to avoid running out.</p>
        <p style="color:grey;font-size:12px;">- Automated Inventory System</p>
      </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["From"]    = EMAIL_SENDER
    msg["To"]      = EMAIL_RECEIVER
    msg["Subject"] = subject
    msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
        server.quit()
        print(f"[EMAIL SENT] Low stock summary sent for {count} product(s).")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to send email: {e}")
        return False
