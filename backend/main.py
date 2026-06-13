from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine, get_db
import crud
import schemas
from llm import get_ai_response

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Chat Backend")

# Allow Streamlit frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# Create New Chat Thread
# -----------------------------
@app.post("/threads", response_model=schemas.ThreadResponse)
def create_thread(
    thread: schemas.ThreadCreate,
    db: Session = Depends(get_db)
):
    return crud.create_thread(db, thread.title)


# -----------------------------
# Get All Threads
# -----------------------------
@app.get("/threads", response_model=list[schemas.ThreadResponse])
def get_threads(db: Session = Depends(get_db)):
    return crud.get_threads(db)


# -----------------------------
# Get Messages of One Thread
# -----------------------------
@app.get("/threads/{thread_id}")
def get_thread_messages(
    thread_id: int,
    db: Session = Depends(get_db)
):
    thread = crud.get_thread(db, thread_id)

    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")

    messages = crud.get_messages(db, thread_id)

    return {
        "thread_id": thread.id,
        "title": thread.title,
        "messages": messages
    }


# -----------------------------
# Chat Endpoint
# -----------------------------
@app.post("/chat")
def chat(
    request: schemas.MessageCreate,
    db: Session = Depends(get_db)
):

    thread = crud.get_thread(db, request.thread_id)

    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")

    # Save user message
    crud.add_message(
        db,
        request.thread_id,
        "user",
        request.message
    )

    # Load previous conversation
    memory = crud.build_memory(db, request.thread_id)

    # Ask Groq
    ai_response = get_ai_response(
        memory,
        request.message
    )

    # Save AI response
    crud.add_message(
        db,
        request.thread_id,
        "assistant",
        ai_response
    )

    return {
        "response": ai_response
    }


# -----------------------------
# Root Endpoint
# -----------------------------
@app.get("/")
def home():
    return {
        "message": "AI Chat Backend Running"
    }