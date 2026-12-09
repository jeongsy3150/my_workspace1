from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pathlib import Path

base_dir = Path(__file__).resolve().parent
app = FastAPI()
app.mount('/static', StaticFiles(directory=base_dir / 'static'), name='static')
templates = Jinja2Templates(directory=base_dir / 'templates')

@app.get('/')
def read_root(req:Request) -> HTMLResponse:
    return templates.TemplateResponse(req, 'index.html', 
                                    {'messages':'파이썬 엄청 어렵다',
                                    'name': 'FastAPI는 더 어렵다'})


