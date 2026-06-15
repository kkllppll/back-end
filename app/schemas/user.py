from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime
from uuid import UUID
import uuid



class UserSchema(BaseModel):
   
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    username: str
    is_active: bool
    created_at: datetime
    updated_at: datetime




class SignInRequest(BaseModel):
   
    email: EmailStr
    password: str




class SignUpRequest(BaseModel):
    
    email: EmailStr
    username: str
    password: str




class UserUpdateRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")
    
    username: Optional[str] = None
    password: Optional[str] = None



class UsersListResponse(BaseModel):
  
    model_config = ConfigDict(from_attributes=True)

    users: list[UserSchema]
    total: int




class UserDetailResponse(BaseModel):
  
    model_config = ConfigDict(from_attributes=True)

    user: UserSchema


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    username: str

    model_config = ConfigDict(from_attributes=True)