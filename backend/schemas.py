from pydantic import BaseModel
from typing import Optional
from datetime import date

class Token(BaseModel):
    access_token: str
    token_type: str

class UserCreate(BaseModel):
    username: str
    password: str
    full_name: Optional[str] = None
    email: Optional[str] = None
    role: str = "viewer"

class UserOut(BaseModel):
    id: int
    username: str
    full_name: Optional[str] = None
    email: Optional[str] = None
    role: str
    is_active: bool
    class Config:
        from_attributes = True

class RiskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    likelihood: int
    impact: int
    owner: Optional[str] = None
    department: Optional[str] = None
    status: str = "Open"

class RiskOut(RiskCreate):
    id: int
    score: Optional[int] = None
    class Config:
        from_attributes = True

class ControlCreate(BaseModel):
    name: str
    description: Optional[str] = None
    framework: str
    domain: Optional[str] = None
    owner: Optional[str] = None
    frequency: Optional[str] = None
    status: str = "Not Started"
    next_due: Optional[date] = None

class ControlOut(ControlCreate):
    id: int
    class Config:
        from_attributes = True

class ControlTestCreate(BaseModel):
    control_id: int
    date: date
    tester: str
    result: str
    notes: Optional[str] = None

class ControlTestOut(ControlTestCreate):
    id: int
    class Config:
        from_attributes = True

class VendorCreate(BaseModel):
    name: str
    category: Optional[str] = None
    criticality: str
    owner: Optional[str] = None
    status: str = "Active"
    inherent_risk: int = 1
    residual_risk: Optional[int] = None
    last_assessed: Optional[date] = None

class VendorOut(VendorCreate):
    id: int
    class Config:
        from_attributes = True

class AssessmentCreate(BaseModel):
    vendor_id: int
    date: date
    score: int
    findings: Optional[str] = None
    decision: str

class AssessmentOut(AssessmentCreate):
    id: int
    class Config:
        from_attributes = True

class PolicyCreate(BaseModel):
    title: str
    owner: str
    department: Optional[str] = None
    version: str = "1.0"
    review_date: Optional[date] = None

class PolicyOut(PolicyCreate):
    id: int
    status: str
    class Config:
        from_attributes = True

class AttestationCampaignCreate(BaseModel):
    title: str
    policy_id: int
    audience: str = "All Employees"
    owner: Optional[str] = None
    due_date: Optional[date] = None
    status: str = "Active"

class AttestationCampaignOut(AttestationCampaignCreate):
    id: int
    class Config:
        from_attributes = True
