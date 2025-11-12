from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from .. import models, schemas, security, database

router = APIRouter()
get_db = database.get_db

@router.post("/member/token", response_model=schemas.Token)
def member_login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    member = db.query(models.Member).filter(models.Member.phone == form_data.username).first()
    if not member or not security.verify_password(form_data.password, member.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = security.create_access_token(data={"sub": member.phone})
    return {"access_token": token, "token_type": "bearer"}