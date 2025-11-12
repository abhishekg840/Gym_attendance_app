from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from . import models, database, crud, schemas
from .routes import auth, members, attendance, dashboard, member_auth, member_dashboard
import os, json

# ✅ Create DB tables
models.Base.metadata.create_all(bind=database.engine)

# ✅ Initialize FastAPI app
app = FastAPI(title="Gym Management API")

# ✅ CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production if needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Serve static assets
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
app.mount("/qr_codes", StaticFiles(directory="qr_codes"), name="qr_codes")

# ✅ Serve frontend HTML pages
@app.get("/")
@app.get("/index.html")
def serve_index():
    return FileResponse("frontend/index.html")

@app.get("/dashboard.html")
def serve_dashboard():
    return FileResponse("frontend/dashboard.html")

@app.get("/members.html")
def serve_members():
    return FileResponse("frontend/members.html")

@app.get("/attendance.html")
def serve_attendance():
    return FileResponse("frontend/attendance.html")

@app.get("/member_login.html")
def serve_member_login():
    return FileResponse("frontend/member_login.html")

@app.get("/member_dashboard.html")
def serve_member_dashboard():
    return FileResponse("frontend/member_dashboard.html")

# ✅ Include API routers
app.include_router(auth.router, prefix="/api/auth", tags=["Admin Auth"])
app.include_router(members.router, prefix="/api/members", tags=["Members"])
app.include_router(attendance.router, prefix="/api/attendance", tags=["Attendance"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(member_auth.router, prefix="/api/member", tags=["Member Auth"])
app.include_router(member_dashboard.router, prefix="/api/member", tags=["Member Dashboard"])

# ✅ Create default admin user on startup
@app.on_event("startup")
def create_initial_admin_user():
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "adminpass"
    admin_created_flag = "backend/admin_user.json"
    db = database.SessionLocal()
    try:
        if not os.path.exists(admin_created_flag):
            user = crud.get_user_by_username(db, username=ADMIN_USERNAME)
            if not user:
                admin_user = schemas.UserCreate(username=ADMIN_USERNAME, password=ADMIN_PASSWORD)
                crud.create_user(db, admin_user)
                with open(admin_created_flag, 'w') as f:
                    json.dump({"username": ADMIN_USERNAME, "created": True}, f)
    finally:
        db.close()

# ✅ Debug route to list all registered routes
@app.get("/debug/routes")
def list_routes():
    return [{"path": route.path, "methods": list(route.methods)} for route in app.router.routes]