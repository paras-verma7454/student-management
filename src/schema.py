from pydantic import BaseModel, EmailStr, Field
from uuid import UUID


class CreateUser(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=8)

class UserLogin(BaseModel):
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=8)

class Student(BaseModel):
    name: str = Field(..., min_length=1)

class Course(BaseModel):
    name: str = Field(..., min_length=1)
    code: str = Field(..., min_length=1)

class Enrollment(BaseModel):
    student_id: UUID = Field(..., description="ID of the student to enroll")
    course_id: UUID = Field(..., description="ID of the course to enroll in")