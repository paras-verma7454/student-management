from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt
from jose.exceptions import JWTError
from dotenv import load_dotenv
from passlib.context import CryptContext
from sqlalchemy import select
import os

from src.db import Users, get_db
from src.schema import CreateUser, UserLogin

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET")
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/token")

pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto"
)

router = APIRouter()


async def authenticate_user(email: str, password: str, db):
    result = await db.execute(select(Users).where(Users.email == email.lower()))
    existing_user = result.scalar_one_or_none()

    if not existing_user:
        return None

    if not pwd_context.verify(password, existing_user.password):
        return None

    return existing_user


def create_access_token(user_id: str):
    return jwt.encode({"user_id": user_id}, SECRET_KEY, algorithm=ALGORITHM)


@router.get("")
async def get_users(token=Depends(oauth2_scheme), db=Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    result = await db.execute(select(Users))
    users = result.scalars().all()
    return users


@router.post("/signup")
async def create_user(user: CreateUser, db=Depends(get_db)):
    result = await db.execute(select(Users).where(Users.email == user.email.lower()))
    existing_user = result.scalar_one_or_none()

    if existing_user:
        return {"error": "Email already registered"}

    hashed_password = pwd_context.hash(user.password)

    new_user = Users(
        name=user.name,
        email=user.email.lower(),
        password=hashed_password
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    token = create_access_token(str(new_user.id))

    return {"message": "User created successfully", "user_id": new_user.id, "token": token}


@router.post("/token")
async def login_for_access_token_in_swagger_docs(form_data: OAuth2PasswordRequestForm = Depends(), db=Depends(get_db)):
    existing_user = await authenticate_user(form_data.username, form_data.password, db)

    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(str(existing_user.id))
    return {"access_token": token, "token_type": "bearer"}


@router.post("/login")
async def login(user: UserLogin, db=Depends(get_db)):
    existing_user = await authenticate_user(user.email, user.password, db)

    if not existing_user:
        return {"error": "Invalid email or password"}

    token = create_access_token(str(existing_user.id))

    return {"message": "Login successful", "user_id": existing_user.id, "token": token}
