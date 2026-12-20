"""
LifeAssist AI - Real-Time Daily Life Assistant (prototype core engine)
Scenario: a family member gets a prescription / electricity bill / receipt.
They paste or speak the text; LifeAssist extracts structured reminders and
tells them what is due, in plain language. Production version (see README)
adds OCR (prescription photo), Whisper voice input (Telugu/English/Hindi),
Claude LLM extraction, and WhatsApp reminders via FastAPI + Celery + Redis.
This prototype is dependency-free so anyone can run it:  python3 lifeassist.py
"""
import re
from dataclasses import dataclass, field
from datetime import date, timedelta

FREQ = {"once daily": 1, "twice daily": 2, "thrice daily": 3,
        "1-0-1": 2, "1-0-0": 1, "0-0-1": 1, "1-1-1": 3}

@dataclass
class Reminder:
    kind: str            # medicine | bill | task
    title: str
    detail: str
    times_per_day: int = 1
    days: int = 1
    due: date | None = None
    amount: float | None = None

def extract_medicines(text: str) -> list[Reminder]:
    out = []
    # "Metformin 500mg twice daily after food for 30 days"
    pat = re.compile(r"([A-Z][a-zA-Z]+(?: [A-Z])?)\s+(\d+\s?mg)\s+(once daily|twice daily|thrice daily|1-0-1|1-0-0|0-0-1|1-1-1)(?:\s+(after food|before food))?(?:\s+for\s+(\d+)\s+days)?", re.I)
    for name, dose, freq, food, days in pat.findall(text):
        out.append(Reminder("medicine", f"{name} {dose}",
                            f"{freq}" + (f", {food}" if food else ""),
                            FREQ.get(freq.lower(), 1), int(days) if days else 5))
    return out

def extract_bill(text: str) -> list[Reminder]:
    out = []
    m = re.search(r"(electricity|water|mobile|broadband|gas)\s+bill.*?Rs\.?\s?([\d,]+).*?due\s+(?:on\s+)?(\d{1,2})[/-](\d{1,2})[/-](\d{4})", text, re.I | re.S)
    if m:
        kind, amt, d, mo, y = m.groups()
        out.append(Reminder("bill", f"{kind.capitalize()} bill", "Pay before due date",
                            due=date(int(y), int(mo), int(d)), amount=float(amt.replace(",", ""))))
    return out

def todays_plan(reminders: list[Reminder], today: date) -> list[str]:
    plan = []
    for r in reminders:
        if r.kind == "medicine":
            slots = ["08:00", "13:00", "21:00"][: r.times_per_day]
            plan += [f"{s} - Take {r.title} ({r.detail}), course: {r.days} days" for s in slots]
        elif r.kind == "bill" and r.due:
            left = (r.due - today).days
            plan.append(f"Bill - {r.title}: Rs {r.amount:.0f}, due {r.due} ({left} days left)")
    return plan

if __name__ == "__main__":
    sample = ("Prescription: Metformin 500mg twice daily after food for 30 days. "
              "Vitamin D 60mg once daily before food for 10 days. "
              "Electricity bill of Rs 1,240 is due on 20/11/2026.")
    rems = extract_medicines(sample) + extract_bill(sample)
    print(f"Extracted {len(rems)} reminders from one message:\n")
    for line in todays_plan(rems, date(2026, 11, 13)):
        print(" -", line)
    print("\nAsk me: 'What medicines today?' ->", ", ".join(r.title for r in rems if r.kind == 'medicine'))
