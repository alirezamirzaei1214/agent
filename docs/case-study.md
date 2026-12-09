# Case Study — AI Front Desk for a Beauty Clinic

## The problem
A beauty clinic loses revenue in three quiet places: enquiries arriving outside
opening hours go unanswered, front-desk staff spend hours on repetitive questions
and reminders, and cancelled slots stay empty because nobody re-offers them.

## The solution
One platform, three layers:
1. Operational core (Part 2): rules-enforced booking with deposits, verified
   payments, cancellation policy, audit trail.
2. AI agent (Part 3): answers questions strictly from the clinic's verified
   knowledge and price list, books appointments step by step, escalates
   emergencies and complaints to humans, never invents prices or medical advice.
3. Growth features (Part 5): read-only analytics with honest "not enough data"
   states — lead funnel, capacity, retention, performance, profitability,
   efficiency, advisor.

## Key technical decisions
- Guardrails over prompts alone: price tokens are whitelisted from tool output;
  invented prices are stripped before the customer ever sees them.
- Temp bookings with expiry prevent ghost holds; slot re-check at creation
  prevents double booking under concurrency.
- Receipt images never confirm payments — only the gateway or a human does.
- Amounts stored in minor units (pence), timezone Europe/London.

## Results (demo environment)
- End-to-end booking through chat in under a minute, 24/7.
- 15 automated tests covering the four acceptance rules from the roadmap.
- 12 growth endpoints live, all refusing to guess on thin data.
