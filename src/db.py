from sqlalchemy import Column, ForeignKey, Identity, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
import uuid, os
from dotenv import load_dotenv


load_dotenv()

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_async_engine(SQLALCHEMY_DATABASE_URL)
Session = sessionmaker(autocommit=False, autoflush=False, bind=engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

class EnrollmentAssociation(Base):
    __tablename__ = "enrollments"

    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id"), primary_key=True)
    course_id = Column(UUID(as_uuid=True), ForeignKey("courses.id"), primary_key=True)


class Users(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String)
    email = Column(String, unique=True)
    password = Column(String)

class Students(Base):
    __tablename__ = "students"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String)
    roll_number = Column(Integer, Identity(start=1), unique=True, nullable=False)
    courses = relationship("Courses", secondary=EnrollmentAssociation.__table__, back_populates="students")


class Courses(Base):
    __tablename__ = "courses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String)
    code = Column(String, unique=True)
    students = relationship("Students", secondary=EnrollmentAssociation.__table__, back_populates="courses")


async def get_db():
    async with Session() as db:
        try:
            yield db
        except:
            await db.rollback()
            raise
        finally:
            await db.close()