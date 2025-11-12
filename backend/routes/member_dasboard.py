from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from jose import jwt, JWTError
from .. import models, schemas, security, database

router = APIRouter()
get_db = database.get_db
oauth2_scheme = security.oauth2_scheme
SECRET_KEY = security.SECRET_KEY
ALGORITHM = security.ALGORITHM

@router.get("/member/me", response_model=schemas.Member)
def get_member_info(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        phone = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM]).get("sub")
        if phone is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token decode failed")

    member = db.query(models.Member).filter(models.Member.phone == phone).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return member

@router.get("/member/attendance", response_model=List[schemas.Attendance])
def get_attendance(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        phone = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM]).get("sub")
        if phone is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token decode failed")

    member = db.query(models.Member).filter(models.Member.phone == phone).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    return db.query(models.Attendance).filter_by(member_id=member.id).order_by(models.Attendance.timestamp.desc()).all()