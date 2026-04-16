from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from uuid import UUID
from src.students import verify_token
from src.db import EnrollmentAssociation, get_db, Courses
from src.schema import Enrollment
from src.user import oauth2_scheme

router = APIRouter()

@router.post("/enroll")
async def enroll_student(enrollment: Enrollment, token=Depends(oauth2_scheme), db=Depends(get_db)):
    verify_token(token)

    result = await db.execute(
        select(EnrollmentAssociation).where(
            (EnrollmentAssociation.student_id == enrollment.student_id) &
            (EnrollmentAssociation.course_id == enrollment.course_id)
        )
    )
    existing_enrollment = result.scalar_one_or_none()

    if existing_enrollment:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Student is already enrolled in this course")

    # Enroll the student in the course
    db.add(
        EnrollmentAssociation(student_id=enrollment.student_id, course_id=enrollment.course_id)
    )
    await db.commit()
    return {"detail": "Student enrolled successfully"}

@router.post("/unenroll")
async def unenroll_student(enrollment: Enrollment, token=Depends(oauth2_scheme), db=Depends(get_db)):
    verify_token(token)

    result = await db.execute(
        select(EnrollmentAssociation).where(
            (EnrollmentAssociation.student_id == enrollment.student_id) &
            (EnrollmentAssociation.course_id == enrollment.course_id)
        )
    )
    existing_enrollment = result.scalar_one_or_none()

    if not existing_enrollment:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Student is not enrolled in this course")

    await db.execute(
        delete(EnrollmentAssociation).where(
            (EnrollmentAssociation.student_id == enrollment.student_id) &
            (EnrollmentAssociation.course_id == enrollment.course_id)
        )
    )
    await db.commit()
    return {"detail": "Student unenrolled successfully"}

@router.get("/courses/{student_id}")
async def get_student_courses(student_id: UUID, token=Depends(oauth2_scheme), db=Depends(get_db)):
    verify_token(token)

    result = await db.execute(
        select(Courses.name).join(EnrollmentAssociation, Courses.id == EnrollmentAssociation.course_id).where(EnrollmentAssociation.student_id == student_id)
    )
    course_names = result.scalars().all()
    return {"course_names": course_names}