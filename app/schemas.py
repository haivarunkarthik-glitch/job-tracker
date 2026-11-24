from datetime import date
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from app.models import Status


class UserCreate(BaseModel):
    email : EmailStr
    password : str = Field(min_length = 8, max_length = 64)

class UserOut(BaseModel):
    id : int
    email : EmailStr
    model_config = ConfigDict(from_attributes= True)

class Token (BaseModel):
    access_token : str
    token_type : str = "bearer"

class ApplicationCreate(BaseModel):
    company : str = Field(min_length= 1 , max_length= 200)
    role : str = Field(min_length= 1 , max_length= 200)
    link : str | None = Field(default= None , max_length= 200)
    status : Status = Status.applied
    date_applied: date = Field(default_factory=date.today)
    notes: str | None = None
    
class ApplicationUpdate(BaseModel):
    company: str | None = Field(default=None, min_length=1, max_length=200)
    role: str | None = Field(default=None, min_length=1, max_length=200)
    link: str | None = Field(default=None, max_length=500)
    status: Status | None = None
    date_applied: date | None = None
    notes: str | None = None

class ApplicationOut(ApplicationCreate):
    id : int
    model_config = ConfigDict(from_attributes=True)

class Page( BaseModel):
    items : list[ApplicationOut]
    total : int 
    page : int
    page_size : int


class Stats(BaseModel):
    total : int
    by_status : dict[str , int]
    response_rate : float
