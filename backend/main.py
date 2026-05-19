from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import date, timedelta
from sqlalchemy.orm import Session
from email.message import EmailMessage
import os, smtplib

from .database import engine, SessionLocal
from .models import Base, Control, Policy
from .routers import auth, risk, compliance, tprm, policy, attestation_campaigns

app = FastAPI(title="AICC Enterprise GRC Tool", version="0.1.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
Base.metadata.create_all(bind=engine)

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(risk.router, prefix="/api/risk", tags=["Risk"])
app.include_router(compliance.router, prefix="/api/compliance", tags=["Compliance"])
app.include_router(tprm.router, prefix="/api/tprm", tags=["Third-Party Risk"])
app.include_router(policy.router, prefix="/api/policy", tags=["Policy"])
app.include_router(attestation_campaigns.router, prefix="/api/attestation-campaigns", tags=["Attestation Campaigns"])

@app.get("/")
def health():
    return {"status": "ok", "app": "AICC Enterprise GRC Tool"}

def send_email(to, subject, body):
    host = os.getenv("SMTP_HOST", "")
    if not host:
        print(f"[EMAIL DRY RUN] To: {to} | Subject: {subject} | {body}")
        return
    msg = EmailMessage()
    msg["From"] = os.getenv("SMTP_FROM", "grc@local")
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587"))) as server:
        server.starttls()
        user = os.getenv("SMTP_USER", "")
        if user:
            server.login(user, os.getenv("SMTP_PASS", ""))
        server.send_message(msg)

def reminder_job():
    db: Session = SessionLocal()
    try:
        today = date.today()
        horizon = today + timedelta(days=7)
        for c in db.query(Control).filter(Control.next_due != None).all():
            if today <= c.next_due <= horizon:
                send_email("admin@example.com", f"Compliance reminder: {c.name}", f"Control {c.name} is due {c.next_due}.")
        for p in db.query(Policy).filter(Policy.review_date != None).all():
            if today <= p.review_date <= horizon:
                send_email("admin@example.com", f"Policy review: {p.title}", f"Policy {p.title} is due for review {p.review_date}.")
    finally:
        db.close()

scheduler = BackgroundScheduler()
scheduler.add_job(reminder_job, "interval", hours=24)
scheduler.start()
