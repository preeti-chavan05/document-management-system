from sqlalchemy.orm import Session
from app.models import User, Role


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email.lower()).first()


def get_default_role(db: Session) -> Role:
    role = db.query(Role).filter(Role.name == "employee").first()
    if role is None:
        raise RuntimeError("Default employee role has not been initialized")
    return role
