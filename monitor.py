import csv
import os
import re
import time
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from urllib.parse import urlparse

import requests
import schedule
from bs4 import BeautifulSoup
from dotenv import load_dotenv


load_dotenv()

URL = os.getenv("PRODUCT_URL", "")
TARGET_PRICE = float(os.getenv("TARGET_PRICE", "0"))
CHECK_EVERY_MINUTES = int(os.getenv("CHECK_EVERY_MINUTES", "60"))
PRICE_HISTORY_FILE = os.getenv("PRICE_HISTORY_FILE", "price_history.csv")
ALLOWED_DOMAINS = [
    domain.strip().lower()
    for domain in os.getenv("ALLOWED_DOMAINS", "").split(",")
    if domain.strip()
]

EMAIL_FROM = os.getenv("EMAIL_FROM", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
EMAIL_TO = os.getenv("EMAIL_TO", "")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0 Safari/537.36"
    ),
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}


def parse_price(text):
    digits = re.sub(r"\D", "", text)

    if len(digits) < 3:
        raise ValueError(f"Preco invalido: {text}")

    return int(digits) / 100


def validate_product_url():
    parsed_url = urlparse(URL)
    domain = parsed_url.netloc.lower()

    if parsed_url.scheme not in ("http", "https"):
        raise ValueError("PRODUCT_URL deve comecar com http ou https.")

    if not domain:
        raise ValueError("PRODUCT_URL invalida.")

    if ALLOWED_DOMAINS and not any(
        domain == allowed or domain.endswith(f".{allowed}")
        for allowed in ALLOWED_DOMAINS
    ):
        raise ValueError(
            "Dominio nao permitido. Confira ALLOWED_DOMAINS no .env."
        )


def get_price():
    response = requests.get(URL, headers=HEADERS, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "html.parser")
    whole = soup.find("span", class_="a-price-whole")
    fraction = soup.find("span", class_="a-price-fraction")

    if not whole:
        return None

    price_text = whole.get_text(strip=True)
    if fraction:
        price_text = f"{price_text},{fraction.get_text(strip=True)}"

    return parse_price(price_text)


def send_email(current_price):
    message = MIMEText(
        f"O preço caiu para R$ {current_price:.2f}\n\nProduto: {URL}"
    )
    message["Subject"] = "Alerta de preço"
    message["From"] = EMAIL_FROM
    message["To"] = EMAIL_TO

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL_FROM, EMAIL_PASSWORD)
        server.sendmail(EMAIL_FROM, EMAIL_TO, message.as_string())

    print("Email enviado.")


def save_price_history(current_price):
    has_content = (
        os.path.exists(PRICE_HISTORY_FILE)
        and os.path.getsize(PRICE_HISTORY_FILE) > 0
    )

    with open(PRICE_HISTORY_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not has_content:
            writer.writerow(["checked_at", "price", "url"])

        writer.writerow([
            datetime.now().isoformat(timespec="seconds"),
            f"{current_price:.2f}",
            URL,
        ])


def check_price():
    try:
        current_price = get_price()

        if current_price is None:
            print("Preço nao encontrado.")
            return

        print(f"Preço atual: R$ {current_price:.2f}")
        save_price_history(current_price)

        if current_price <= TARGET_PRICE:
            send_email(current_price)
    except requests.RequestException as error:
        print(f"Erro ao buscar pagina: {error}")
    except ValueError as error:
        print(f"Erro ao converter preço: {error}")
    except smtplib.SMTPException as error:
        print(f"Erro ao enviar email: {error}")


def validate_config():
    required = {
        "PRODUCT_URL": URL,
        "TARGET_PRICE": TARGET_PRICE,
        "EMAIL_FROM": EMAIL_FROM,
        "EMAIL_PASSWORD": EMAIL_PASSWORD,
        "EMAIL_TO": EMAIL_TO,
    }

    missing = [key for key, value in required.items() if not value]

    if missing:
        raise ValueError(f"Config faltando no .env: {', '.join(missing)}")

    validate_product_url()


def main():
    validate_config()
    check_price()

    schedule.every(CHECK_EVERY_MINUTES).minutes.do(check_price)

    print("Monitorando... Ctrl+C para parar.")
    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    main()
