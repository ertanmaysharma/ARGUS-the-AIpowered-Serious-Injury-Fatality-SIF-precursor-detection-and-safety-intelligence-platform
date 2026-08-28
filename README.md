<div align="center">

# 🔍 ARGUS

### Autonomous AI Investigation Agent

**An enterprise-grade, AI-powered security investigation platform that bridges the gap between incident detection and resolution.**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev)
[![Tailwind](https://img.shields.io/badge/Tailwind-3.x-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)](https://tailwindcss.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)](LICENSE)

</div>

---

## 📋 Overview

ARGUS is a **complete, production-style MVP** of an autonomous AI security investigation agent. It goes beyond simple alert detection to:

- **Collect** evidence from multiple sources (CCTV, logs, databases, live camera)
- **Analyze** video with computer vision (OpenCV + YOLO)
- **Retrieve** historical context via RAG pipeline
- **Correlate** events across time, entities, and sources
- **Reason** over evidence with transparent AI findings
- **Score** risk with explainable factors
- **Report** with structured investigation reports
- **Approve** findings through human-in-the-loop workflow

## 🏗️ Architecture

```
                    ┌─────────────────────────────┐
                    │        Incident              │
                    └─────────────┬───────────────┘
                                  ↓
                    ┌─────────────────────────────┐
                    │        ARGUS INPUTS         │
                    ├─────────────────────────────┤
                    │  CCTV │ Logs │ Documents    │
                    │  Databases │ Live Camera    │
                    └─────────────┬───────────────┘
                                  ↓
                    ┌─────────────────────────────┐
                    │      Evidence Manager       │
                    └─────────────┬───────────────┘
                                  ↓
              ┌───────────────────┼───────────────────┐
              ↓                   ↓                   ↓
      ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
      │   Computer   │  │     RAG      │  │   Log/DB     │
      │    Vision    │  │   Pipeline   │  │   Search     │
      └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
              └─────────────────┼─────────────────┘
                                ↓
                    ┌─────────────────────────────┐
                    │     Correlation Engine      │
                    └─────────────┬───────────────┘
                                  ↓
                    ┌─────────────────────────────┐
                    │     AI Reasoning Engine     │
                    └─────────────┬───────────────┘
                                  ↓
                    ┌─────────────────────────────┐
                    │     Risk Assessment         │
                    └─────────────┬───────────────┘
                                  ↓
                    ┌─────────────────────────────┐
                    │   Investigation Report      │
                    └─────────────┬───────────────┘
                                  ↓
                    ┌─────────────────────────────┐
                    │     Human Approval          │
                    └─────────────────────────────┘
```

## ✨ Features

### Core Investigation Pipeline
- 🔍 **Autonomous Investigation** — AI agent decides which tools to use
- 🎥 **Computer Vision** — OpenCV + YOLO object/person detection
- 📄 **RAG Pipeline** — Historical context retrieval
- 🔗 **Multi-Source Correlation** — Time, entity, location correlation
- 📊 **Risk Scoring** — 0–100 transparent score with explainable factors
- 📝 **Investigation Reports** — Auto-generated structured reports
- ✅ **Human-in-the-Loop** — Approve/reject with full audit trail

### Evidence Management
- 📹 Video (CCTV, uploaded, live camera)
- 🖼️ Images
- 📋 Security logs
- 📄 PDFs, CSVs, JSON
- 🎥 **Live Camera** — Browser webcam capture as evidence source

### Security & Access Control
- 🔐 JWT authentication with refresh tokens
- 👥 Role-based access (Admin, Investigator, Analyst, Viewer)
- 📝 Complete audit logging
- 🔒 Server-side authorization enforcement

### Dashboard & UI
- 📈 Real-time SOC-style dashboard with charts
- 🔔 In-app notification system
- 📱 Responsive design
- 🎯 Premium enterprise UI (Tailwind CSS)

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+**
- **Node.js 18+**
- **npm** or **yarn**

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/argus.git
cd argus
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment configuration
cp ../.env.example .env

# Edit .env and add your secret keys from secret.txt
# Or generate new ones:
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))"
python3 -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_hex(32))"

# Seed database with demo data
python seed.py

# Start backend server
python run.py
```

Backend runs at `http://localhost:5000`

### 3. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend runs at `http://localhost:5173`

### 4. Open the Application

Visit **http://localhost:5173** and log in with demo credentials.

---

## 🔑 Demo Credentials

