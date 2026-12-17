from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas.user import UserOut
from app.dependencies.auth import get_current_user
from app.dependencies.permissions import can_manage_users
from fastapi import HTTPException
from app.models import Role
from app.schemas.user import UserRoleUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserOut)
def read_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/", response_model=list[UserOut])
def list_users(
    _admin: User = Depends(can_manage_users),
    db: Session = Depends(get_db),
):
    return db.query(User).order_by(User.id).all()

@router.patch("/{user_id}/role", response_model=UserOut)
def update_user_role(
    user_id: int,
    data: UserRoleUpdate,
    _admin: User = Depends(can_manage_users),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    role = db.query(Role).filter(Role.id == data.role_id).first()

    if role is None:
        raise HTTPException(status_code=404, detail="Role not found")

    user.role = role
    db.commit()
    db.refresh(user)

    return user