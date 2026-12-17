from pathlib import Path
from fastapi import FastAPI
from app.core.config import settings
from app.database import Base, engine, SessionLocal
from app import models  # noqa: F401
from app.models import Role, Permission, User
from app.core.security import hash_password
from app.routers import auth, users, roles, documents, notifications

app = FastAPI(
    title="Document Management and Notification System",
    description="RBAC-protected document upload and notification API",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(roles.router)
app.include_router(documents.router)
app.include_router(notifications.router)


def initialize_default_data():
    """Create standard roles, permissions and the first admin if absent."""
    db = SessionLocal()
    try:
        permission_names = [
            "user:manage",
            "role:manage",
            "document:upload",
            "document:view_all",
            "document:approve",
        ]
        permissions = {}
        for name in permission_names:
            permission = db.query(Permission).filter_by(name=name).first()
            if permission is None:
                permission = Permission(name=name, description=f"Allows {name}")
                db.add(permission)
            permissions[name] = permission
        db.flush()

        role_specs = {
            "admin": permission_names,
            "manager": ["document:upload", "document:view_all", "document:approve"],
            "employee": ["document:upload"],
        }
        roles_by_name = {}
        for role_name, allowed in role_specs.items():
            role = db.query(Role).filter_by(name=role_name).first()
            if role is None:
                role = Role(name=role_name)
                db.add(role)
            role.permissions = [permissions[name] for name in allowed]
            roles_by_name[role_name] = role
        db.flush()

        admin = db.query(User).filter_by(email=settings.ADMIN_EMAIL.lower()).first()
        if admin is None:
            admin = User(
                username="admin",
                email=settings.ADMIN_EMAIL.lower(),
                hashed_password=hash_password(settings.ADMIN_PASSWORD),
                role=roles_by_name["admin"],
                is_active=True,
            )
            db.add(admin)
        db.commit()
    finally:
        db.close()


@app.on_event("startup")
def startup():
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    initialize_default_data()


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "message": "Document Management API is running"}
