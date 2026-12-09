from fastapi import FastAPI, Query
from typing import Annotated,Literal
from pydantic import BaseModel, Field
from fastapi import HTTPException

app = FastAPI(title="My FastAPI App")

class User(BaseModel):
    name : str
    age : int | None = None
    grade : str = 1

students : list[User] = []

#endpoint - student, method - post routing함수 : create_student
#요청 본문에 학생 정보를 전달하면 students 리스트에 추가하고 추가된 학생 정보를 반환

@app.post("/students")
def create_student(student: User)-> User:
    students.append(student)
    return student

#endpoint - get_students, methold - get get_students -> 목록 전부다
@app.get('/students')
def get_students() -> list[User]:
    return students

#get student by 인덱스 한 개만 경로매개변수
@app.get('/student/{index}')
def get_student(index: int) -> User:

    if not 0< index <len(students):
        raise HTTPException(ststatus_code=400, detail='알맞은 수를 입력하세요')
    return students[index]


import random
import datetime

@app.get('/hello/{name}')
def say_hello(name:str) -> dict:
    dic = {
        'lucky_number' : random.randint(1,100),
        'today': datetime.date.today(),
        'greetings' : random.choice(["안녕하세요", "반갑습니다", "환영합니다", "좋은하루예요"])
    }
    return dic