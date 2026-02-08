from typing import Any
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from abc import ABC, abstractmethod
from db1.model.models import User,Post


password_context = CryptContext(schemes=["argon2"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login")

class Utils:
    @staticmethod
    def password_hash(password):
        return password_context.hash(password)
    @staticmethod
    def password_verify(password, password_hash):
        return password_context.verify(password, password_hash)
class BaseUserPolicy(ABC):
    def __init__(self, user:User):
        self.user = user
    @abstractmethod
    def can_read(self,user:User):
        pass
    @abstractmethod
    def can_update(self,user:User):
        pass
    @abstractmethod
    def can_delete(self,user:User):
        pass
class UserPolicy(BaseUserPolicy):
    def can_read(self, user:User):
        return self.user.role =='admin' or self.user.id == user.id
    def can_update(self, user:User):
        return self.user.role =='admin' or self.user.id == user.id
    def can_delete(self, user:User):
        return self.user.role =='admin'
class BasePostPolicy(ABC):
    def __init__(self, user:User):
        self.user = user
    @abstractmethod
    def can_read(self,post:Post):
        pass
    @abstractmethod
    def can_create(self,post:Post):
        pass
    @abstractmethod
    def can_update(self,post:Post):
        pass
    @abstractmethod
    def can_delete(self,post:Post):
        pass
class PostPolicy(BasePostPolicy):
    def can_read(self,post:Post):
        return self.user.role =='admin' or self.user.id == post.author_id
    def can_create(self,post:Post):
        return self.user.role =='admin' or self.user.id == post.author_id
    def can_update(self,post:Post):
        return self.user.role =='admin' or self.user.id == post.author_id
    def can_delete(self,post:Post):
        return self.user.role =='admin' or self.user.id == post.author_id
class BaseService(ABC):
    @abstractmethod
    async def get_all(self):
        pass
    @abstractmethod
    async def get_by_id(self,obj_id:int):
        pass
    @abstractmethod
    async def update(self,obj_id:int,obj_in:Any):
        pass
    @abstractmethod
    async def delete(self,obj_id:int):
        pass
class CreateService(ABC):
    @abstractmethod
    async def create(self,obj_in:Any):
        pass





