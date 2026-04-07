import os
import logging
from contextlib import asynccontextmanager
from typing import Optional, Dict, Any
from datetime import datetime

from fastapi import FastAPI, HTTPException, status, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

import firebase_admin
from firebase_admin import credentials, auth
from google.cloud import firestore

from google.adk.sessions import InMemorySessionStore
from google.adk.runners import Runner
from orchestrator_agent import root_agent

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Firebase Admin SDK
firebase_cred_path = os.getenv("FIREBASE_SERVICE_ACCOUNT_PATH", "./firebase-service-account.json")
if not os.path.exists(firebase_cred_path):
    logger.warning(f"Firebase service account file not found at {firebase_cred_path}")
    logger.warning("Firebase authentication will not work until you add the service account JSON file")
else:
    cred = credentials.Certificate(firebase_cred_path)
    firebase_admin.initialize_app(cred)
    logger.info("Firebase Admin SDK initialized successfully")

# Initialize ADK session store
session_store = InMemorySessionStore()

# Initialize ADK runner
runner = Runner(agent=root_agent, session_store=session_store)

# Initialize Firestore for user profiles
db = firestore.Client(project=os.getenv("GOOGLE_CLOUD_PROJECT"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for FastAPI app"""
    logger.info("Starting Cleo AI Assistant API")
    yield
    logger.info("Shutting down Cleo AI Assistant API")


# Create FastAPI app
app = FastAPI(
    title="Cleo AI Assistant API",
    description="Personal AI assistant with Firebase authentication",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React default
        "http://localhost:5173",  # Vite default
        "http://localhost:8080",  # Alternative
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request/Response Models ──────────────────────────

class CreateSessionRequest(BaseModel):
    """Request body for creating a new session"""
    firebase_token: str


class CreateSessionResponse(BaseModel):
    """Response for session creation"""
    session_id: str
    user_email: str
    needs_onboarding: bool
    message: str


class OnboardingRequest(BaseModel):
    """Request body for user onboarding"""
    session_id: str
    name: str
    workplace: str
    role: str
    work_hours: str
    expectations: str


class OnboardingResponse(BaseModel):
    """Response for onboarding"""
    success: bool
    message: str


class BriefingRequest(BaseModel):
    """Request body for briefing"""
    session_id: str
    type: str  # "morning" or "evening"


class BriefingResponse(BaseModel):
    """Response for briefing"""
    briefing: str
    session_id: str


class ChatRequest(BaseModel):
    """Request body for chat endpoint"""
    session_id: str
    message: str


class ChatResponse(BaseModel):
    """Response for chat endpoint"""
    response: str
    session_id: str


# ── API Endpoints ────────────────────────────────────

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "Cleo AI Assistant",
        "version": "1.0.0"
    }


@app.post("/api/session/create", response_model=CreateSessionResponse)
async def create_session(request: CreateSessionRequest):
    """
    Create a new ADK session with Firebase authentication.
    
    This endpoint:
    1. Verifies the Firebase ID token
    2. Extracts the user's email from the token
    3. Checks if user needs onboarding
    4. Creates an ADK session with the email in session state
    5. Returns the session_id to the frontend
    """
    try:
        # Verify Firebase ID token
        decoded_token = auth.verify_id_token(request.firebase_token)
        user_email = decoded_token.get("email")
        
        if not user_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email not found in Firebase token"
            )
        
        # Check if user profile exists
        user_doc = db.collection("user_profiles").document(user_email).get()
        needs_onboarding = not user_doc.exists
        
        # Get user context if exists
        user_context = ""
        if user_doc.exists:
            profile = user_doc.to_dict()
            user_context = f"""
User Profile:
- Name: {profile.get('name')}
- Workplace: {profile.get('workplace')}
- Role: {profile.get('role')}
- Work Hours: {profile.get('work_hours')}
- Expectations: {profile.get('expectations')}
"""
        
        # Create ADK session with user email and context in state
        session = await session_store.create_session(
            state={
                "user_email": user_email,
                "user_context": user_context,
                "needs_onboarding": needs_onboarding
            }
        )
        
        logger.info(f"Created session {session.id} for user {user_email}")
        
        return CreateSessionResponse(
            session_id=session.id,
            user_email=user_email,
            needs_onboarding=needs_onboarding,
            message=f"Session created successfully for {user_email}"
        )
        
    except auth.InvalidIdTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Firebase token"
        )
    except auth.ExpiredIdTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Firebase token has expired"
        )
    except Exception as e:
        logger.error(f"Error creating session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create session: {str(e)}"
        )


@app.post("/api/onboarding", response_model=OnboardingResponse)
async def complete_onboarding(request: OnboardingRequest):
    """
    Save user onboarding information.
    """
    try:
        # Retrieve session
        session = await session_store.get_session(request.session_id)
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        user_email = session.state.get("user_email")
        if not user_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Session does not contain user email"
            )
        
        # Save user profile to Firestore
        user_profile = {
            "name": request.name,
            "workplace": request.workplace,
            "role": request.role,
            "work_hours": request.work_hours,
            "expectations": request.expectations,
            "created_at": firestore.SERVER_TIMESTAMP,
        }
        
        db.collection("user_profiles").document(user_email).set(user_profile)
        
        # Update session state with user context
        user_context = f"""
User Profile:
- Name: {request.name}
- Workplace: {request.workplace}
- Role: {request.role}
- Work Hours: {request.work_hours}
- Expectations: {request.expectations}
"""
        
        session.state["user_context"] = user_context
        session.state["needs_onboarding"] = False
        await session_store.update_session(session)
        
        logger.info(f"Completed onboarding for user {user_email}")
        
        return OnboardingResponse(
            success=True,
            message="Onboarding completed successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error completing onboarding: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete onboarding: {str(e)}"
        )


@app.post("/api/briefing", response_model=BriefingResponse)
async def get_briefing(request: BriefingRequest):
    """
    Get morning or evening briefing.
    """
    try:
        # Retrieve session
        session = await session_store.get_session(request.session_id)
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        user_email = session.state.get("user_email")
        if not user_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Session does not contain user email"
            )
        
        # Create briefing message based on type
        if request.type == "morning":
            message = "Start my day - give me my morning briefing"
        elif request.type == "evening":
            message = "End my day - give me my evening briefing"
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid briefing type. Must be 'morning' or 'evening'"
            )
        
        logger.info(f"Generating {request.type} briefing for user {user_email}")
        
        # Run the agent
        response = await runner.run(
            session_id=request.session_id,
            user_message=message
        )
        
        # Extract the agent's response text
        response_text = response.content if hasattr(response, 'content') else str(response)
        
        return BriefingResponse(
            briefing=response_text,
            session_id=request.session_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating briefing: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate briefing: {str(e)}"
        )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Process a chat message using the ADK agent.
    
    This endpoint:
    1. Retrieves the session (which contains user_email in state)
    2. Runs the root_agent with the user's message
    3. Returns the agent's response
    """
    try:
        # Retrieve session
        session = await session_store.get_session(request.session_id)
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found. Please create a new session."
            )
        
        # Verify session has user_email
        user_email = session.state.get("user_email")
        if not user_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Session does not contain user email"
            )
        
        logger.info(f"Processing message for user {user_email} in session {request.session_id}")
        
        # Run the agent
        response = await runner.run(
            session_id=request.session_id,
            user_message=request.message
        )
        
        # Extract the agent's response text
        response_text = response.content if hasattr(response, 'content') else str(response)
        
        return ChatResponse(
            response=response_text,
            session_id=request.session_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process message: {str(e)}"
        )


@app.get("/api/session/{session_id}")
async def get_session_info(session_id: str):
    """Get information about a session (for debugging)"""
    try:
        session = await session_store.get_session(session_id)
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        return {
            "session_id": session.id,
            "user_email": session.state.get("user_email"),
            "created_at": session.state.get("created_at"),
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve session: {str(e)}"
        )


# ── Run Server ───────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", "8001"))
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )
