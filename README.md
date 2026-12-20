# LifeAssist AI — Real-Time AI Assistant for Medicine, Bills & Daily Tasks

**The real-life problem.** In most families, important daily information is scattered:
a paper prescription, an electricity bill on the fridge, a receipt in a pocket, a
WhatsApp message. People — especially parents and grandparents — miss medicine doses,
pay bills late and pay late fees, and forget refills and expiry dates. Existing reminder
apps fail because someone must type everything in manually, in English, on a small screen.

**The solution.** LifeAssist AI turns a *photo or a voice note* into automatic reminders:
1. **Snap / speak** — user photographs a prescription or bill, or speaks in Telugu,
   English or Hindi ("Amma ki morning tablet remind chey").
2. **AI extraction** — OCR (Tesseract) + speech-to-text (Whisper) feed a Claude LLM
   extraction pipeline that returns structured data: medicine, dose, frequency,
   food timing, course days; bill type, amount, due date.
3. **Real-time reminder engine** — FastAPI + Celery/Redis scheduler creates the full
   course calendar the moment the prescription is saved, escalates if a dose is not
   confirmed, and warns 3 days before a bill is due or a refill runs out.
4. **Ask your own life** — a RAG assistant (LangChain + FAISS) over the user's own
   prescriptions, bills and receipts answers "Did I take my morning tablet?",
   "How much was last month's electricity bill?" with the source document cited.
5. **Delivery where people already are** — WhatsApp / voice-call reminders, not a new
   app to learn. Family members can be added as watchers for elderly parents.

**Why it is efficient.** One photo replaces ~15 manual reminder entries; extraction
runs in under 3 seconds; one daily digest replaces separate medicine, bill and
grocery apps; the same pipeline works for prescriptions, bills, warranties and
insurance renewals without new code — only a new extraction schema.

**Tech stack.** Python, FastAPI, Claude LLM, LangChain, FAISS, Whisper, Tesseract OCR,
PostgreSQL, Redis, Celery, Docker, Azure. Prototype core engine in `lifeassist.py`
(dependency-free): parses prescription/bill text into reminders and builds today's plan.

**Run the prototype**
```bash
python3 lifeassist.py
```

**Impact targets (pilot design).** Zero missed bill due dates, medicine-course
completion tracked per dose, refill alerts 5 days early, and a complete,
searchable digital record of a family's health and household documents.

**Interview one-liner.** "I built an AI assistant that reads a prescription photo and
automatically runs your whole medicine course and bill calendar — in your own
language, on WhatsApp — so nothing important in daily life is ever missed."
