from fastapi import FastAPI
from routers import chatbot_router
from fastapi.middleware.cors import CORSMiddleware
from database.db import init_db

app = FastAPI(title="Generative AI Chatbot - FastAPI")

# create DB tables
init_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chatbot_router.router)

@app.get("/")
def root():
    return {"message": "Generative AI Chatbot API is running"}
