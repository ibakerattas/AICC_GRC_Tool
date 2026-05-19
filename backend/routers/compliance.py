from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import date, timedelta
import os
from ..database import get_db
from ..models import Control, ControlTest, ControlEvidence
from ..schemas import ControlCreate, ControlOut, ControlTestCreate, ControlTestOut
from ..utils.auth import require_roles

router = APIRouter()

@router.post("/", response_model=ControlOut)
def create_control(payload: ControlCreate, db: Session = Depends(get_db), user=Depends(require_roles(["compliance"]))):
    obj = Control(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.get("/", response_model=list[ControlOut])
def list_controls(db: Session = Depends(get_db), user=Depends(require_roles(["compliance", "auditor", "viewer"]))):
    return db.query(Control).all()

@router.post("/tests", response_model=ControlTestOut)
def log_test(payload: ControlTestCreate, db: Session = Depends(get_db), user=Depends(require_roles(["compliance", "auditor"]))):
    if not db.query(Control).filter(Control.id == payload.control_id).first():
        raise HTTPException(404, "Control not found")
    obj = ControlTest(**payload.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

@router.get("/tests", response_model=list[ControlTestOut])
def list_tests(control_id: int, db: Session = Depends(get_db), user=Depends(require_roles(["compliance", "auditor", "viewer"]))):
    return db.query(ControlTest).filter(ControlTest.control_id == control_id).all()

@router.post("/evidence/{control_id}")
async def upload_evidence(control_id: int, file: UploadFile = File(...), db: Session = Depends(get_db), user=Depends(require_roles(["compliance", "auditor"]))):
    if not db.query(Control).filter(Control.id == control_id).first():
        raise HTTPException(404, "Control not found")
    folder = os.path.join("uploads", "compliance", str(control_id))
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, file.filename)
    with open(path, "wb") as f:
        f.write(await file.read())
    ev = ControlEvidence(control_id=control_id, filename=file.filename, path=path, uploaded_by=user.username)
    db.add(ev); db.commit(); db.refresh(ev)
    return {"id": ev.id, "filename": ev.filename, "url": f"/api/compliance/evidence/{ev.id}/download"}

@router.get("/evidence/{control_id}")
def list_evidence(control_id: int, db: Session = Depends(get_db), user=Depends(require_roles(["compliance", "auditor", "viewer"]))):
    rows = db.query(ControlEvidence).filter(ControlEvidence.control_id == control_id).all()
    return [{"id": r.id, "filename": r.filename, "uploaded_at": str(r.uploaded_at), "uploaded_by": r.uploaded_by, "url": f"/api/compliance/evidence/{r.id}/download"} for r in rows]

@router.get("/evidence/{evidence_id}/download")
def download_evidence(evidence_id: int, db: Session = Depends(get_db), user=Depends(require_roles(["compliance", "auditor", "viewer"]))):
    row = db.query(ControlEvidence).filter(ControlEvidence.id == evidence_id).first()
    if not row or not os.path.exists(row.path):
        raise HTTPException(404, "File not found")
    return FileResponse(row.path, filename=row.filename)

@router.get("/calendar")
def calendar(days: int = 30, db: Session = Depends(get_db), user=Depends(require_roles(["compliance", "auditor", "viewer"]))):
    today = date.today()
    horizon = today + timedelta(days=days)
    rows = db.query(Control).filter(Control.next_due != None).all()
    upcoming = [{"id": r.id, "name": r.name, "framework": r.framework, "owner": r.owner, "next_due": r.next_due.isoformat()} for r in rows if today <= r.next_due <= horizon]
    return {"today": today.isoformat(), "horizon": horizon.isoformat(), "upcoming": upcoming}
