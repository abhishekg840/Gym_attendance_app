# backend/routes/dashboard.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import crud, schemas, security, database, models

router = APIRouter()
Protected = Depends(security.get_current_user)

@router.get("/stats", response_model=schemas.DashboardStats)
def get_dashboard_statistics(db: Session = Depends(database.get_db), current_user: models.User = Protected):
    return crud.get_dashboard_stats(db)

@router.get("/chart-data", response_model=schemas.AttendanceChartData)
def get_chart_data(db: Session = Depends(database.get_db), current_user: models.User = Protected):
    return crud.get_attendance_chart_data(db)