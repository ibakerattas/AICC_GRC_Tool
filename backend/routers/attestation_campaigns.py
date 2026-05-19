from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import AttestationCampaign, Policy
from ..schemas import AttestationCampaignCreate, AttestationCampaignOut
from ..utils.auth import require_roles

router = APIRouter()

@router.post("/", response_model=AttestationCampaignOut)
def create_campaign(payload: AttestationCampaignCreate, db: Session = Depends(get_db), user=Depends(require_roles(["policy"]))):
    if not db.query(Policy).filter(Policy.id == payload.policy_id).first():
        raise HTTPException(404, "Policy not found")
    obj = AttestationCampaign(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.get("/", response_model=list[AttestationCampaignOut])
def list_campaigns(db: Session = Depends(get_db), user=Depends(require_roles(["policy", "auditor", "viewer"]))):
    return db.query(AttestationCampaign).all()
