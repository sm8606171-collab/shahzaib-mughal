import logging

from fastapi import APIRouter, HTTPException

from app.schemas import ChatRequest, ChatResponse, SourceRef
from app.session import manager as session_manager
from app.safety import guardrails
from app.rag.pipeline import get_pipeline

router = APIRouter(prefix="/chat", tags=["chat"])
logger = logging.getLogger("chatbot")

DEFAULT_SUGGESTIONS = [
    "What services do you offer?",
    "What are your opening hours?",
    "Where is the clinic located?",
    "How do I book an appointment?",
]

RELEVANCE_THRESHOLD = 0.35  # cosine similarity below this => treat as "not found"


@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        session_id = session_manager.get_or_create(req.session_id)
        user_message = req.message

        logger.info("chat message received (session=%s): %s", session_id, guardrails.sanitize_for_logging(user_message))

        # --- Guardrail layer 1: prompt injection -----------------------------------
        if guardrails.is_prompt_injection_attempt(user_message):
            session_manager.append_message(session_id, "user", user_message)
            session_manager.append_message(session_id, "assistant", guardrails.INJECTION_REFUSAL_MESSAGE)
            return ChatResponse(
                session_id=session_id,
                reply=guardrails.INJECTION_REFUSAL_MESSAGE,
                sources=[],
                suggested_questions=DEFAULT_SUGGESTIONS,
                handoff_offered=False,
            )

        # --- Guardrail layer 2: emergency detection ---------------------------------
        if guardrails.is_emergency(user_message):
            session_manager.append_message(session_id, "user", user_message)
            session_manager.append_message(session_id, "assistant", guardrails.EMERGENCY_MESSAGE)
            return ChatResponse(
                session_id=session_id,
                reply=guardrails.EMERGENCY_MESSAGE,
                sources=[SourceRef(file="09_emergency.md", heading="Emergency Escalation")],
                suggested_questions=["What are your opening hours?", "How do I contact the clinic?"],
                is_emergency=True,
                handoff_offered=True,
            )

        # --- Guardrail layer 3: diagnosis / medication requests ---------------------
        if guardrails.is_diagnosis_request(user_message):
            session_manager.append_message(session_id, "user", user_message)
            session_manager.append_message(session_id, "assistant", guardrails.DIAGNOSIS_REFUSAL_MESSAGE)
            return ChatResponse(
                session_id=session_id,
                reply=guardrails.DIAGNOSIS_REFUSAL_MESSAGE,
                sources=[],
                suggested_questions=["I'd like to book a consultation", "What services do you offer?"],
                handoff_offered=True,
            )

        # --- Normal RAG path ---------------------------------------------------------
        pipeline = get_pipeline()
        retrieved = pipeline.retrieve(user_message, top_k=4)
        good_matches = [(c, s) for c, s in retrieved if s >= RELEVANCE_THRESHOLD]

        history = session_manager.get_history(session_id)
        reply_text = pipeline.generate(history, user_message, good_matches)

        if not reply_text:
            reply_text = (
                "I don't have verified information about that yet. Would you like "
                "me to connect you with clinic staff, or help you book an appointment?"
            )

        session_manager.append_message(session_id, "user", user_message)
        session_manager.append_message(session_id, "assistant", reply_text)

        sources = [SourceRef(file=c.file, heading=c.heading) for c, _ in good_matches]
        handoff_offered = len(good_matches) == 0

        return ChatResponse(
            session_id=session_id,
            reply=reply_text,
            sources=sources,
            suggested_questions=DEFAULT_SUGGESTIONS,
            handoff_offered=handoff_offered,
        )

    except Exception as exc:  # noqa: BLE001
        logger.exception("chat endpoint error")
        raise HTTPException(status_code=500, detail="Something went wrong processing your message. Please try again.") from exc
