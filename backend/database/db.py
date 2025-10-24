from sqlalchemy import create_engine, Column, Integer, Text, DateTime, func
from sqlalchemy.orm import sessionmaker, declarative_base
import os

DB_URL = "sqlite:///./chatbot.db"  # file created in backend folder

engine = create_engine(DB_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ChatHistory(Base):
    __tablename__ = "chat_history"
    id = Column(Integer, primary_key=True, index=True)
    user_message = Column(Text, nullable=False)
    bot_response = Column(Text, nullable=False)
    timestamp = Column(DateTime, server_default=func.now())

def init_db():
    Base.metadata.create_all(bind=engine)

def save_chat(user_message: str, bot_response: str):
    session = SessionLocal()
    try:
        chat = ChatHistory(user_message=user_message, bot_response=bot_response)
        session.add(chat)
        session.commit()
        session.refresh(chat)
        return chat
    finally:
        session.close()

def get_history(limit: int = 100):
    session = SessionLocal()
    try:
        return session.query(ChatHistory).order_by(ChatHistory.id.desc()).limit(limit).all()
    finally:
        session.close()
