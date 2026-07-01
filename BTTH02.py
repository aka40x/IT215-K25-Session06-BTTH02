from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(title="Bài Thực Hành 02")

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


class Student(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)


class StudentUpdate(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)


def get_next_id():
    if not students:
        return 1
    return max(s["id"] for s in students) + 1


def find_student(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return student
    return None


def find_by_code(code: str):
    for student in students:
        if student["code"] == code:
            return student
    return None


@app.post("/students")
def create_student(student: Student):
    if find_by_code(student.code):
        raise HTTPException(status_code=400, detail="Code already exists")

    new_student = {
        "id": get_next_id(),
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }
    students.append(new_student)
    return new_student


@app.get("/students")
def get_students(keyword: Optional[str] = None, min_age: Optional[int] = None, max_age: Optional[int] = None):
    result = students

    if keyword:
        keyword_lower = keyword.lower()
        result = [
            s for s in result
            if keyword_lower in s["name"].lower()
            or keyword_lower in s["code"].lower()
            or keyword_lower in s["email"].lower()
        ]

    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]

    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]

    return result


@app.get("/students/{student_id}")
def get_student(student_id: int):
    student = find_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@app.put("/students/{student_id}")
def update_student(student_id: int, student: StudentUpdate):
    existing = find_student(student_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Student not found")

    code_owner = find_by_code(student.code)
    if code_owner and code_owner["id"] != student_id:
        raise HTTPException(status_code=400, detail="Code already exists")

    existing["code"] = student.code
    existing["name"] = student.name
    existing["email"] = student.email
    existing["age"] = student.age
    return existing


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    student = find_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    students.remove(student)
    return {"message": "Student deleted"}