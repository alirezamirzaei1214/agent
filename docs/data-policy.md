# Data Policy

- Every table is clinic-scoped (`clinic_id`) — clinics never see each other's data.
- Communication consent: marketing messages are ONLY sent to customers with
  `communication_consent = true`; every consent change is logged (consent_logs).
- Receipt images are stored as URLs; verification requires the gateway or a human —
  OCR text is a hint only, never proof of payment.
- Audit trail: every sensitive manual change (cancel, verify, price change) records
  actor, before/after and a mandatory reason.
- Notification dedup keys prevent customers from receiving the same message twice.
- Data minimisation: only name, phone, email, Telegram id and booking history are
  stored. No medical records, no payment card data (gateway handles cards directly).
