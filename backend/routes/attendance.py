# backend/routes/attendance.py
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
import io, csv
from .. import crud, schemas, security, database, models
from datetime import date

router = APIRouter()
Protected = Depends(security.get_current_user)

@router.post("/mark", response_model=schemas.Attendance)
def mark_member_attendance(attendance: schemas.AttendanceBase, db: Session = Depends(database.get_db), current_user: models.User = Protected):
    result = crud.mark_attendance(db, member_id=attendance.member_id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result["attendance"]

@router.get("/today", response_model=List[schemas.Attendance])
def get_todays_attendance_list(db: Session = Depends(database.get_db), current_user: models.User = Protected):
    return crud.get_todays_attendance(db)

@router.get("/export-csv")
def export_attendance_csv(db: Session = Depends(database.get_db), current_user: models.User = Protected):
    attendance_list = crud.get_todays_attendance(db)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Member ID", "Member Name", "Timestamp"])
    for record in attendance_list:
        writer.writerow([
            record.member_id,
            record.member_name,
            record.timestamp.strftime("%Y-%m-%d %I:%M:%S %p")
        ])
    output.seek(0)
    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=attendance_{date.today()}.csv"}
    )