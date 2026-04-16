from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from uuid import UUID
from src.students import verify_token
from src.db import Courses, get_db
from src.schema import Course
from src.user import oauth2_scheme

router = APIRouter()

@router.get("")
async def get_all_courses(token=Depends(oauth2_scheme), db=Depends(get_db)):
    verify_token(token)

    result = await db.execute(select(Courses))
    courses = result.scalars().all()
    return courses

@router.post("/add")
async def add_course(course: Course, token=Depends(oauth2_scheme), db=Depends(get_db)):

    verify_token(token)

    new_course = Courses(name=course.name, code=course.code)
    db.add(new_course)
    await db.commit()
    await db.refresh(new_course)
    return new_course

@router.post("/update/{course_id}")
async def update_course(course_id: UUID, course: Course, token=Depends(oauth2_scheme), db=Depends(get_db)):

    verify_token(token)

    result = await db.execute(select(Courses).where(Courses.id == course_id))
    existing_course = result.scalar_one_or_none()

    if not existing_course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    existing_course.name = course.name
    existing_course.code = course.code
    db.add(existing_course)
    await db.commit()
    await db.refresh(existing_course)
    return existing_course

@router.delete("/delete/{course_id}")
async def delete_course(course_id: UUID, token=Depends(oauth2_scheme), db=Depends(get_db)):

    verify_token(token)

    result = await db.execute(select(Courses).where(Courses.id == course_id))
    existing_course = result.scalar_one_or_none()

    if not existing_course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    await db.delete(existing_course)
    await db.commit()
    return {"detail": "Course deleted successfully"}