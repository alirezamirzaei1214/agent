# Install & Configure

## Local development
```bash
python -m venv venv
venv\Scripts\activate        # Windows  |  source venv/bin/activate  (Mac/Linux)
pip install -r requirements.txt
copy .env.example .env       # Windows  |  cp .env.example .env
uvicorn app.main:app --reload
```
Dashboard (second terminal):
```bash
cd dashboard && npm install && npm run dev
```
Login: admin / admin1234 (seeded demo clinic)

## Production (docker)
```bash
docker compose up --build -d
# then set a real SECRET_KEY in .env and strong DB credentials in docker-compose.yml
```
Nginx + HTTPS: see deploy/nginx.conf (certbot for certificates).

## Optional: real AI model
Set in .env: `OPENAI_API_KEY=sk-...` (any OpenAI-compatible endpoint works via
`OPENAI_BASE_URL` + `LLM_MODEL`). Without a key the agent runs rule-based.

## Optional: Telegram bot
1. Create a bot with @BotFather, copy the token
2. .env: `TELEGRAM_BOT_TOKEN=123:ABC...`, `TELEGRAM_WEBHOOK_SECRET=any-long-string`
3. Point the webhook: `https://YOUR-DOMAIN/api/webhooks/telegram/{CLINIC_ID}`
