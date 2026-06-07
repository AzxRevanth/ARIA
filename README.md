# Cleo - Voice-First AI Personal Assistant

## 🎯 Project Overview

Cleo is a voice-first AI personal assistant built with Google's Agent Development Kit (ADK) that integrates with Google Workspace to manage your calendar, tasks, emails, and more. The system features a React-based voice interface with Firebase authentication and a FastAPI backend powered by multi-agent orchestration.

## ✨ Key Features

### Voice-First Interface
- **Hold-to-Talk**: Press and hold button to speak, release to get response
- **Browser Speech API**: Uses Web Speech Recognition and Synthesis
- **Morning Briefing**: "Start Day" button triggers calendar, tasks, email summary
- **Evening Briefing**: "End Day" button provides day summary and tomorrow preview
- **Hidden Chat History**: Secondary interface - voice interaction is primary

### User Management
- **Firebase Authentication**: Secure Google Sign-In
- **One-Time Onboarding**: Collects user profile (name, workplace, role, hours, expectations)
- **Personalized Context**: User preferences stored and injected into agent instructions

### AI Capabilities
- **Multi-Agent Orchestration**: Root agent routes to specialist agents
- **Google Workspace Integration**: Full CRUD on Calendar, Tasks, Gmail, Docs
- **Long-Term Memory**: Firestore-based memory system
- **Meeting Processing**: Extract action items and save to Docs

## 🏗️ Architecture

### System Components

```
Frontend (React + Voice) 
    ↓ HTTP/REST
Backend (FastAPI + ADK)
    ↓
Multi-Agent System (Gemini 2.5 Flash)
    ├── Root Agent (orchestrator)
    ├── Briefing Agent
    │   ├── Calendar Agent
    │   ├── Task Agent
    │   └── Email Agent
    ├── Meeting Agent
    ├── Memory Agent
    └── Notes Agent
    ↓
Google Workspace MCP Server
    ↓
Google Workspace APIs
```

## 📂 Project Structure

```
cleo/
├── backend/my_agent/              # FastAPI + ADK Backend
│   ├── main.py                    # API server
│   ├── orchestrator_agent.py      # Root agent
│   ├── briefing_agent.py          # Aggregates info
│   ├── calendar_agent.py          # Calendar ops
│   ├── tasks_agent.py             # Tasks ops
│   ├── email_agent.py             # Gmail ops
│   ├── meeting_agent.py           # Meeting processing
│   ├── memory_agent.py            # Firestore memory
│   └── notes_agent.py             # Docs ops
│
├── frontend/                      # React + Vite
│   ├── src/components/            # UI components
│   ├── src/services/              # API & Firebase
│   └── src/styles/                # CSS
│
├── google_workspace_mcp/          # MCP Server
│   └── fastmcp_server.py
│
├── start-backend.bat
├── start-mcp.bat
├── start-frontend.bat
└── PROJECT_SUMMARY.md
```

## 🛠️ Technology Stack

**Backend**: Python, FastAPI, Google ADK, Firebase Admin, Firestore, Gemini 2.5 Flash  
**Frontend**: React 18, Vite, Firebase Auth, Web Speech API  
**Infrastructure**: Google Cloud (Vertex AI), Firebase, Google Workspace APIs

## 🚀 Quick Start

### 1. Firebase Setup
- Enable Google Authentication in Firebase Console
- Download service account JSON
- Get web config for frontend

### 2. Start Services
```bash
# Terminal 1
start-mcp.bat

# Terminal 2
start-backend.bat

# Terminal 3
cd frontend && npm run dev
```

### 3. Access App
- Frontend: http://localhost:3000
- Backend: http://localhost:8001
- MCP Server: http://localhost:8000

## 🎮 Usage

1. Sign in with Google
2. Complete onboarding (first time)
3. Click "Start Day" for morning briefing
4. Hold talk button to speak with AI
5. Click "End Day" for evening briefing

### Example Commands
- "What's on my calendar today?"
- "Add a task to buy groceries"
- "Read my latest emails"
- "Create a meeting for tomorrow at 3pm"

## 📡 API Endpoints

- `POST /api/session/create` - Create authenticated session
- `POST /api/onboarding` - Save user profile
- `POST /api/briefing` - Get morning/evening briefing
- `POST /api/chat` - Send message to AI

## 🔒 Security

- Firebase service account (never committed)
- Google OAuth credentials (never committed)
- Environment variables (never committed)
- Session-based authentication
- User-scoped operations

## 🚧 Known Limitations

- Voice uses browser API (not Gemini Live yet)
- Hold-to-talk required (not hands-free)
- In-memory sessions (lost on restart)
- Works best in Chrome/Edge

## 🔮 Future Enhancements

- Gemini Live API integration
- Voice Activity Detection
- Persistent session storage
- Multi-language support
- Mobile app

## 📄 License

MIT License

---

**Built with Google ADK, FastAPI, and React**
