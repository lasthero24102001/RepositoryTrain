from pydantic import BaseModel,Field, constr, DateTime, ConfigDict
from typing import Optional,List


class CreateUser(BaseModel):
    username: str
    email: str
    password: str=constr(min_length=8,max_length=10)
    role: str="user"
class CreateUserProfile(BaseModel):
    first_name: str
    last_name: str
    bio:str
    avatar_url:str
class CreateRefreshTokenDB(BaseModel):
    token:str
    expires_at:Optional[DateTime]=None
    created_at:Optional[DateTime]=None
class CreatePost(BaseModel):
    title: str
    content: str
    created_at: Optional[DateTime]=None
class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str='Bearer'
class RefreshToken(BaseModel):
    refresh_token: str
class PostOut(BaseModel):
    id:int
    title: str
    content: str
    created_at: Optional[DateTime]=None

    model_config =ConfigDict(from_attributes=True)

class RefreshTokenDBOut(BaseModel):
    id:int
    token: str
    expires_at: Optional[DateTime]=None
    created_at: Optional[DateTime]=None

    model_config =ConfigDict(from_attributes=True)
class UserSimpleOut(BaseModel):
    id:int
    username:str
    email:str
    role:str="user"
    refresh_tokens:List[RefreshTokenDBOut]=Field(default_factory=list)
    posts:List[PostOut]=Field(default_factory=list)

    model_config =ConfigDict(from_attributes=True)

class UserProfileOut(BaseModel):
    id:int
    first_name: str
    last_name: str
    bio: str
    avatar_url: str

    model_config =ConfigDict(from_attributes=True)

class UserOut(BaseModel):
    id:int
    username:str
    email:str
    role:str="user"
    refresh_tokens:List[RefreshTokenDBOut]=Field(default_factory=list)
    posts:List[PostOut]=Field(default_factory=list)

    model_config =ConfigDict(from_attributes=True)
class UpdateUser(BaseModel):
    username: Optional[str]=None
    email:Optional[str]=None
    password:Optional[str]=None
    role:Optional[str]="user"

    model_config =ConfigDict(from_attributes=True)
class UpdateUserProfile(BaseModel):
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    bio:Optional[str]=None
    avatar_url:Optional[str]=None

    model_config =ConfigDict(from_attributes=True)
class UpdatePost(BaseModel):
    title: Optional[str]=None
    content: Optional[str]=None
    created_at: Optional[DateTime]=None

    model_config =ConfigDict(from_attributes=True)





