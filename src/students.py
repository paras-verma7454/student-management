from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt
from jose.exceptions import JWTError
from dotenv import load_dotenv
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from uuid import UUID
import os

from src.db import Students, get_db
from src.schema import Student

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET")
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/token")



router = APIRouter()

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return user_id
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

@router.get("")
async def get_all_students(token=Depends(oauth2_scheme), db=Depends(get_db)):
    verify_token(token)

    result = await db.execute(
        select(Students).options(selectinload(Students.courses))
    )
    students = result.scalars().unique().all()
    return students

@router.post("/add")
async def add_student(student: Student, token=Depends(oauth2_scheme), db=Depends(get_db)):

    verify_token(token)

    new_student = Students(name=student.name)
    db.add(new_student)
    await db.commit()
    await db.refresh(new_student)
    return new_student

@router.post("/update/{student_id}")
async def update_student(student_id: UUID, student: Student, token=Depends(oauth2_scheme), db=Depends(get_db)):

    verify_token(token)

    result = await db.execute(select(Students).where(Students.id == student_id))
    existing_student = result.scalar_one_or_none()

    if not existing_student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    existing_student.name = student.name
    await db.commit()
    await db.refresh(existing_student)
    return existing_student

@router.delete("/delete/{student_id}")
async def delete_student(student_id: UUID, token=Depends(oauth2_scheme), db=Depends(get_db)):

    verify_token(token)

    result = await db.execute(select(Students).where(Students.id == student_id))
    existing_student = result.scalar_one_or_none()

    if not existing_student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    await db.delete(existing_student)
    await db.commit()
    return {"message": "Student deleted successfully"}