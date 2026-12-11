import os
import sys
from bs4 import BeautifulSoup
import requests


def send_telegram(token: str, chat_id: str, text: str) -> None:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    resp = requests.post(
        url,
        json={
            "chat_id": chat_id,
            "text": text,
            "disable_web_page_preview": False,
        },
        timeout=15,
    )
    resp.raise_for_status()


def main() -> int:
    bms_url = os.environ.get("BMS_URL", "").strip()
    theatre_keyword = os.environ.get("THEATRE_KEYWORD", "").strip()
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

    if not all([bms_url, theatre_keyword, token, chat_id]):
        print("Missing required environment variables.", file=sys.stderr)
        return 1

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-IN,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    try:
        resp = requests.get(bms_url, headers=headers, timeout=20)
        resp.raise_for_status()
    except requests.RequestException as exc:
        print(f"Fetch failed: {exc}", file=sys.stderr)
        return 0

    soup = BeautifulSoup(resp.text, "html.parser")
    page_text = " ".join(soup.get_text(" ", strip=True).split()).lower()
    target = theatre_keyword.lower()

    if len(page_text) < 500 and ("captcha" in page_text or "access denied" in page_text):
        print("Received short challenge/block page; skipping match.")
        return 0

    if target in page_text:
        message = (
            f"Bookings check matched '{theatre_keyword}'!\n"
            f"Check now: {bms_url}"
        )
        send_telegram(token, chat_id, message)
        print("Match found and Telegram alert sent.")
    else:
        print(f"No match yet for '{theatre_keyword}'.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
