# Train PNR Tracker

Daily PNR check using GitHub Actions, Qrail API and Telegram notifications.

## GitHub Actions secrets

Open **Settings → Secrets and variables → Actions → New repository secret** and add:

| Secret name | Value |
|---|---|
| `QRAIL_API_KEY` | Your Qrail API key |
| `PNR_NUMBER` | Your 10-digit PNR |
| `TELEGRAM_BOT_TOKEN` | Your Telegram bot token |
| `TELEGRAM_CHAT_ID` | Your Telegram chat ID |
| `QRAIL_API_URL` | Optional; defaults to the endpoint in `pnr_tracker.py` |

Do not put API keys or bot tokens in source code.

## Run it

1. Upload these files to the root of your `train-pnr-tracker` repository.
2. Add the repository secrets listed above.
3. Open **Actions → Daily PNR Tracker → Run workflow** to test immediately.
4. The scheduled run is at 08:00 AM India time daily.

The workflow stores the last response in a GitHub Actions cache and sends Telegram only when the response changes (or on the first run).

## Important Qrail API note

The Python request shape follows the example supplied during setup (`POST /api/v1/trains/pnr/status`, JSON body `{"train": "<10-digit PNR>"}`). Qrail's currently indexed developer page mentions a newer API base/version (`https://qrail.in/api`, v3/v4). If the legacy endpoint responds with 404/400, set `QRAIL_API_URL` to the exact PNR endpoint in your Qrail account documentation and adjust the payload key if that documentation specifies a different field.
