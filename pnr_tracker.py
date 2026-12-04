import json
import os
import sys
from pathlib import Path

import requests

API_URL = os.getenv("QRAIL_API_URL") or "https://api.qrail.in/api/v3/trains/pnr/status"
API_KEY = os.environ["QRAIL_API_KEY"]
PNR_NUMBER = os.environ["PNR_NUMBER"]
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
STATE_FILE = Path("last_status.json")


def send_telegram(message: str) -> None:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    response = requests.post(
        url,
        json={"chat_id": CHAT_ID, "text": message},
        timeout=30,
    )
    print("HTTP Status:", response.status_code)
    print("Qrail Response:", response.text)
    response.raise_for_status()


def main() -> None:
    if not PNR_NUMBER.isdigit() or len(PNR_NUMBER) != 10:
        raise ValueError("PNR_NUMBER must be exactly 10 digits.")

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    # This follows the request shape you shared from Qrail.
    # The API documentation currently lists a newer base URL/version;
    # if Qrail rejects this legacy endpoint or payload, update these
    # two values according to the endpoint shown in your account docs.
    payload = {"train": PNR_NUMBER}

    response = requests.post(
        API_URL,
        headers=headers,
        json=payload,
        timeout=45,
    )
    response.raise_for_status()
    data = response.json()

    if isinstance(data, dict) and data.get("success") is False:
        raise RuntimeError(f"Qrail API returned an error: {data}")

    current = json.dumps(data, sort_keys=True, ensure_ascii=False, indent=2)
    previous = STATE_FILE.read_text(encoding="utf-8") if STATE_FILE.exists() else None

    if previous != current:
        message = (
            "🚆 PNR Status Update\n"
            f"PNR: {PNR_NUMBER}\n\n"
            f"{json.dumps(data, ensure_ascii=False, indent=2)[:3500]}"
        )
        send_telegram(message)
        STATE_FILE.write_text(current, encoding="utf-8")
        print("Status changed (or first run). Telegram notification sent.")
    else:
        print("No PNR status change. No Telegram message sent.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        error_message = f"⚠️ PNR tracker failed\n{type(exc).__name__}: {exc}"
        try:
            send_telegram(error_message)
        except Exception:
            pass
        print(error_message, file=sys.stderr)
        raise