| Role | Email | Password | Permissions |
|------|-------|----------|-------------|
| **Admin** | `admin@example.com` | `password123` | Full system access, user management, audit logs |
| **Investigator** | `investigator@example.com` | `password123` | Create investigations, upload evidence, approve findings |
| **Analyst** | `analyst@example.com` | `password123` | View incidents, run analysis, review reports |
| **Viewer** | `viewer@example.com` | `password123` | Read-only dashboard and reports |

---

## 🐳 Docker Setup

```bash
cd argus

# Start all services
docker compose up --build

# Access at http://localhost:5173
```

**Services:**
- `backend` — Flask API on port 5000
- `frontend` — React app on port 5173

---

## 📁 Project Structure

```
argus/
├── backend/
│   ├── app/
│   │   ├── __init__.py              # Flask app factory
│   │   ├── config.py                # Configuration (loads .env)
│   │   ├── extensions.py            # Flask extensions
│   │   ├── models/                  # SQLAlchemy models (24 models)
│   │   │   └── __init__.py          # All database models
│   │   ├── routes/                  # API blueprints (9 modules)
│   │   │   ├── auth.py              # Authentication endpoints
│   │   │   ├── incidents.py         # Incident management
│   │   │   ├── investigations.py    # Investigation workflow
│   │   │   ├── evidence.py          # Evidence upload & management
│   │   │   ├── dashboard.py         # Dashboard statistics
│   │   │   ├── audit.py             # Audit log viewer
│   │   │   ├── notifications.py     # Notification system
│   │   │   ├── documents.py         # RAG document management
│   │   │   ├── users.py             # User administration
│   │   │   └── health.py            # Health check endpoint
│   │   ├── agents/
│   │   │   └── investigation_agent.py  # Main investigation pipeline
│   │   ├── ai/
│   │   │   └── llm_service.py       # LLM abstraction (demo mode)
│   │   ├── vision/
│   │   │   └── vision_service.py    # OpenCV + YOLO processing
│   │   ├── rag/
│   │   │   └── rag_service.py       # RAG retrieval pipeline
│   │   ├── correlation/
│   │   │   └── correlation_service.py  # Multi-source correlation
│   │   ├── services/
│   │   │   └── risk_scoring.py      # Risk calculation engine
│   │   ├── auth/
│   │   │   └── decorators.py        # Role-based decorators
│   │   └── utils/
│   │       ├── error_handlers.py    # Global error handling
│   │       └── audit.py             # Audit logging utility
│   ├── seed.py                      # Demo data seeder
│   ├── run.py                       # Application entry point
│   ├── requirements.txt             # Python dependencies
│   └── .env                         # Environment config (git-ignored)
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx                  # Route definitions
│   │   ├── main.jsx                 # React entry point
│   │   ├── index.css                # Tailwind + custom styles
│   │   ├── context/
│   │   │   ├── AuthContext.jsx       # Authentication state
│   │   │   └── NotificationContext.jsx
│   │   ├── services/
│   │   │   └── api.js               # API client
│   │   ├── layouts/
│   │   │   └── Layout.jsx           # Sidebar + top bar
│   │   └── pages/
│   │       ├── Login.jsx            # Authentication page
│   │       ├── Dashboard.jsx        # SOC operations dashboard
│   │       ├── Incidents.jsx        # Incident management
│   │       ├── IncidentDetail.jsx   # Single incident view
│   │       ├── Investigations.jsx   # Investigation list
│   │       ├── InvestigationDetail.jsx  # Investigation workflow
│   │       ├── LiveInvestigation.jsx    # Webcam capture
│   │       ├── EvidencePage.jsx     # Evidence browser
│   │       ├── Reports.jsx          # Investigation reports
│   │       ├── Users.jsx            # User management (admin)
│   │       ├── AuditLogs.jsx        # Audit trail (admin)
│   │       └── Settings.jsx         # System settings
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
│
├── uploads/                         # Evidence file storage
├── reports/                         # Generated reports
├── docker-compose.yml               # Docker orchestration
├── .env.example                     # Environment template
├── .gitignore                       # Git ignore rules
├── secret.txt                       # Secret keys (git-ignored)
└── README.md                        # This file
```

---

## 🔌 API Reference

### Authentication
```
POST   /api/auth/register        Register new user
POST   /api/auth/login           Login (returns JWT)
POST   /api/auth/refresh         Refresh access token
POST   /api/auth/logout          Logout
GET    /api/auth/me              Get current user
```

### Incidents
```
GET    /api/incidents            List incidents (paginated, filterable)
POST   /api/incidents            Create new incident
GET    /api/incidents/:id        Get incident detail
PUT    /api/incidents/:id        Update incident
DELETE /api/incidents/:id        Delete incident (admin)
POST   /api/incidents/:id/investigate   Start investigation
```

