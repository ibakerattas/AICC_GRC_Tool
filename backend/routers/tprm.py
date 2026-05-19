from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from collections import Counter
from typing import Optional
from ..database import get_db
from ..models import Vendor, Assessment
from ..schemas import VendorCreate, VendorOut, AssessmentCreate, AssessmentOut
from ..utils.auth import require_roles

router = APIRouter()

@router.post("/vendors", response_model=VendorOut)
def create_vendor(payload: VendorCreate, db: Session = Depends(get_db), user=Depends(require_roles(["tprm"]))):
    obj = Vendor(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.get("/vendors", response_model=list[VendorOut])
def list_vendors(status: Optional[str] = Query(None), db: Session = Depends(get_db), user=Depends(require_roles(["tprm", "auditor", "viewer"]))):
    q = db.query(Vendor)
    if status:
        q = q.filter(Vendor.status == status)
    return q.all()

@router.post("/assessments", response_model=AssessmentOut)
def create_assessment(payload: AssessmentCreate, db: Session = Depends(get_db), user=Depends(require_roles(["tprm"]))):
    if not db.query(Vendor).filter(Vendor.id == payload.vendor_id).first():
        raise HTTPException(404, "Vendor not found")
    obj = Assessment(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.get("/assessments", response_model=list[AssessmentOut])
def list_assessments(vendor_id: Optional[int] = Query(None), db: Session = Depends(get_db), user=Depends(require_roles(["tprm", "auditor", "viewer"]))):
    q = db.query(Assessment)
    if vendor_id:
        q = q.filter(Assessment.vendor_id == vendor_id)
    return q.all()

@router.get("/summary")
def summary(db: Session = Depends(get_db), user=Depends(require_roles(["tprm", "auditor", "viewer"]))):
    vendors = db.query(Vendor).all()
    assessments = db.query(Assessment).all()
    return {"vendors_total": len(vendors), "by_criticality": dict(Counter([v.criticality for v in vendors])), "assessments_total": len(assessments), "decisions": dict(Counter([a.decision for a in assessments]))}
