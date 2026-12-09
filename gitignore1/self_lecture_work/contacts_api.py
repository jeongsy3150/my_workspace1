from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import String, create_engine, select
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from pathlib import Path


DB_PATH = Path(__file__).with_name("contacts.db")
engine = create_engine(
    URL.create("sqlite", database=str(DB_PATH)),
    connect_args={"check_same_thread": False},
)


class Base(DeclarativeBase):
    pass


class Contact(Base):
    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str] = mapped_column(String(30))
    email: Mapped[str] = mapped_column(String(255))


class ContactInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=1, max_length=30)
    email: EmailStr


class ContactOutput(ContactInput):
    id: int

    model_config = ConfigDict(from_attributes=True)


def get_db():
    with Session(engine) as db:
        yield db


DB = Annotated[Session, Depends(get_db)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="연락처 CRUD API", lifespan=lifespan)


@app.post(
    "/contacts",
    response_model=ContactOutput,
    status_code=status.HTTP_201_CREATED,
)
def create_contact(data: ContactInput, db: DB):
    contact = Contact(**data.model_dump())
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


@app.get("/contacts", response_model=list[ContactOutput])
def list_contacts(db: DB):
    return db.scalars(select(Contact).order_by(Contact.id)).all()


@app.get("/contacts/{contact_id}", response_model=ContactOutput)
def get_contact(contact_id: int, db: DB):
    contact = db.get(Contact, contact_id)
    if contact is None:
        raise HTTPException(status_code=404, detail="연락처를 찾을 수 없습니다.")
    return contact


@app.put("/contacts/{contact_id}", response_model=ContactOutput)
def update_contact(contact_id: int, data: ContactInput, db: DB):
    contact = db.get(Contact, contact_id)
    if contact is None:
        raise HTTPException(status_code=404, detail="연락처를 찾을 수 없습니다.")

    for key, value in data.model_dump().items():
        setattr(contact, key, value)

    db.commit()
    db.refresh(contact)
    return contact


@app.delete(
    "/contacts/{contact_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_contact(contact_id: int, db: DB):
    contact = db.get(Contact, contact_id)
    if contact is None:
        raise HTTPException(status_code=404, detail="연락처를 찾을 수 없습니다.")

    db.delete(contact)
    db.commit()


    