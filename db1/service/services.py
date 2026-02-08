from fastapi_pagination.ext.sqlalchemy import paginate
from sqlalchemy.orm import joinedload,selectinload
import json
from db1.pydantic.pydantics import UserOut, PostOut, UpdateUser, CreatePost, UpdatePost
from db1.model.models import User,Post
from fastapi import HTTPException
from db1.database.databases import AsyncSession
from db1.security.securities import Utils, BaseService, UserPolicy, PostPolicy
from sqlalchemy import select
from db1.security.securities import BaseService,CreateService
from db1.filter.filters import UserFilter,PostFilter
from config import settings


class AuthService:
    def __init__(self,db:AsyncSession):
        self.db = db
    async def register_user(self,username:str,password:str,email:str):
        result=await self.db.execute(select(User).where(User.username==username))
        user=result.scalars().first()
        if user:
            raise HTTPException(status_code=409,detail="User already exists")
        result1=await self.db.execute(select(User).where(User.email==email))
        user1=result1.scalars().first()
        if user1:
            raise HTTPException(status_code=409,detail="User already exists")
        hashed_password=Utils.password_hash(password)
        new_user=User(username=username,email=email,hashed_password=hashed_password,role="user")
        self.db.add(new_user)
        await self.db.commit()
        await self.db.refresh(new_user)
        return new_user
    async def login_user(self,username:str,password:str):
        result=await self.db.execute(select(User).where(User.username==username))
        user=result.scalars().first()
        if not user or not Utils.password_verify(password,user.hashed_password):
            raise HTTPException(status_code=401,detail="Incorrect username or password")
        return user
class UserService(BaseService):
    def __init__(self,db:AsyncSession,redis_conn,policy:UserPolicy):
        self.db = db
        self.redis=redis_conn
        self.policy=policy
    async def get_all_users(self,user_filter:UserFilter):
        result=select(User).options(joinedload(User.profile),selectinload(User.refresh_tokens),selectinload(User.posts))
        user=user_filter.filter(result)
        return paginate(self.db,user)
    async def get_by_id(self,user_id:int):
        cache_key=f'user:{user_id}'
        cache_user=await self.redis.get(cache_key)
        if cache_user:
            return json.loads(cache_user)
        result=await self.db.execute(select(User).options(joinedload(User.profile),selectinload(User.refresh_tokens),selectinload(User.posts)).where(User.id == user_id))
        user=result.scalars().first()
        if not user:
            raise HTTPException(status_code=404,detail="Not Found")
        if not self.policy.can_read(user):
            raise HTTPException(status_code=403,detail="Forbidden")
        user_pydantic=UserOut.model_validate(user)
        user_json=user_pydantic.model_dump()
        await self.redis.set(cache_key,user_pydantic.model_dump_json(),ex=settings.REDIS_TIME)
        return user_json
    async def update(self,user_id:int,user_in:UpdateUser):
        result=await self.db.execute(select(User).where(User.id == user_id))
        user=result.scalars().first()
        if not user:
            raise HTTPException(status_code=404,detail="Not Found")
        if not self.policy.can_update(user):
            raise HTTPException(status_code=403, detail="Forbidden")
        if user_in.username is not None:
            user.username=user_in.username
        if user_in.email is not None:
            user.email=user_in.email
        if user_in.role is not None:
            user.role=user_in.role
        if user_in.password is not None:
            user.hashed_password=Utils.password_hash(user_in.password)
        await self.db.commit()
        await self.db.refresh(user)
        await self.redis.delete(f'user:{user_id}')
        return user
    async def delete(self,user_id:int):
        result=await self.db.execute(select(User).where(User.id == user_id))
        user=result.scalars().first()
        if not user:
            raise HTTPException(status_code=404,detail="Not Found")
        if not self.policy.can_delete(user):
            raise HTTPException(status_code=403, detail="Forbidden")
        await self.db.delete(user)
        await self.db.commit()
        await self.redis.delete(f'user:{user_id}')
        return user
class PostService(BaseService,CreateService):
    def __init__(self,db:AsyncSession,redis_conn,policy:PostPolicy):
        self.db = db
        self.redis=redis_conn
        self.policy=policy
    async def get_all(self,post_filter:PostFilter):
        result=select(Post).options(joinedload(Post.author))
        post=post_filter.filter(result)
        return paginate(self.db,post)
    async def get_by_id(self,post_id:int):
        cache_key=f'post:{post_id}'
        cache_post=await self.redis.get(cache_key)
        if cache_post:
            return json.loads(cache_post)
        result=await self.db.execute(select(Post).options(joinedload(Post.author)).where(Post.id == post_id))
        post=result.scalars().first()
        if not post:
            raise HTTPException(status_code=404,detail="Not Found")
        if not self.policy.can_read(post):
            raise HTTPException(status_code=403, detail="Forbidden")
        post_pydantic=PostOut.model_validate(post)
        post_json=post_pydantic.model_dump()
        await self.redis.set(cache_key,post_pydantic.model_dump_json(),ex=settings.REDIS_TIME)
        return post_json
    async def create(self,post:CreatePost):
        result=await self.db.execute(select(User).where(User.id == post.author_id))
        check_author=result.scalars().first()
        if not check_author:
            raise HTTPException(status_code=404,detail="Author not found")
        result1=await self.db.execute(select(Post).where(Post.title == post.title))
        check_post=result1.scalars().first()
        if check_post:
            raise HTTPException(status_code=409,detail="Post already exists")
        if not self.policy.can_create(check_author):
            raise HTTPException(status_code=403, detail="Forbidden")
        new_post=Post(title=post.title,content=post.content,author_id=self.policy.user.id,created_at=post.created_at)
        self.db.add(new_post)
        await self.db.commit()
        await self.db.refresh(new_post)
        return new_post
    async def update(self,post_id:int,post_in:UpdatePost):
        result=await self.db.execute(select(Post).where(Post.id == post_id))
        post=result.scalars().first()
        if not post:
            raise HTTPException(status_code=404,detail="Not Found")
        if not self.policy.can_update(post):
            raise HTTPException(status_code=403, detail="Forbidden")
        if post_in.title is not None:
            post.title=post_in.title
        if post_in.content is not None:
            post.content=post_in.content
        if post_in.created_at is not None:
            post.created_at=post_in.created_at
        await self.db.commit()
        await self.db.refresh(post)
        await self.redis.delete(f'post:{post_id}')
        return post
    async def delete(self,post_id:int):
        result=await self.db.execute(select(Post).where(Post.id == post_id))
        post=result.scalars().first()
        if not post:
            raise HTTPException(status_code=404,detail="Not Found")
        if not self.policy.can_delete(post):
            raise HTTPException(status_code=403, detail="Forbidden")
        await self.db.delete(post)
        await self.db.commit()
        await self.redis.delete(f'post:{post_id}')
        return post








