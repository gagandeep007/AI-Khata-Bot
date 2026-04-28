# 📓 Bahi-Khata AI — Installation & Setup Guide

> **An intelligent financial ledger assistant for Indian shopkeepers and individuals.**
> Understands Hindi, Punjabi, Hinglish, and English. Powered by Google Gemini AI.

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Prerequisites](#prerequisites)
3. [Quick Start (Docker)](#quick-start-docker)
4. [Environment Variables](#environment-variables)
5. [Service Endpoints](#service-endpoints)
6. [Project Structure](#project-structure)
7. [Supported Transaction Types](#supported-transaction-types)
8. [Example Statements](#example-statements)
9. [Development Setup (without Docker)](#development-setup-without-docker)
10. [Troubleshooting](#troubleshooting)

---

## Architecture Overview

```
┌─────────────────────┐      HTTP      ┌──────────────────────┐
│  Streamlit Frontend │ ─────────────▶ │  NestJS API Backend  │
│  (Python · port 8501)│               │  (Node.js · port 3000)│
└─────────────────────┘               └──────────┬───────────┘
                                                  │ Mongoose ODM
                                       ┌──────────▼───────────┐
                                       │   MongoDB Database    │
                                       │   (port 27017)        │
                                       └──────────────────────┘
```

All three services are orchestrated via **Docker Compose**.  
The Gemini 2.5 Flash model is called from the NestJS service for AI parsing.

---

## Prerequisites

| Tool          | Minimum Version | Install |
|---------------|-----------------|---------|
| Docker        | 24.x            | [docs.docker.com](https://docs.docker.com/get-docker/) |
| Docker Compose | 2.x (plugin)   | Bundled with Docker Desktop |
| Git           | any             | [git-scm.com](https://git-scm.com) |

> **No local Node.js or Python installation required.** Everything runs inside containers.

---

## Quick Start (Docker)

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/financial-parser.git
cd financial-parser
```

### 2. Set your Gemini API key

```bash
cp .env.example .env
# Open .env and paste your key:
#   GEMINI_API_KEY=your_key_here
```

Get a free key at → [aistudio.google.com](https://aistudio.google.com/app/apikey)

### 3. Build and start all services

```bash
docker compose up --build
```

This starts three containers:

| Container  | Description             | URL |
|------------|-------------------------|-----|
| `api`      | NestJS backend          | http://localhost:3000 |
| `mongo`    | MongoDB database        | mongodb://localhost:27017 |
| `frontend` | Streamlit chat UI       | **http://localhost:8501** |

### 4. Open the app

Navigate to **[http://localhost:8501](http://localhost:8501)** in your browser.  
Enter your phone number in the sidebar and start recording transactions.

### 5. Stop the services

```bash
docker compose down
```

To also remove the MongoDB data volume:

```bash
docker compose down -v
```

---

## Environment Variables

Create a `.env` file in the project root (copy from `.env.example`):

| Variable         | Required | Default                                      | Description |
|------------------|----------|----------------------------------------------|-------------|
| `GEMINI_API_KEY` | ✅ Yes   | —                                            | Google Gemini API key |
| `MONGO_URI`      | No       | `mongodb://mongo:27017/financial`            | MongoDB connection string |
| `PORT`           | No       | `3000`                                       | NestJS listen port |
| `BACKEND_URL`    | No       | `http://api:3000/webhook/whatsapp`           | Used inside Streamlit container |
| `TRANSACTIONS_URL` | No     | `http://api:3000/webhook/transactions`       | Used inside Streamlit container |

> `BACKEND_URL` and `TRANSACTIONS_URL` are pre-configured in `docker-compose.yml`  
> to use Docker's internal service discovery. You don't need to set them manually.

---

## Service Endpoints

### NestJS Backend

| Method | Path                              | Description |
|--------|-----------------------------------|-------------|
| `POST` | `/webhook/whatsapp`               | Parse & record a transaction |
| `GET`  | `/webhook/transactions/:phone`    | Fetch history for a phone number |

**POST `/webhook/whatsapp` — Request (multipart/form-data)**

| Field         | Type   | Required | Description |
|---------------|--------|----------|-------------|
| `message`     | string | No       | Text message |
| `phoneNumber` | string | ✅ Yes   | User identifier |
| `file`        | binary | No       | Image (invoice / receipt) |
| `audio`       | binary | No       | Voice recording |

**Response (transaction recorded)**

```json
{
  "type": "record_transaction",
  "data": {
    "phoneNumber": "+919876543210",
    "type": "expense",
    "party": "Landlord",
    "amount": 8000,
    "date": "2026-04-27",
    "notes": "Monthly rent payment",
    "confidence": 0.97
  },
  "tool_call": { "name": "save_transaction", "args": { ... } }
}
```

**Response (query answered)**

```json
{
  "type": "query_answer",
  "message": "You owe Rahul ₹1,500 across 2 transactions.",
  "tool_call": null
}
```

---

## Project Structure

```
financial-parser/
├── docker-compose.yml          # Orchestrates all three services
├── Dockerfile                  # NestJS backend image
├── .env                        # Secrets (gitignored)
├── .env.example                # Template for .env
│
├── src/                        # NestJS backend
│   ├── main.ts
│   ├── app.module.ts
│   └── parser/
│       ├── parser.controller.ts   # HTTP route handlers
│       ├── parser.service.ts      # AI parsing & DB logic
│       ├── parser.module.ts
│       └── schemas/
│           └── financial-message.schema.ts   # Mongoose model
│
└── streamlit_app/              # Python frontend
    ├── Dockerfile.streamlit
    ├── requirements.txt
    ├── app.py                  # Entry point (thin orchestrator)
    ├── config.py               # Constants & environment config
    ├── api_client.py           # All HTTP calls to the backend
    ├── session.py              # Streamlit session-state management
    └── ui_components.py        # Reusable UI rendering functions
```

---

## Supported Transaction Types

| Type       | Hindi / Punjabi Keywords                      | English Keywords |
|------------|-----------------------------------------------|------------------|
| `lent`     | diya, udhaar diya                             | lent, gave loan  |
| `borrowed` | liya, udhaar liya, karza                      | borrowed, took loan |
| `income`   | mila, salary, tankha                          | salary, income, earned |
| `expense`  | kharcha, kiraya, invest kiya                  | expense, rent, paid for, investment |
| `credit`   | becha                                         | sold, credit sale |
| `received` | —                                             | received, got money |
| `debit`    | —                                             | paid, sent money |
| `returned` | wapas kiya, wapas mila                        | returned, refunded |
| `unknown`  | (unclear)                                     | (unclear) |

---

## Example Statements

You can type or speak any of these:

```
Rahul ko 500 diye
I borrowed ₹2000 from Mohan
Got salary of 40,000
Paid 8000 rent to landlord
Lent 1500 to Priya
Ramesh wapas kiya 300
Sold goods worth 3000 to Amit
Invested 10000 in FD
Kitna baaki hai Ramesh ka?
How much did I spend this month?
```

---

## Development Setup (without Docker)

> Only follow this if you need to run services individually for debugging.

### Backend

```bash
# Requires: Node.js 20+, MongoDB running on localhost:27017
npm install
cp .env.example .env   # fill in GEMINI_API_KEY
npm run start:dev
```

### Frontend

```bash
cd streamlit_app
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Point to local backend
export BACKEND_URL=http://localhost:3000/webhook/whatsapp
export TRANSACTIONS_URL=http://localhost:3000/webhook/transactions

streamlit run app.py
```

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| `Cannot reach backend` | NestJS container not ready | Wait 10–15 s after `docker compose up`, or check `docker compose logs api` |
| `GEMINI_API_KEY is not set` | Missing `.env` | Copy `.env.example` → `.env` and add your key |
| Transactions not saving | MongoDB not connected | Check `docker compose logs mongo` |
| Port 8501 already in use | Another process | `lsof -i :8501` then kill the process, or change port in `docker-compose.yml` |
| `audio_recorder` not loading | Browser mic permission | Allow microphone access in browser settings |

---

## License

MIT © Gagandeep Singh