### Investigations
```
GET    /api/investigations              List investigations
GET    /api/investigations/:id          Get investigation detail
POST   /api/investigations/:id/stop     Stop investigation
POST   /api/investigations/:id/rerun    Rerun investigation
GET    /api/investigations/:id/timeline Get timeline
GET    /api/investigations/:id/correlations  Get correlations
GET    /api/investigations/:id/findings Get findings
GET    /api/investigations/:id/report   Get report
POST   /api/investigations/:id/approve  Approve findings
POST   /api/investigations/:id/reject   Reject findings
```

### Evidence
```
POST   /api/evidence/upload     Upload evidence (multipart/form-data)
GET    /api/evidence            List evidence (paginated)
GET    /api/evidence/:id        Get evidence detail with detections
```

### Dashboard & Admin
```
GET    /api/dashboard/stats     Dashboard statistics
GET    /api/audit-logs          Audit logs (admin only)
GET    /api/users               List users (admin only)
GET    /api/notifications       User notifications
GET    /api/health              Health check (no auth)
```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the `backend/` directory:

```env
# Flask
FLASK_ENV=development
SECRET_KEY=<your-secret-key>
JWT_SECRET_KEY=<your-jwt-secret>

# Database
DATABASE_URL=sqlite:///argus.db

# AI Provider (demo mode works without API keys)
LLM_PROVIDER=demo
LLM_API_KEY=
LLM_MODEL=gpt-4

# Embeddings
EMBEDDING_PROVIDER=demo
VECTOR_DB_URL=

# File Storage
UPLOAD_FOLDER=./uploads
REPORT_FOLDER=./reports
MAX_UPLOAD_SIZE=104857600

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### Generating New Secret Keys

```bash
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))"
python3 -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_hex(32))"
```

---

## 🧪 How It Works

### Investigation Pipeline

1. **Incident Created** → User creates or uploads incident
2. **ARGUS Investigates** → Agent decides which tools to use
3. **Evidence Collection** → Gathers video, logs, database records
4. **Vision Analysis** → OpenCV + YOLO detects objects/persons
5. **Log Search** → Searches access control and security logs
6. **RAG Retrieval** → Finds relevant historical incidents
7. **Correlation** → Links events across time and sources
8. **Risk Scoring** → Calculates transparent risk score (0–100)
9. **Findings** → Generates explainable AI findings
10. **Report** → Compiles structured investigation report
11. **Human Review** → Investigator approves or rejects findings

### Live Camera Investigation

1. Navigate to **Live Investigation**
2. Click **Enable Camera** → Grant browser permission
3. Click **Start Recording** → Record scene
4. Click **Stop Recording** → Recording saved
5. Select target incident → Click **Upload & Investigate**
6. ARGUS processes recording with computer vision
7. Findings and report generated automatically

---

## 🛡️ Security

- **JWT Authentication** with configurable token expiration
- **Role-Based Access Control** (Admin, Investigator, Analyst, Viewer)
- **Server-side authorization** on all protected endpoints
- **Password hashing** with bcrypt
- **Input validation** on all API inputs
- **SQL injection protection** via SQLAlchemy ORM
- **Secure file uploads** with MIME validation and size limits
- **Audit logging** for all security-sensitive actions
- **No secrets in source code** — all via environment variables
- **CORS configuration** for allowed origins

---

## 🧰 Tech Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | Python 3, Flask, Flask Blueprints |
| **Database** | SQLAlchemy ORM, SQLite (PostgreSQL ready) |
| **Auth** | Flask-JWT-Extended, bcrypt |
| **AI** | LLM abstraction layer, demo mode |
| **Vision** | OpenCV, YOLO (ultralytics) |
| **RAG** | Document chunking, similarity search |
| **Frontend** | React 18, Vite, Tailwind CSS |
| **Charts** | Recharts |
| **Icons** | Lucide React |
| **Infrastructure** | Docker, docker-compose |

---

## 📊 Demo Data

The seed script creates:
- **4 users** with different roles
- **6 incidents** across severity levels
- **2 investigations** (one completed, one running)
- **3 evidence items** (CCTV, access logs, snapshots)
- **5 object detections** (persons, vehicles)
- **3 findings** with confidence scores
- **Risk score** (82/100 CRITICAL)
- **Full investigation report**
- **Audit logs** and **notifications**

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with ❤️ for security operations**

*ARGUS — Because every incident deserves a thorough investigation.*

</div>
