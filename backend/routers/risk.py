from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Risk
from ..schemas import RiskCreate, RiskOut
from ..utils.auth import require_roles

router = APIRouter()

@router.post("/", response_model=RiskOut)
def create_risk(payload: RiskCreate, db: Session = Depends(get_db), user=Depends(require_roles(["risk"]))):
    obj = Risk(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    out = RiskOut.model_validate(obj)
    out.score = obj.likelihood * obj.impact
    return out

@router.get("/", response_model=list[RiskOut])
def list_risks(db: Session = Depends(get_db), user=Depends(require_roles(["risk", "viewer", "auditor"]))):
    result = []
    for r in db.query(Risk).all():
        out = RiskOut.model_validate(r)
        out.score = r.likelihood * r.impact
        result.append(out)
    return result
