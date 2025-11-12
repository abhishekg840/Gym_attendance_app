from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional, List

# ✅ Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class UserCreate(BaseModel):
    username: str
    password: str

class User(BaseModel):
    id: int
    username: str

    class Config:
        orm_mode = True

# ✅ Member Schemas
class MemberBase(BaseModel):
    name: str
    phone: str
    plan: str
    start_date: date
    expiry_date: date

class MemberCreate(MemberBase):
    password: str  # ✅ For member login

class MemberUpdate(MemberBase):
    password: Optional[str] = None

class Member(MemberBase):
    id: int
    qr_path: Optional[str]  # ✅ For QR display

    class Config:
        orm_mode = True

# ✅ Attendance Schema
class Attendance(BaseModel):
    id: int
    member_id: int
    timestamp: datetime
    member_name: str

    class Config:
        orm_mode = True

# ✅ Dashboard Stats
class DashboardStats(BaseModel):
    total_members: int
    active_members: int
    expiring_soon_members: int
    expired_members: int

# ✅ Attendance Chart
class AttendanceChartData(BaseModel):
    labels: List[str]
    data: List[int]