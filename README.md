# Bhao Bhao AI Assistant

An isolated, WhatsApp-style conversational agent for **Bhao Bhao**, an in-home
pet grooming service in Mumbai. Bhao Bhao grooms dogs and cats at the customer's
home, with salon-style services and add-ons, and takes bookings through its own
app. The company behind it is Furry Faces Private Limited, registered at 003,
5th Floor, Lotus House, Vitthaldas Thackarsey Marg, New Marine Lines, Mumbai
400020.

Bhao Bhao publishes an official website at `https://bhaobhao.in/` and a booking
app at `https://app.bhaobhao.in/`. This build uses the website, the public
booking flow, and the published Privacy, Cancellation and Terms documents, and
keeps provenance for every claim.

This is a **prototype demonstration**. It is not connected to the brand's live
WhatsApp, booking, payment or appointment systems, and it cannot confirm live
slots, bookings, serviceability or payments.

## What it does

- Holds a natural, conversation-first chat with real conversation history.
- Answers general pet-grooming questions separately from verified business
  facts.
- Keeps replies short (normally 2-5 sentences, one follow-up question).
- Uses an in-memory conversation store only: no customer data is written to disk.
- Runs in deterministic mock mode until **Bhao Bhao-specific** Groq values
  are configured.
- Shows provenance for every business fact in `data/knowledge/`.

## Business facts

All business-specific claims come from `data/knowledge/business.json`, with
source URLs and access dates in `data/knowledge/sources.json` and
`data/knowledge/evidence_ledger.json`. The website, booking app and policy
documents were reviewed on 2026-12-14.

Key details:

- Service: in-home dog and cat grooming in Mumbai; the groomer comes to the
  customer's address
- Legal entity: Furry Faces Private Limited, trading as Bhao Bhao
- Registered office: 003, 5th Floor, Lotus House, Vitthaldas Thackarsey Marg,
  New Marine Lines, Mumbai 400020 (not a grooming salon customers visit)
- Phone and WhatsApp: +91 7900118109 (`wa.me/917900118109`)
- Email: `contact@bhaobhao.in`
- Website: `https://bhaobhao.in/` and `https://app.bhaobhao.in/`
- Booking windows: appointment slots between 10:00 AM and 6:00 PM, split into
  Morning and Afternoon, with at least 4 hours' advance notice
- Services: Full Grooming (₹2,199), Hair & Hygiene (₹1,799), Bath & Hygiene
  (₹1,599) and Basic shower (₹999), as listed in the booking app, inclusive of
  taxes
- Add-ons: Anti-tick Wash, Oats Bath, Mud Pack Therapy, Neem Bath, Signature
  Blueberry Facial, Oil Massage, and 30- or 60-minute De-matting
- Service area: home visits in Mumbai; the booking app checks whether a
  six-digit pincode is serviceable, and no public coverage list is published
- Cancellation: free more than 12 hours before the service, ₹200 within 12
  hours and ₹300 within 5 hours, with no fee if no professional is assigned
- Payment: the Terms list card, net banking, wallet, UPI or cash on completion,
  subject to availability, with the final amount shown at booking
- Website claims: "India's top rated pet grooming service", 3000+ customers, 50+
  expert groomers, a 4.9 average rating, groomers with 5+ years of experience,
  and care curated with pet psychologists, as stated on the homepage

Listed prices may be stated only as booking-app listings that Bhao Bhao
confirms, never as a guaranteed quote for a particular pet. The assistant must
not invent any discount, offer, live slot, booking confirmation, serviceability
result, groomer detail, product brand or policy, and must not claim a pickup or
drop-off service, which the website does not publish.

## Safety rules

- No invented prices, discounts, offers, availability, inclusions, policies,
  contact details, booking statuses, groomer credentials or callbacks.
- Listed prices are quoted only as booking-app listings with a confirmation
  caveat.
- A customer's own budget, date and locality are treated as enquiry context,
  never as a business price or confirmation.
- If no currency is stated, the assistant asks which currency instead of
  assuming one.
- No medical, skin, parasite or vaccination advice; pet health questions are
  referred to a veterinarian.
- No false handoff: the assistant cannot forward an enquiry to a person.
- Provider errors are reported honestly; mock text is never substituted for a
  failed live AI response.
- Appointment windows are quoted only as bookable windows, never as a confirmed
  or free slot.

## Project layout

```
bhaobhao-agent/
  main.py                       FastAPI app, health check, static hosting
  app/
    API/chat.py                 HTTP and WebSocket chat endpoints
    API/whatsapp.py             Disabled WhatsApp integration stub
    Core/config.py              Settings and environment handling
    Core/memory_store.py        Bounded in-memory conversation store
    Models/business.py          Provenance-labelled knowledge models
    Services/ai_provider.py     Mock and optional Groq providers, guardrails
    Services/conversation_engine.py  Intent, context and reply orchestration
    Services/knowledge.py       Knowledge loaders
  data/knowledge/               Business facts, sources and evidence ledger
  static/                       Chat interface
  Tests/                        Unit and integration tests
  render.yaml                   Render Blueprint (autoDeploy: false)
```

## Run locally

```powershell
cd bhaobhao-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8027
```

`.env` keeps `AI_PROVIDER_MODE=auto`, so the Groq key is used whenever it is
present. To force deterministic offline replies for a demo, set
`$env:AI_PROVIDER_MODE = "mock"` in that terminal before starting the app.

Open http://127.0.0.1:8027. Localhost is only for development; deployment
targets Render directly.

### Check whether the AI is actually connected

- The chat header shows **AI connected** when Groq is active, or
  **Mock demo mode - AI not connected** when it is not.
- `GET /health` reports `ai_provider_mode`, `provider_status` and
  `groq_configured`.
- If you see mock mode in a deployment, the server is missing `GROQ_API_KEY` or
  `GROQ_MODEL`. Add them in the Render dashboard and redeploy. The app never
  pretends mock replies are AI output.

## Run the tests

```powershell
python -m pytest -q
```

Tests never call a real AI provider and never spend API credits.

## Provider configuration

The default `AI_PROVIDER_MODE=auto` uses Groq only when **both** `GROQ_API_KEY`
and `GROQ_MODEL` are set; otherwise it stays in deterministic mock mode.

The demo Groq key is stored in the local gitignored `.env` (and in the Render
dashboard), never in the repository. For a real client, use a separate API key.

## Render deployment

See `DEPLOY_RENDER.md`. The blueprint sets `autoDeploy: false`, so no release
happens without an explicit human action.

## Limitations

- No live WhatsApp connection.
- No booking, payment or provider API access.
- No persistent customer storage.
- Website content can change at any time and is not a live quote.
