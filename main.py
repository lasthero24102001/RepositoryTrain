import logging
import redis.asyncio as redis
from contextlib import asynccontextmanager
from fastapi import FastAPI,Request,Depends,HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from fastapi_limiter.depends import RateLimiter
from fastapi_pagination import add_pagination
from fastapi_limiter import FastAPILimiter
from jose import jwt, JWTError
from sqlalchemy import select

from db1.pydantic.pydantics import UserSimpleOut, CreateUser, TokenResponse,RefreshToken
from db1.database.databases import AsyncSession,get_db
from db1.service.services import AuthService
from db1.token.tokens import create_access_token, create_refresh_token, delete_refresh_token, validate_refresh_token, \
    save_refresh_token
from config import settings
from db1.model.models import RefreshTokenDB,User

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = await redis.from_url("redis://localhost:6379",
        decode_responses=True)
    await FastAPILimiter.init(app.state.redis)
    yield
    await app.state.redis.close()

async def get_redis(request: Request):
    # Берем уже созданное соединение из lifespan
    return request.app.state.redis




app=FastAPI(lifespan=lifespan)
add_pagination(app)


@app.post('/users/register',response_model=UserSimpleOut,dependencies=[Depends(RateLimiter(times=5,minutes=60))])
async def register(user:CreateUser,db: AsyncSession = Depends(get_db)):
    auth=AuthService(db)
    new_user=await auth.register_user(username=user.username,password=user.password,email=user.email)
    return new_user
@app.post('/users/login',response_model=TokenResponse,dependencies=[Depends(RateLimiter(times=5,minutes=60))])
async def login(form_data:OAuth2PasswordRequestForm=Depends(),db: AsyncSession = Depends(get_db)):
    auth=AuthService(db)
    new_user=await auth.login_user(username=form_data.username,password=form_data.password)
    new_access=create_access_token(user_id=new_user.id,role=new_user.role)
    new_refresh=create_refresh_token(user_id=new_user.id,role=new_user.role)
    return TokenResponse(access_token=new_access,refresh_token=new_refresh,token_type="Bearer")
@app.post('/users/refresh',response_model=TokenResponse,dependencies=[Depends(RateLimiter(times=5,minutes=60))])
async def refresh(data:RefreshToken,db: AsyncSession = Depends(get_db)):
    try:
        payload=jwt.decode(data.refresh_token,settings.SECRET_KEY,algorithms=[settings.ALGORITHM])
        user_id=payload['sub']
        if not user_id:
            raise HTTPException(status_code=401,detail="Invalid credentials")
    except JWTError:
        raise HTTPException(status_code=401,detail="Invalid token")
    result=await db.execute(select(User).where(User.id == user_id))
    user=result.scalars().first()
    if not user:
        raise HTTPException(status_code=401,detail="Invalid token")
    await validate_refresh_token(db,refresh_token=data.refresh_token,user_id=user.id)
    await delete_refresh_token(db, refresh_token=data.refresh_token, user_id=user_id)
    new_access_token=create_access_token(user_id=user.id,role=user.role)
    new_refresh_token=create_refresh_token(user_id=user.id,role=user.role)
    await save_refresh_token(db,refresh_token=new_refresh_token,user_id=user.id)
    await db.commit()
    return TokenResponse(access_token=new_access_token,refresh_token=new_refresh_token,token_type="Bearer")
@app.post('/users/logout',response_model=TokenResponse)
async def logout(data:RefreshToken,db: AsyncSession = Depends(get_db)):
    try:
        payload=jwt.decode(data.refresh_token,settings.SECRET_KEY,algorithms=[settings.ALGORITHM])
        user_id=payload['sub']
        if not user_id:
            raise HTTPException(status_code=401,detail="Invalid credentials")
    except JWTError:
        raise HTTPException(status_code=401,detail="Invalid token")
    await delete_refresh_token(db, refresh_token=data.refresh_token, user_id=user_id)
    await db.commit()
    return {'message': 'Successfully logged out'}
