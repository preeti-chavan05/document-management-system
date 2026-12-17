from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Role, Permission
from app.schemas.user import RoleCreate, PermissionCreate, RolePermissionsUpdate
from app.dependencies.permissions import can_manage_roles

router = APIRouter(tags=["Roles and Permissions"])


@router.post("/roles", status_code=201)
def create_role(data: RoleCreate, db: Session = Depends(get_db), _admin=Depends(can_manage_roles)):
    name = data.name.lower().strip()
    if db.query(Role).filter(Role.name == name).first():
        raise HTTPException(status_code=409, detail="Role already exists")
    role = Role(name=name)
    db.add(role)
    db.commit()
    db.refresh(role)
    return {"id": role.id, "name": role.name}


@router.post("/permissions", status_code=201)
def create_permission(data: PermissionCreate, db: Session = Depends(get_db), _admin=Depends(can_manage_roles)):
    name = data.name.lower().strip()
    if db.query(Permission).filter(Permission.name == name).first():
        raise HTTPException(status_code=409, detail="Permission already exists")
    permission = Permission(name=name, description=data.description)
    db.add(permission)
    db.commit()
    db.refresh(permission)
    return {"id": permission.id, "name": permission.name}


@router.put("/roles/{role_id}/permissions")
def set_role_permissions(
    role_id: int,
    data: RolePermissionsUpdate,
    db: Session = Depends(get_db),
    _admin=Depends(can_manage_roles),
):
    role = db.query(Role).filter(Role.id == role_id).first()
    if role is None:
        raise HTTPException(status_code=404, detail="Role not found")
    permissions = db.query(Permission).filter(Permission.id.in_(data.permission_ids)).all()
    if len(permissions) != len(set(data.permission_ids)):
        raise HTTPException(status_code=400, detail="One or more permission IDs are invalid")
    role.permissions = permissions
    db.commit()
    return {"role": role.name, "permissions": [p.name for p in permissions]}
