from pydantic import BaseModel, ConfigDict
from datetime import date, datetime
from typing import Optional, List

# Auth models
class UserCreate(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Member models
class MemberBase(BaseModel):
    name: str
    phone: str
    plan: str
    start_date: date
    expiry_date: date

class MemberCreate(MemberBase):
    pass

class MemberUpdate(MemberBase):
    pass

class Member(MemberBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class MemberOut(MemberBase):
    id: int
    status: str
    remaining_days: int

# Attendance models
class AttendanceBase(BaseModel):
    member_id: int

class Attendance(AttendanceBase):
    id: int
    timestamp: datetime
    member_name: str
    model_config = ConfigDict(from_attributes=True)

# Dashboard models
class DashboardStats(BaseModel):
    total_members: int
    active_members: int
    expiring_soon_members: int
    expired_members: int

class AttendanceChartData(BaseModel):
    labels: List[str]
    data: List[int]