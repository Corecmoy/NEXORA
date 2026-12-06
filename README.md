# CRAFTORYX

Node.js + Express storefront for Render and Neon PostgreSQL.

## Render configuration
- Runtime: Docker
- Dockerfile: `Dockerfile`
- Port: `3000`
- Required environment variables:
  - `DATABASE_URL` — Neon connection string
  - `BOT_TOKEN` — Telegram bot token (secret; never commit)
  - `TELEGRAM_WEBHOOK_SECRET` — Telegram webhook secret token (secret; never commit)
  - `OWNER_TELEGRAM_ID` — numeric Telegram user ID of the owner

Telegram webhook URL: `https://YOUR_HOST/api/telegram-webhook`.
Set its `secret_token` to the same value as `TELEGRAM_WEBHOOK_SECRET`.

## Security and status
- Mini App `initData` is verified server-side for protected routes.
- Owner product creation checks the verified Telegram identity against `OWNER_TELEGRAM_ID`.
- Stars invoice amounts are read from the database, not trusted from the browser.
- Payment webhook checks its secret header, pending order, payload, currency and amount.
- This is an initial migration scaffold and has not been production-validated. Test payments in Telegram's official test environment before accepting real payments.
- Never commit secrets or database credentials.
