<p align="center">
  <img src="https://img.shields.io/badge/AI-Google%20Gemini%202.5%20Flash-blue?style=for-the-badge&logo=google&logoColor=white" alt="Powered by Google Gemini" />
  <img src="https://img.shields.io/badge/Backend-NestJS%2011-red?style=for-the-badge&logo=nestjs&logoColor=white" alt="NestJS Backend" />
  <img src="https://img.shields.io/badge/Frontend-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit Frontend" />
  <img src="https://img.shields.io/badge/Database-MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB" />
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker Ready" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License" />
</p>

<h1 align="center">📒 Bahi-Khata AI — Intelligent Financial Ledger for Indian Businesses</h1>

<p align="center">
  <strong>An AI-powered Bahi-Khata (बही-खाता) that understands Hindi, Punjabi, Hinglish & English voice and text commands. Track income, expenses, loans, and debts — just like talking to your accountant.</strong>
</p>

<p align="center">
  <a href="#-quick-start">Quick Start</a> •
  <a href="#-features">Features</a> •
  <a href="#-architecture">Architecture</a> •
  <a href="#-installation">Installation</a> •
  <a href="#-api-reference">API Reference</a> •
  <a href="#-contributing">Contributing</a>
</p>

---

## 📸 Screenshots

<p align="center">
  <img src="docs/screenshot_login.png" alt="Bahi-Khata AI — Login page with phone number entry" width="49%" />
  &nbsp;
  <img src="docs/screenshot_otp.png" alt="Bahi-Khata AI — TOTP identity verification with QR code" width="49%" />
</p>

<p align="center">
  <em>Left: Phone number login &nbsp;|&nbsp; Right: Secure TOTP / QR code identity verification</em>
</p>

---

## 🌟 What is Bahi-Khata AI?

**Bahi-Khata AI** is an open-source, AI-powered financial ledger (बही-खाता / ਬਹੀ-ਖਾਤਾ) built specifically for **Indian shopkeepers, freelancers, and small business owners**. Instead of complicated spreadsheets, you simply **type or speak** in your natural language — Hindi, Punjabi, Hinglish, or English — and the AI automatically parses and records your transaction.

> 💬 _"Rahul ko 500 rupay diye"_ → Recorded: **Lent ₹500 to Rahul**
> 💬 _"Got salary of 40,000"_ → Recorded: **Income ₹40,000**
> 💬 _"Kitna baaki hai Ramesh ka?"_ → Answered: **Ramesh owes you ₹1,500**

Powered by **Google Gemini 2.5 Flash**, the app extracts transaction details from text messages, scanned receipts (images), and voice recordings.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🗣️ **Multilingual AI Parsing** | Understands Hindi, Punjabi, Hinglish, and English |
| 🎙️ **Voice Input** | Record audio and let AI transcribe and parse it |
| 🖼️ **Receipt / Invoice Scanning** | Upload images — AI reads and records the transaction |
| 💬 **Natural Language Queries** | Ask "how much did I spend?" and get instant answers |
| 📊 **Transaction History** | View, filter, and track all ledger entries |
| 🔐 **Phone-based Auth** | Secure OTP authentication via phone number |
| 🐳 **One-command Docker Setup** | Full stack runs with a single `docker compose up` |
| 🌐 **REST API** | NestJS backend with clean, documented endpoints |

---

## 🏗️ Architecture

```
┌─────────────────────────┐       HTTP        ┌───────────────────────────┐
│   Streamlit Frontend    │ ────────────────▶  │    NestJS API Backend     │
│   Python · port 8501    │                    │    Node.js · port 3000    │
└─────────────────────────┘                    └──────────┬────────────────┘
                                                          │  Mongoose ODM
                                               ┌──────────▼────────────────┐
                                               │      MongoDB Database      │
                                               │      port 27017           │
                                               └───────────────────────────┘
                                                          │
                                               ┌──────────▼────────────────┐
                                               │  Google Gemini 2.5 Flash  │
                                               │  (AI Parsing Engine)      │
                                               └───────────────────────────┘
```

All three services are orchestrated via **Docker Compose**. The AI parsing is handled server-side by the NestJS backend, keeping your Gemini API key secure.

### Tech Stack

