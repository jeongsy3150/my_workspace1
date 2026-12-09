from fastapi import FastAPI, Query
from typing import Annotated, Literal
from pydantic import BaseModel, Field

app = FastAPI(title='My FastAPI App')

#정적 라우터 : 주소가 고정된 라우터
#127.0.0.1:8000/
@app.get('/')
def read_root():
    result = {'message':'안녕하세요 FastAPI 첫 예제입니다'}
    return result

@app.get('/about')
def read_about():
    result = {'message':'이 페이지는 FastAPI 예제의 소개 페이지입니다'}
    return result

#동적 라우터 : 주소에 변수가 포함된 라우터
# 경로매개변수 : 주소에 /와 함께 전달되는 변수 -> {변수명}
@app.get('/item/{item_id}')
def read_item(item_id):
    result = {'item_id': item_id}
    return result

# 경로매개변수 : 여러 개
@app.get('/item/{item_id}/user/{user_id}')
def read_item_user(item_id, user_id):
    result = {'item_id': item_id, 'user_id': user_id}
    return result


# 쿼리매개변수 : 주소에 ?와 함께 전달되는 변수
@app.get('/itemdata')
def read_item_data(skip=10, limit=5):
    result = {'skip': skip, 'limit': limit}
    return result

#경로매개변수 + 쿼리매개변수
@app.get('/items/{item_id}/itemdata')
def read_item(item_id, skip=10, limit=5):
    result = {'item_id': item_id, 'skip': skip, 'limit': limit}
    return result

@app.get('/members/me')
def read_member_me():
    result = {'message': '이 페이지는 현재 로그인한 회원의 정보입니다'}
    return result

@app.get('/members/{member_id}')
def read_member(member_id):
    result = {'member_id': member_id}
    return result

#사칙연산 add / sub / mul / div ==> 경로매개변수
from fastapi import HTTPException
@app.get('/div/{a}/{b}')
def div(a, b):
    a = float(a)
    b = float(b)
    if b == 0:
        raise HTTPException(status_code=400, detail='0으로 나눌 수 없습니다')
    
    result = {'result': a / b}
    return result

#사칙연산 --> query 매개변수로 구현
# http://127.0.0.1:8000/calc?op=add&a=5&b=3 


from typing import Annotated, Literal
@app.get("/calc")
def calc(op: Literal["add", "sub", "mul", "div"], a: float, b:float =5) -> dict:
    if op == 'div' and b == 0:
        raise HTTPException(status_code=400, detail='0으로 나눌 수 없습니다')
    ops = {
        "add" : lambda : a + b,
        "sub" : lambda : a - b,
        "mul" : lambda : a * b,
        "div" : lambda : a / b
    }
    func = ops[op]
    result =func()
    return {'op': op, 'a': a, 'b' : b, 'result' : result}

#타입힌트 -> 리스트, 딕셔너리, 파이덴틱
@app.get('/list')
# def get_list(q:Annotated[list[int], Query()]) -> dict:
def get_list(q:Annotated[list[int], 
            Query(
                min_length=1,
                max_length=2,
                description="리스트 형태의 정수 값을 전달하세요(1~2개)"
            )]) -> dict:
    return {'q': q}

@app.post('/dict')
def get_dict(item:dict[str, int]) -> dict:
    return {'item': item}

class Item(BaseModel):
    name : str = Field(..., min_length=1, max_length=10, description='과목명')
    score : int = Field(..., ge=0, le=100, description='점수')

#과목 : 1개
@app.post('/pydantic')
def post_pydantic(item: Item) -> Item:
    return item

#과목이 여러 개
@app.post('/pydantic-list')
def post_pydantic(item: list[Item]) -> list[Item]:
    return item