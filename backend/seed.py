from datetime import date, timedelta
from .database import SessionLocal, engine
from .models import Base, User, Risk, Control, Vendor, Assessment, Policy, AttestationCampaign
from .utils.auth import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()

def user(username, password, role):
    if not db.query(User).filter(User.username == username).first():
        db.add(User(username=username, hashed_password=hash_password(password), role=role, email=f"{username}@example.com", full_name=username.title()))

for item in [
    ("admin","admin123","admin"), ("compliance","compliance123","compliance"),
    ("risk","risk123","risk"), ("vendor","vendor123","tprm"),
    ("policy","policy123","policy"), ("auditor","auditor123","auditor"),
    ("viewer","viewer123","viewer")
]:
    user(*item)

if db.query(Risk).count() == 0:
    db.add(Risk(title="Unpatched Internet-facing server", description="Critical patches delayed", likelihood=4, impact=5, owner="IT", department="IT", status="Open"))

if db.query(Control).count() == 0:
    db.add(Control(name="Access Review", framework="NCA ECC", domain="IAM", owner="Cybersecurity", frequency="Quarterly", status="In Progress", next_due=date.today()+timedelta(days=5)))

if db.query(Vendor).count() == 0:
    v = Vendor(name="SOC Service Provider", category="Security Service", criticality="High", owner="Cybersecurity", inherent_risk=5, residual_risk=3, last_assessed=date.today())
    db.add(v); db.flush()
    db.add(Assessment(vendor_id=v.id, date=date.today(), score=82, findings="Acceptable with minor SLA improvements", decision="Approve"))

if db.query(Policy).count() == 0:
    p = Policy(title="Cybersecurity Policy", owner="Cybersecurity", department="Cybersecurity", version="1.0", status="Published", review_date=date.today()+timedelta(days=7))
    db.add(p); db.flush()
    db.add(AttestationCampaign(title="Annual Cybersecurity Policy Attestation", policy_id=p.id, audience="All Employees", owner="Cybersecurity", due_date=date.today()+timedelta(days=30), status="Active"))

db.commit()
db.close()
print("Seed data loaded.")
