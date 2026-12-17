from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies.auth import get_current_user


def require_permission(permission_name: str):
    def checker(
        current_user=Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        # Reload role/permissions through the current database session.
        db.refresh(current_user)
        if current_user.role is None:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No role assigned")
        permission_names = {p.name for p in current_user.role.permissions}
        if permission_name not in permission_names:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permission")
        return current_user
    return checker
