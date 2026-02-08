from fastapi import HTTPException,Depends
from jose import jwt, JWTError
from db1.database.databases import AsyncSession,get_db
from db1.model.models import RefreshTokenDB, User
from db1.security.securities import Utils, oauth2_scheme
from config import settings
from sqlalchemy import select
from datetime import datetime,timedelta



def create_access_token(user_id:int,role:str):
    payload={'sub':str(user_id),'role':role,'type':'access','exp':datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)}
    return jwt.encode(payload,settings.SECRET_KEY,algorithm=settings.ALGORITHM)
def create_refresh_token(user_id:int,role:str):
    payload={'sub':str(user_id),'role':role,'type':'refresh','exp':datetime.utcnow()+timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_DAYS)}
    return jwt.encode(payload,settings.SECRET_KEY,algorithm=settings.ALGORITHM)
async def save_refresh_token(db:AsyncSession,refresh_token:str,user_id:int):
    hashed_token=Utils.password_hash(refresh_token)
    new_token=RefreshTokenDB(token=hashed_token,user_id=user_id,expires_at=datetime.utcnow()+timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),created_at=datetime.utcnow())
    db.add(new_token)
    await db.commit()
    await db.refresh(new_token)
    return new_token
async def delete_refresh_token(db:AsyncSession,refresh_token:str,user_id:int):
    result=await db.execute(select(RefreshTokenDB).where(RefreshTokenDB.user_id==user_id))
    delete_token=result.scalars().all()
    if not delete_token or not Utils.password_verify(refresh_token,delete_token.token):
        raise HTTPException(status_code=404,detail="Token not found")
    for delete in delete_token:
        await db.delete(delete)
        await db.commit()
        return delete
    raise HTTPException(status_code=404,detail="refresh token not found")
async def validate_refresh_token(db:AsyncSession,refresh_token:str,user_id:int):
    result=await db.execute(select(RefreshTokenDB).where(RefreshTokenDB.user_id==user_id))
    token=result.scalars().all()
    for all_token in token:
        if Utils.password_verify(refresh_token,all_token.token):
            return all_token
    raise HTTPException(status_code=404,detail="refresh token not found")

def decode_token(token:str):
    try:
        payload=jwt.decode(token,settings.SECRET_KEY,algorithms=settings.ALGORITHM)
        if 'sub' not in payload:
            raise HTTPException(status_code=404,detail="token not found")
        return payload
    except JWTError:
        raise HTTPException(status_code=404,detail="token not found")
async def get_current_user(db:AsyncSession=Depends(get_db),token:str=Depends(oauth2_scheme)):
    try:
        payload=decode_token(token)
        user_id=int(payload['sub'])
        if not user_id:
            raise HTTPException(status_code=404,detail="token not found")
        if 'type' not in payload:
            raise HTTPException(status_code=404,detail="token not found")
        if payload['type'] != 'access':
            raise HTTPException(status_code=404,detail="token not found")
    except JWTError:
        raise HTTPException(status_code=404,detail="token not found")
    result=await db.execute(select(User).where(User.user_id==user_id))
    new_user=result.scalars().first()
    if not new_user:
        raise HTTPException(status_code=404,detail="token not found")
    return new_user
async def require_admin(current_user:User=Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403,detail="Forbidden")
    return current_user

