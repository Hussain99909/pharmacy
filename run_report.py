import os
import smtplib
from email.message import EmailMessage
from playwright.sync_api import sync_playwright

HTML_PATH = f"file://{os.path.abspath('index.html')}"
PDF_OUT = "mawqif-daily.pdf"


def main():
  with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    page.goto(HTML_PATH, wait_until="networkidle")
    page.wait_for_function(
        "() => Array.isArray(window.items) && window.items.length > 0",
        timeout=30000,
    )
    page.wait_for_timeout(1500)
    page.pdf(path=PDF_OUT, format="A4", print_background=True)
    browser.close()

  msg = EmailMessage()
  msg["Subject"] = "موقف الادوية المنقذة للحياة"
  msg["From"] = os.environ["SMTP_USER"]
  msg["To"] = os.environ.get("TO_EMAIL", "hussainiabddi6@gmail.com")
  msg.set_content("مرفق الموقف اليومي لصيدلية الطوارئ (PDF).")

  with open(PDF_OUT, "rb") as f:
    msg.add_attachment(
        f.read(), maintype="application", subtype="pdf", filename=PDF_OUT
    )

  with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
    smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
    smtp.send_message(msg)


if __name__ == "__main__":
  main()
