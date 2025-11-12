from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import database, models, schemas, crud, security
from fastapi.responses import FileResponse
import qrcode
import os

router = APIRouter()
get_db = database.get_db

@router.get("/", response_model=list[schemas.MemberOut])
def get_members(db: Session = Depends(get_db), user: models.User = Depends(security.get_current_user)):
    return crud.get_all_members(db)

@router.post("/", response_model=schemas.Member)
def create_member(member: schemas.MemberCreate, db: Session = Depends(get_db), user: models.User = Depends(security.get_current_user)):
    return crud.create_member(db, member)

@router.get("/{member_id}", response_model=schemas.Member)
def get_member(member_id: int, db: Session = Depends(get_db), user: models.User = Depends(security.get_current_user)):
    member = crud.get_member_by_id(db, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return member

@router.put("/{member_id}", response_model=schemas.Member)
def update_member(member_id: int, member: schemas.MemberUpdate, db: Session = Depends(get_db), user: models.User = Depends(security.get_current_user)):
    updated = crud.update_member(db, member_id, member)
    if not updated:
        raise HTTPException(status_code=404, detail="Member not found")
    return updated

@router.delete("/{member_id}")
def delete_member(member_id: int, db: Session = Depends(get_db), user: models.User = Depends(security.get_current_user)):
    deleted = crud.delete_member(db, member_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Member not found")
    return {"message": "Member deleted"}

@router.get("/qr/{member_id}")
def get_qr(member_id: int, db: Session = Depends(get_db), user: models.User = Depends(security.get_current_user)):
    member = crud.get_member_by_id(db, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    qr_path = f"qr_codes/{member.id}.png"
    if not os.path.exists(qr_path):
        qr = qrcode.make(str(member.id))
        qr.save(qr_path)

    return FileResponse(qr_path, media_type="image/png")