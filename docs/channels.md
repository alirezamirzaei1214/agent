# Channels: status & limits

| Channel | Status | Notes |
|---|---|---|
| Web widget | LIVE now | paste snippet from Settings page into the clinic website |
| Telegram | LIVE now | Bot API, supports receipt photos |
| SMS | mock | wire a UK provider (Twilio/MessageBird) in connectors/sms.py |
| Email | mock | SMTP config in production |
| WhatsApp | interface ready | needs Meta Business API approval — do not promise dates |
| Instagram | interface ready | needs Meta app review — do not promise dates |

Rule: a channel that is not configured never blocks the core flows — sending falls
back to a logged mock and the operator sees the state on the Channels page.
