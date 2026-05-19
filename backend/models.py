from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="viewer")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Risk(Base):
    __tablename__ = "risks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    likelihood = Column(Integer, nullable=False)
    impact = Column(Integer, nullable=False)
    owner = Column(String)
    department = Column(String)
    status = Column(String, default="Open")
    created_at = Column(DateTime, default=datetime.utcnow)

class Control(Base):
    __tablename__ = "controls"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    framework = Column(String, nullable=False)
    domain = Column(String)
    owner = Column(String)
    frequency = Column(String)
    status = Column(String, default="Not Started")
    next_due = Column(Date)

class ControlTest(Base):
    __tablename__ = "control_tests"
    id = Column(Integer, primary_key=True, index=True)
    control_id = Column(Integer, ForeignKey("controls.id"), nullable=False)
    date = Column(Date, nullable=False)
    tester = Column(String)
    result = Column(String)
    notes = Column(Text)

class ControlEvidence(Base):
    __tablename__ = "control_evidence"
    id = Column(Integer, primary_key=True, index=True)
    control_id = Column(Integer, ForeignKey("controls.id"), nullable=False)
    filename = Column(String)
    path = Column(String)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    uploaded_by = Column(String)

class Vendor(Base):
    __tablename__ = "vendors"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String)
    criticality = Column(String, nullable=False)
    owner = Column(String)
    status = Column(String, default="Active")
    inherent_risk = Column(Integer, default=1)
    residual_risk = Column(Integer)
    last_assessed = Column(Date)

class Assessment(Base):
    __tablename__ = "assessments"
    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    date = Column(Date)
    score = Column(Integer)
    findings = Column(Text)
    decision = Column(String)

class Policy(Base):
    __tablename__ = "policies"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    owner = Column(String, nullable=False)
    department = Column(String)
    version = Column(String, default="1.0")
    status = Column(String, default="Draft")
    review_date = Column(Date)
    created_at = Column(DateTime, default=datetime.utcnow)

class PolicyDocument(Base):
    __tablename__ = "policy_documents"
    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    filename = Column(String)
    path = Column(String)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    uploaded_by = Column(String)

class PolicyAttestation(Base):
    __tablename__ = "policy_attestations"
    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    username = Column(String, nullable=False)
    date = Column(Date)
    status = Column(String, default="Acknowledged")
    notes = Column(Text)

class AttestationCampaign(Base):
    __tablename__ = "attestation_campaigns"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    audience = Column(String, default="All Employees")
    owner = Column(String)
    due_date = Column(Date)
    status = Column(String, default="Active")
    created_at = Column(DateTime, default=datetime.utcnow)
