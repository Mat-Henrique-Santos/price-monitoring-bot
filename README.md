# Price Monitoring Bot

Python bot that monitors a product price, saves the price history in a CSV file, and sends an email alert when the price drops below a target value.

## Features

- Scrapes product prices from a webpage
- Sends automatic email alerts
- Runs on a schedule
- Saves price history to CSV
- Validates product URLs against allowed domains
- Uses environment variables for configuration

## Tech Stack

- Python
- requests
- BeautifulSoup
- schedule
- smtplib
- CSV

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file based on `.env.example`:

```env
PRODUCT_URL=https://www.amazon.com.br/dp/SEU_PRODUTO_AQUI
TARGET_PRICE=200.00
CHECK_EVERY_MINUTES=60
PRICE_HISTORY_FILE=price_history.csv
ALLOWED_DOMAINS=amazon.com.br

EMAIL_FROM=seu_email@gmail.com
EMAIL_PASSWORD=sua_senha_de_app
EMAIL_TO=seu_email@gmail.com
```

For Gmail, use an app password instead of your regular account password.

`ALLOWED_DOMAINS` helps prevent the bot from running with unexpected or suspicious links. You can add more domains separated by commas:

```env
ALLOWED_DOMAINS=amazon.com.br,mercadolivre.com.br
```

## Usage

```bash
python monitor.py
```

The bot checks the product price immediately, then repeats the check based on `CHECK_EVERY_MINUTES`.

## CSV Output

The bot creates a `price_history.csv` file with:

```csv
checked_at,price,url
2026-05-23T20:30:00,4299.00,https://www.amazon.com.br/dp/example
```

## Project Goal

This project demonstrates web scraping, task automation, email integration, environment-based configuration, error handling, and data logging with Python.
