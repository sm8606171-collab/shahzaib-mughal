import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, engine
from app.routers import chat, appointments
from app.rag.pipeline import get_pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("main")

settings = get_settings()

app = FastAPI(title="Rashid Dental Clinic AI Assistant API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    # Create appointment tables if they don't exist yet.
    Base.metadata.create_all(bind=engine)
    # Build/load the FAISS index from the markdown knowledge base.
    logger.info("Building/loading RAG index...")
    get_pipeline()
    logger.info("Startup complete.")


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(chat.router)
app.include_router(appointments.router)
