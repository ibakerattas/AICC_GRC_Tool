from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
from datetime import date
from ..database import get_db
from ..models import Policy, PolicyDocument, PolicyAttestation
from ..schemas import PolicyCreate, PolicyOut
from ..utils.auth import require_roles, get_current_user

router = APIRouter()

@router.post("/", response_model=PolicyOut)
def create_policy(payload: PolicyCreate, db: Session = Depends(get_db), user=Depends(require_roles(["policy"]))):
    obj = Policy(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.get("/", response_model=list[PolicyOut])
def list_policies(db: Session = Depends(get_db), user=Depends(require_roles(["policy", "auditor", "viewer"]))):
    return db.query(Policy).all()

@router.post("/{policy_id}/status")
def update_status(policy_id: int, status: str, db: Session = Depends(get_db), user=Depends(require_roles(["policy"]))):
    p = db.query(Policy).filter(Policy.id == policy_id).first()
    if not p:
        raise HTTPException(404, "Policy not found")
    p.status = status
    db.commit()
    return {"id": p.id, "status": p.status}

@router.post("/{policy_id}/upload")
async def upload_policy_doc(policy_id: int, file: UploadFile = File(...), db: Session = Depends(get_db), user=Depends(require_roles(["policy"]))):
    p = db.query(Policy).filter(Policy.id == policy_id).first()
    if not p:
        raise HTTPException(404, "Policy not found")
    folder = os.path.join("uploads", "policies", str(policy_id))
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, file.filename)
    with open(path, "wb") as f:
        f.write(await file.read())
    doc = PolicyDocument(policy_id=policy_id, filename=file.filename, path=path, uploaded_by=user.username)
    db.add(doc); db.commit(); db.refresh(doc)
    return {"id": doc.id, "filename": doc.filename, "url": f"/api/policy/document/{doc.id}/download"}

@router.get("/document/{doc_id}/download")
def download_policy_doc(doc_id: int, db: Session = Depends(get_db), user=Depends(require_roles(["policy", "auditor", "viewer"]))):
    row = db.query(PolicyDocument).filter(PolicyDocument.id == doc_id).first()
    if not row or not os.path.exists(row.path):
        raise HTTPException(404, "Document not found")
    return FileResponse(row.path, filename=row.filename)

@router.post("/{policy_id}/attest")
def attest(policy_id: int, notes: str = "", db: Session = Depends(get_db), user=Depends(get_current_user)):
    p = db.query(Policy).filter(Policy.id == policy_id).first()
    if not p:
        raise HTTPException(404, "Policy not found")
    a = PolicyAttestation(policy_id=policy_id, username=user.username, date=date.today(), status="Acknowledged", notes=notes)
    db.add(a); db.commit(); db.refresh(a)
    return {"id": a.id, "policy_id": policy_id, "username": user.username, "status": a.status}

@router.get("/{policy_id}/attestations")
def list_attestations(policy_id: int, db: Session = Depends(get_db), user=Depends(require_roles(["policy", "auditor"]))):
    rows = db.query(PolicyAttestation).filter(PolicyAttestation.policy_id == policy_id).all()
    return [{"id": r.id, "username": r.username, "date": r.date.isoformat(), "status": r.status, "notes": r.notes} for r in rows]
