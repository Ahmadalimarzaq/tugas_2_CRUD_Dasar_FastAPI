from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from pydantic import BaseModel
from typing import List

SQLALCHEMY_DATABASE_URL = "sqlite:///./items.db"

# check_same_thread=False dibutuhkan untuk SQLite di FastAPI
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class ItemModel(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, index=True, nullable=True)

Base.metadata.create_all(bind=engine)


class ItemBase(BaseModel):
    name: str
    description: str | None = None

class ItemCreate(ItemBase):
    pass


class ItemResponse(ItemBase):
    id: int

    class Config:
      
        from_attributes = True 


app = FastAPI(title="Tugas CRUD Dasar FastAPI")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@app.post("/items/", response_model=ItemResponse, tags=["Items"])
def create_item(item: ItemCreate, db: Session = Depends(get_db)):
    db_item = ItemModel(name=item.name, description=item.description)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item



@app.get("/items/", response_model=List[ItemResponse], tags=["Items"])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Mengambil semua daftar item."""
    items = db.query(ItemModel).offset(skip).limit(limit).all()
    return items



@app.get("/items/{item_id}", response_model=ItemResponse, tags=["Items"])
def read_item(item_id: int, db: Session = Depends(get_db)):
    """Mengambil satu item berdasarkan ID-nya."""
    item = db.query(ItemModel).filter(ItemModel.id == item_id).first()
    
    
    if item is None:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    
    return item