| Layer | Technology |
|---|---|
| **AI Engine** | Google Gemini 2.5 Flash (`@google/generative-ai`) |
| **Backend** | NestJS 11 (Node.js + TypeScript) |
| **Frontend** | Streamlit (Python) |
| **Database** | MongoDB + Mongoose ODM |
| **Containerization** | Docker & Docker Compose |
| **Validation** | Zod |
| **Auth** | OTP via `otplib` + `qrcode` |

---

## 🚀 Quick Start

> **Prerequisites:** [Docker Desktop](https://docs.docker.com/get-docker/) (includes Docker Compose) and [Git](https://git-scm.com). No Node.js or Python needed.

### Step 1 — Clone the repository

```bash
git clone https://github.com/<your-username>/financial-parser.git
cd financial-parser
```

### Step 2 — Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and add your **Google Gemini API key** (free at [aistudio.google.com](https://aistudio.google.com/app/apikey)):

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### Step 3 — Start all services

```bash
docker compose up --build
```

> First build takes ~2–3 minutes. Subsequent starts are instant.

### Step 4 — Open the app

Navigate to **[http://localhost:8501](http://localhost:8501)** 🎉

Enter your phone number, verify OTP, and start recording transactions in your language!

### Step 5 — Stop the services

```bash
docker compose down
```

---

## 📋 Installation

### Option A: Docker (Recommended)

See [Quick Start](#-quick-start) above. This is the fastest and most reliable method.

### Option B: Manual / Local Development

> Use this only if you need to debug individual services.

#### Backend (NestJS)

**Requirements:** Node.js 20+, MongoDB running on `localhost:27017`

```bash
# Install dependencies
npm install

# Copy and configure environment
cp .env.example .env
# Edit .env and set GEMINI_API_KEY

# Start in development (hot-reload) mode
npm run start:dev

# Or start in production mode
npm run start:prod
```

The backend will be available at `http://localhost:3000`.

#### Frontend (Streamlit)

**Requirements:** Python 3.10+

```bash
cd streamlit_app

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # macOS / Linux
# .\venv\Scripts\activate         # Windows

# Install Python dependencies
pip install -r requirements.txt

# Point frontend to local backend
export BACKEND_URL=http://localhost:3000/webhook/whatsapp
export TRANSACTIONS_URL=http://localhost:3000/webhook/transactions

# Run the Streamlit app
streamlit run app.py
```

The frontend will be available at `http://localhost:8501`.

---

## ⚙️ Environment Variables

Create a `.env` file in the project root (copy from `.env.example`):

| Variable | Required | Default | Description |
|---|---|---|---|
| `GEMINI_API_KEY` | ✅ **Yes** | — | Your Google Gemini API key |
| `MONGO_URI` | No | `mongodb://mongo:27017/financial` | MongoDB connection string |
| `PORT` | No | `3000` | NestJS listen port |
| `BACKEND_URL` | No | `http://api:3000/webhook/whatsapp` | Streamlit → Backend URL |
| `TRANSACTIONS_URL` | No | `http://api:3000/webhook/transactions` | Streamlit → Transactions URL |

> `BACKEND_URL` and `TRANSACTIONS_URL` are pre-configured in `docker-compose.yml` using Docker's internal networking. No manual setup needed when using Docker.

---

## 🌐 API Reference

### Service Endpoints

| Container | Role | URL |
|---|---|---|
| `api` | NestJS REST backend | http://localhost:3000 |
| `mongo` | MongoDB database | mongodb://localhost:27017 |
| `frontend` | Streamlit chat UI | http://localhost:8501 |

### POST `/webhook/whatsapp` — Parse & Record a Transaction

Send a transaction message (text, image, or audio) to be parsed by Gemini AI and saved to MongoDB.

**Request (multipart/form-data)**

| Field | Type | Required | Description |
|---|---|---|---|
| `phoneNumber` | string | ✅ Yes | User's phone number (acts as identifier) |
| `message` | string | No | Text message in any supported language |
| `file` | binary | No | Image of an invoice or receipt |
| `audio` | binary | No | Voice recording (WAV / MP3 / OGG) |

**Response — Transaction Recorded**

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
  "tool_call": { "name": "save_transaction", "args": { "..." : "..." } }
}
```

**Response — Query Answered**

```json
{
  "type": "query_answer",
  "message": "You owe Rahul ₹1,500 across 2 transactions.",
  "tool_call": null
}
```

### GET `/webhook/transactions/:phone` — Fetch Transaction History

Retrieve all recorded transactions for a given phone number.

```bash
curl http://localhost:3000/webhook/transactions/+919876543210
```

---

## 📁 Project Structure

```
financial-parser/
├── docker-compose.yml              # Orchestrates all three services
├── Dockerfile                      # NestJS backend container image
├── .env.example                    # Environment variable template
├── .env                            # Secrets — never commit this!
│
├── src/                            # NestJS backend (TypeScript)
│   ├── main.ts                     # Application entry point
│   ├── app.module.ts               # Root module
│   ├── auth/                       # OTP authentication module
│   └── parser/
│       ├── parser.controller.ts    # HTTP route handlers
│       ├── parser.service.ts       # AI parsing & DB business logic
│       ├── parser.module.ts        # Parser NestJS module
│       └── schemas/
│           └── financial-message.schema.ts   # Mongoose data model
│
└── streamlit_app/                  # Python chat frontend
    ├── Dockerfile.streamlit        # Frontend container image
    ├── requirements.txt            # Python dependencies
    ├── app.py                      # Entry point — thin orchestrator
    ├── auth_page.py                # OTP login page
    ├── config.py                   # Constants & environment config
    ├── api_client.py               # All HTTP calls to the backend
    ├── cookie_session.py           # Persistent login session management
    ├── session.py                  # Streamlit session-state management
    └── ui_components.py            # Reusable UI rendering functions
```

---

## 💬 Supported Transaction Types

| Type | Hindi / Punjabi Keywords | English Keywords |
|---|---|---|
| `lent` | diya, udhaar diya | lent, gave loan |
| `borrowed` | liya, udhaar liya, karza | borrowed, took loan |
| `income` | mila, salary, tankha | salary, income, earned |
| `expense` | kharcha, kiraya, invest kiya | expense, rent, paid for, investment |
| `credit` | becha | sold, credit sale |
| `received` | — | received, got money |
| `debit` | — | paid, sent money |
| `returned` | wapas kiya, wapas mila | returned, refunded |

---

## 📝 Example Inputs

Try typing or speaking any of these:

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

## 🧪 Running Tests

```bash
# Unit tests
npm run test

# End-to-end tests
npm run test:e2e

# Test coverage report
npm run test:cov
```

---

## 🛠️ Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| `Cannot reach backend` | NestJS container not ready | Wait 10–15 s, or run `docker compose logs api` |
| `GEMINI_API_KEY is not set` | Missing `.env` | Copy `.env.example` → `.env` and add your key |
| Transactions not saving | MongoDB not connected | Check `docker compose logs mongo` |
| Port 8501 already in use | Another process using the port | `lsof -i :8501`, kill the process, or change port in `docker-compose.yml` |
| `audio_recorder` not loading | Browser mic permission denied | Allow microphone access in your browser settings |
| Docker build fails | Outdated Docker version | Update Docker Desktop to v24+ |

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. **Fork** the repository
2. **Create a branch** for your feature: `git checkout -b feature/amazing-feature`
3. **Commit** your changes: `git commit -m 'Add amazing feature'`
4. **Push** to your branch: `git push origin feature/amazing-feature`
5. **Open a Pull Request**

Please make sure your code passes linting:

```bash
npm run lint
npm run format
```

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

MIT © Gagandeep Singh

---

## 🔍 Keywords

<!-- SEO Keywords for GitHub search and Google discoverability -->
`bahi-khata` `financial-ledger` `ai-accounting` `hindi-nlp` `indian-accounting-software` `gemini-ai` `nestjs` `streamlit` `mongodb` `voice-to-transaction` `multilingual-ai` `small-business-finance` `udhaar-app` `khata-book` `expense-tracker-india` `income-expense-tracker` `invoice-parser` `receipt-scanner` `natural-language-finance` `hinglish-nlp` `punjabi-nlp` `open-source-accounting` `docker-compose` `typescript` `python`

---

<p align="center">
  Made with ❤️ for Indian shopkeepers & small businesses
  <br/>
  ⭐ Star this repo if it helped you!
</p>
