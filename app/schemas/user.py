from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    is_active: bool
    role_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class RoleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)


class PermissionCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    description: str | None = None


class RolePermissionsUpdate(BaseModel):
    permission_ids: list[int]

class UserRoleUpdate(BaseModel):
    role_id: int = Field(gt=0)