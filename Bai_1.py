from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class CourseSchema(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)
    fee: float = Field(..., ge=0)

@app.get("/courses")
def get_courses(
    keyword: Optional[str] = Query(None, description="Tìm theo tên hoặc mã khóa học"),
    min_fee: Optional[float] = Query(None, description="Học phí tối thiểu"),
    max_fee: Optional[float] = Query(None, description="Học phí tối đa")
):
    results = courses

    if keyword:
        k = keyword.lower()
        results = [c for c in results if k in c["name"].lower() or k in c["code"].lower()]

    if min_fee is not None:
        results = [c for c in results if c["fee"] >= min_fee]

    if max_fee is not None:
        results = [c for c in results if c["fee"] <= max_fee]

    return results

@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(course_in: CourseSchema):
    if any(c["code"] == course_in.code for c in courses):
        raise HTTPException(status_code=400, detail="Course code already exists")
    
    new_id = max([c["id"] for c in courses], default=0) + 1
    new_course = {"id": new_id, **course_in.dict()}
    courses.append(new_course)
    return new_course

@app.get("/courses/{course_id}")
def get_course_detail(course_id: int):
    course = next((c for c in courses if c["id"] == course_id), None)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

@app.put("/courses/{course_id}")
def update_course(course_id: int, course_in: CourseSchema):
    course = next((c for c in courses if c["id"] == course_id), None)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    if any(c["code"] == course_in.code and c["id"] != course_id for c in courses):
        raise HTTPException(status_code=400, detail="Course code already exists")

    course.update(course_in.dict())
    return course

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    global courses
    course = next((c for c in courses if c["id"] == course_id), None)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    courses = [c for c in courses if c["id"] != course_id]
    return {"message": "Course deleted successfully"}
