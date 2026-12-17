from datetime import datetime
from typing import Literal
from pydantic import BaseModel,ConfigDict,EmailStr,Field,field_validator
Role=Literal["admin","analyst","viewer"]
class LoginRequest(BaseModel):
    email:EmailStr
    password:str=Field(min_length=1,max_length=128)
class TokenResponse(BaseModel):
    access_token:str
    token_type:str="bearer"
    expires_in:int
class UserCreate(BaseModel):
    email:EmailStr
    password:str=Field(min_length=12,max_length=128)
    role:Role="viewer"
    @field_validator("email")
    @classmethod
    def normalize_email(cls,value:str)->str: return value.strip().lower()
class UserRead(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int
    email:EmailStr
    role:Role
    active:bool
    created_at:datetime
