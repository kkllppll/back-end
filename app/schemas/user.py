from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime
from uuid import UUID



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
    
    username: Optional[str] = None
    email: Optional[EmailStr] = None




class UsersListResponse(BaseModel):
  
    model_config = ConfigDict(from_attributes=True)

    users: list[UserSchema]
    total: int




class UserDetailResponse(BaseModel):
  
    model_config = ConfigDict(from_attributes=True)

    user: UserSchema