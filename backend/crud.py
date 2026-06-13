from sqlalchemy.orm import Session

from models import ChatThread, ChatMessage


# -------------------------
# Thread Operations
# -------------------------

def create_thread(db: Session, title: str = "New Chat"):
    thread = ChatThread(title=title)
    db.add(thread)
    db.commit()
    db.refresh(thread)
    return thread


def get_threads(db: Session):
    return db.query(ChatThread).order_by(ChatThread.id.desc()).all()


def get_thread(db: Session, thread_id: int):
    return (
        db.query(ChatThread)
        .filter(ChatThread.id == thread_id)
        .first()
    )


# -------------------------
# Message Operations
# -------------------------

def add_message(
    db: Session,
    thread_id: int,
    role: str,
    content: str
):
    message = ChatMessage(
        thread_id=thread_id,
        role=role,
        content=content
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


def get_messages(
    db: Session,
    thread_id: int
):
    return (
        db.query(ChatMessage)
        .filter(ChatMessage.thread_id == thread_id)
        .order_by(ChatMessage.id.asc())
        .all()
    )


# -------------------------
# Universal Memory
# -------------------------

def build_memory(
    db: Session,
    thread_id: int
):
    """
    Converts previous conversation into the format
    expected by the Groq API.
    """

    history = get_messages(db, thread_id)

    messages = []

    for msg in history:
        messages.append(
            {
                "role": msg.role,
                "content": msg.content
            }
        )

    return messages