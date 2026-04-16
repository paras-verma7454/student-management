from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.db import Base, engine
from src.user import router as user_router
from src.students import router as students_router
from src.course import router as course_router
from src.enrollment import router as enrollment_router



@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return {"message": "Hello World"}

app.include_router(user_router, prefix="/users", tags=["users"])
app.include_router(students_router, prefix="/students", tags=["students"])
app.include_router(course_router, prefix="/courses", tags=["courses"])
app.include_router(enrollment_router, prefix="/enrollments", tags=["enrollments"])
