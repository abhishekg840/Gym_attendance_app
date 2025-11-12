from sqlalchemy.orm import Session
from datetime import date, datetime, timedelta
from . import models, schemas, security
import qrcode
import os

QR_DIR = "static/qr_codes"
os.makedirs(QR_DIR, exist_ok=True)

# --- User CRUD ---
def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = security.get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Member CRUD ---
def create_member(db: Session, member: schemas.MemberCreate):
    hashed_pw = security.get_password_hash(member.password)

    db_member = models.Member(
        name=member.name,
        phone=member.phone,
        plan=member.plan,
        start_date=member.start_date,
        expiry_date=member.expiry_date,
        hashed_password=hashed_pw
    )
    db.add(db_member)
    db.commit()
    db.refresh(db_member)

    qr_data = str(db_member.id)
    qr_img = qrcode.make(qr_data)
    qr_path = os.path.join(QR_DIR, f"{db_member.id}.png")
    qr_img.save(qr_path)

    db_member.qr_path = f"/{qr_path.replace(os.sep, '/')}"
    db.commit()
    db.refresh(db_member)

    return db_member

def get_all_members(db: Session):
    today = date.today()
    members = db.query(models.Member).all()
    result = []
    for m in members:
        remaining = (m.expiry_date - today).days
        status = "Active"
        if remaining < 0:
            status = "Expired"
        elif remaining <= 3:
            status = "Expiring Soon"
        result.append({
            "id": m.id,
            "name": m.name,
            "phone": m.phone,
            "plan": m.plan,
            "start_date": m.start_date,
            "expiry_date": m.expiry_date,
            "status": status,
            "remaining_days": remaining
        })
    return result

def get_members(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Member).offset(skip).limit(limit).all()

def get_member_by_id(db: Session, member_id: int):
    return db.query(models.Member).filter(models.Member.id == member_id).first()

def update_member(db: Session, member_id: int, member_data: schemas.MemberUpdate):
    db_member = db.query(models.Member).filter(models.Member.id == member_id).first()
    if db_member:
        db_member.name = member_data.name
        db_member.phone = member_data.phone
        db_member.plan = member_data.plan
        db_member.start_date = member_data.start_date
        db_member.expiry_date = member_data.expiry_date
        if member_data.password:
            db_member.hashed_password = security.get_password_hash(member_data.password)
        db.commit()
        db.refresh(db_member)
    return db_member

def delete_member(db: Session, member_id: int):
    db_member = db.query(models.Member).filter(models.Member.id == member_id).first()
    if db_member:
        qr_path = os.path.join(QR_DIR, f"{member_id}.png")
        if os.path.exists(qr_path):
            os.remove(qr_path)
        db.delete(db_member)
        db.commit()
        return True
    return False

# --- Attendance CRUD ---
def mark_attendance(db: Session, member_id: int):
    member = get_member_by_id(db, member_id)
    if not member:
        return {"error": "Member not found"}

    today = date.today()
    remaining = (member.expiry_date - today).days
    status = "Active"
    if remaining < 0:
        status = "Expired"
    elif remaining <= 3:
        status = "Expiring Soon"

    if status == "Expired":
        return {"error": f"Membership for {member.name} has expired."}

    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    existing_attendance = db.query(models.Attendance).filter(
        models.Attendance.member_id == member_id,
        models.Attendance.timestamp >= today_start,
        models.Attendance.timestamp <= today_end
    ).first()

    if existing_attendance:
        return {"error": f"Attendance for {member.name} already marked today."}

    db_attendance = models.Attendance(member_id=member_id, timestamp=datetime.now())
    db.add(db_attendance)
    db.commit()
    db.refresh(db_attendance)

    response = schemas.Attendance(
        id=db_attendance.id,
        member_id=db_attendance.member_id,
        timestamp=db_attendance.timestamp,
        member_name=member.name
    )
    return {"success": f"Attendance marked for {member.name}", "attendance": response}

def get_todays_attendance(db: Session):
    today_start = datetime.combine(date.today(), datetime.min.time())
    today_end = datetime.combine(date.today(), datetime.max.time())

    records = db.query(models.Attendance).filter(
        models.Attendance.timestamp >= today_start,
        models.Attendance.timestamp <= today_end
    ).order_by(models.Attendance.timestamp.desc()).all()

    response = []
    for record in records:
        response.append(schemas.Attendance(
            id=record.id,
            member_id=record.member_id,
            timestamp=record.timestamp,
            member_name=record.member.name
        ))
    return response

# --- Dashboard CRUD ---
def get_dashboard_stats(db: Session):
    all_members = db.query(models.Member).all()

    total_members = len(all_members)
    active_members = 0
    expiring_soon_members = 0
    expired_members = 0

    today = date.today()
    for member in all_members:
        remaining = (member.expiry_date - today).days
        if remaining < 0:
            expired_members += 1
        elif remaining <= 3:
            expiring_soon_members += 1
        else:
            active_members += 1

    return schemas.DashboardStats(
        total_members=total_members,
        active_members=active_members,
        expiring_soon_members=expiring_soon_members,
        expired_members=expired_members
    )

def get_attendance_chart_data(db: Session):
    labels = []
    data = []
    today = date.today()

    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_start = datetime.combine(day, datetime.min.time())
        day_end = datetime.combine(day, datetime.max.time())

        count = db.query(models.Attendance).filter(
            models.Attendance.timestamp >= day_start,
            models.Attendance.timestamp <= day_end
        ).count()

        labels.append(day.strftime("%b %d"))
        data.append(count)

    return schemas.AttendanceChartData(labels=labels, data=data)