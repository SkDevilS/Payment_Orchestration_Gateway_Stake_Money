<div align="center">

<img src="https://img.shields.io/badge/Stake__Money-Payment%20Orchestration-6366f1?style=for-the-badge&logoColor=white" />

# 💰 Stake_Money

### Full-Stack Payment Orchestration Platform

> A full-stack payment orchestration platform for managing pay-in & pay-out transactions across multiple gateway integrations. Powered by **React JSX + Vite + Tailwind CSS** on the frontend and a **Python Flask-RESTX REST API** on the backend — with smart routing, real-time admin control, and enterprise-grade security.

<br/>

![Status](https://img.shields.io/badge/Status-Active-22c55e?style=flat-square)
![License](https://img.shields.io/badge/License-Proprietary-ef4444?style=flat-square)
![Backend](https://img.shields.io/badge/Backend-Python%20Flask--RESTX-3b82f6?style=flat-square)
![Frontend](https://img.shields.io/badge/Frontend-React%20JSX%20%7C%20Vite%20%7C%20Tailwind-06b6d4?style=flat-square)
![Database](https://img.shields.io/badge/Database-MySQL%208.0+-f97316?style=flat-square)
![API](https://img.shields.io/badge/API-REST%20%7C%20JSON-8b5cf6?style=flat-square)
![Auth](https://img.shields.io/badge/Auth-JWT%20Bearer-14b8a6?style=flat-square)

</div>

---

## 🌐 What is Stake_Money?

**Stake_Money** is a production-grade, full-stack **payment orchestration platform** built to act as the intelligent middleware between your business, your integration partners, and multiple payment gateways — all under one unified system.

Rather than building separate integrations for every gateway, your partners connect once to the **Stake_Money API**. From there, the orchestration engine takes over — routing every pay-in and payout to the right gateway at the right time, based on live rules, priority weights, success rates, and cost logic.

The platform is built with a **decoupled architecture** — a Python Flask-RESTX REST API powering the backend and a React JSX + Vite + Tailwind CSS admin panel on the frontend — giving you flexibility to scale each layer independently.

> 🏦 Designed for **fintechs, payment aggregators, wallet providers**, and businesses that require centralised control over complex payment flows without being locked into a single gateway.

---

## ✨ Platform Highlights

| Feature | Description |
|---|---|
| 🔀 **Smart Transaction Routing** | Dynamically route pay-ins and payouts to the best available gateway based on business rules, latency, and success rates |
| 🔌 **Unified Partner API** | One versioned REST API for all integration partners — no direct gateway exposure |
| 🔄 **Automatic Failover** | Seamlessly reroute transactions when a gateway is degraded, slow, or down |
| ⚖️ **Load Balancing** | Distribute transaction volume across gateways to prevent overload and optimise cost |
| 💼 **Multi-Partner Management** | Onboard and manage multiple API partners with isolated credentials and scoped access |
| 🏦 **Wallet & Ledger Engine** | Internal per-partner wallet system with full movement history and balance reconciliation |
| 📊 **Real-Time Admin Dashboard** | Live monitoring of transactions, wallets, fund operations, and partner activity |
| 🔐 **Enterprise-Grade Security** | JWT auth, CAPTCHA, bcrypt hashing, account lockout, CORS, and full audit trails |
| 📁 **Immutable Audit Log** | Every action — API and admin — recorded with IP, user agent, timestamp, and outcome |
| ⚙️ **Rule-Based Configuration** | Routing priority, failover thresholds, and gateway weights — all configurable without code changes |
| 📡 **Webhook Support** | Event-driven notifications pushed to partner endpoints on transaction lifecycle updates |
| 🧾 **Settlement & Reconciliation** | Track settlement status and reconcile ledger balances across all gateways |

---

## 🏗️ System Architecture

```
╔═════════════════════════════════════════════════════════╗
║              Integration Partners / Clients              ║
║        (Single API integration via Stake_Money)          ║
╚═══════════════════════════╦═════════════════════════════╝
                            ║
                            ▼
╔═════════════════════════════════════════════════════════╗
║                  API Gateway Layer                       ║
║   Rate Limiting · Auth Middleware · Request Validation   ║
║              Flask-RESTX REST API (Python)               ║
╚═══════════════════════════╦═════════════════════════════╝
                            ║
              ┌─────────────╩─────────────┐
              ▼                           ▼
╔══════════════════════╗     ╔══════════════════════════╗
║   Pay-In Engine      ║     ║    Pay-Out Engine         ║
║  Collection · Verify ║     ║  Disbursement · Confirm   ║
╚══════════╦═══════════╝     ╚════════════╦═════════════╝
           ║                              ║
           └──────────────┬───────────────┘
                          ▼
╔═════════════════════════════════════════════════════════╗
║             Orchestration & Routing Engine               ║
║   Priority Rules · Failover Logic · Load Balancing       ║
║        Success Rate Weighting · Cost Optimisation        ║
╚══════════╦══════════════╦═══════════════╦══════════════╝
           ║              ║               ║
           ▼              ▼               ▼
    ┌────────────┐ ┌────────────┐ ┌────────────┐
    │ Gateway 1  │ │ Gateway 2  │ │ Gateway N  │
    │  Adapter   │ │  Adapter   │ │  Adapter   │
    │ (Normalise)│ │ (Normalise)│ │ (Normalise)│
    └─────┬──────┘ └─────┬──────┘ └─────┬──────┘
          └──────────────┴───────────────┘
                         ║
                         ▼
╔═════════════════════════════════════════════════════════╗
║                  Data & Storage Layer                    ║
║    MySQL 8.0+ · Transactions · Wallets · Audit Logs      ║
║         Partner Data · Gateway Config · Sessions         ║
╚═════════════════════════════════════════════════════════╝
                         ║
                         ▼
╔═════════════════════════════════════════════════════════╗
║              React Admin Control Panel                   ║
║     JSX + Vite + Tailwind CSS · JWT-Protected UI         ║
╚═════════════════════════════════════════════════════════╝
```

---

## 🧩 Core Platform Modules

### 💳 Pay-In Orchestration
Handles all inbound collection flows — accepts pay-in requests from partners, validates payload and partner credentials, selects the optimal gateway based on routing rules, dispatches the request, and normalises the gateway response back to a consistent format for the partner. Supports multiple collection methods depending on gateway capabilities.

### 💸 Pay-Out Orchestration
Manages all disbursement flows — validates payout requests against partner wallet balance, applies routing rules to select the best gateway for disbursement, tracks the payout lifecycle (initiated → processing → settled / failed), and handles retries and failover automatically.

### 🔀 Routing & Orchestration Engine
The brain of the platform. Applies configurable priority rules, success-rate weighting, cost optimisation logic, and load balancing across all registered gateways. When a gateway fails or degrades, failover kicks in automatically — no manual intervention required.

### 🔌 Partner API Layer
A versioned, documented REST API (Flask-RESTX with Swagger UI) that all integration partners consume. Each partner gets isolated API credentials, scoped permissions, and their own rate limits. Partners never have visibility into which gateway processes their transaction.

### 🏦 Wallet & Ledger Engine
An internal double-entry ledger system managing per-partner wallet balances. Every debit, credit, and fee is recorded as an immutable ledger entry. Supports real-time balance queries, settlement tracking, and full reconciliation reporting.

### 📊 Admin Control Panel
A full React JSX dashboard built with Vite and Tailwind CSS. Provides live visibility into transactions, partner wallets, fund operations, gateway health, and system activity. Secured with JWT authentication, session management, and role-based access.

### 📋 Audit & Compliance Engine
Every event — API calls, admin actions, login attempts, transaction state changes — is written to an immutable audit log with full context: IP address, user agent, action, entity affected, and timestamp. Built for compliance and forensic tracing.

### 🔔 Webhook & Notification Engine
Pushes real-time event notifications to registered partner webhook URLs for transaction lifecycle events (initiated, processing, success, failed, refunded). Includes retry logic with exponential backoff on delivery failure.

---

## 🔐 Security Architecture

Stake_Money implements a defence-in-depth security model across every layer:

### 🧱 Authentication & Session Control
- 🔑 **JWT Bearer Token Auth** — Stateless token-based authentication for both API and admin panel
- ⏱️ **Configurable Token Expiry** — Short-lived access tokens with inactivity timeout
- 🔄 **Session Refresh** — One-click token extension without full re-authentication
- ⚠️ **Inactivity Warning** — Countdown warning before session auto-expiry

### 🛡️ Access Control
- 🚫 **Account Lockout Policy** — Auto-lock after repeated failed login attempts
- 🧩 **Scoped Partner Access** — Each API partner operates in an isolated access context
- 🛣️ **Protected Frontend Routes** — All admin routes are guarded by server-side token validation
- 👤 **Admin Role Separation** — Admin actions are isolated from partner API access

### 🔒 Data Security
- 🔒 **Bcrypt Password Hashing** — Salted hashing, plaintext passwords never stored or logged
- 💉 **SQL Injection Prevention** — Parameterised queries enforced throughout the data layer
- 🌐 **CORS Policy Enforcement** — Strict, configurable cross-origin policy per environment
- 🤖 **CAPTCHA on Admin Login** — Visual CAPTCHA prevents automated credential attacks
- 🔏 **Sensitive Data Masking** — PII and financial data masked in logs and API responses

### 📋 Observability & Compliance
- 📁 **Immutable Audit Trail** — IP, user agent, action type, entity, and outcome on every event
- 🔍 **Request/Response Logging** — Structured logs for every inbound API call
- 🚨 **Anomaly Alerting** — Threshold-based alerts for unusual transaction patterns

---

## 🗄️ Database Schema Overview

Stake_Money uses a normalised relational schema in MySQL 8.0+:

| Schema Area | Description |
|---|---|
| 👥 **Partners** | Partner profiles, API credentials, access scopes and permissions |
| 💳 **Transactions** | Full transaction lifecycle with state machine, gateway attempts, and event history |
| 💰 **Wallets & Ledger** | Per-partner double-entry ledger with balance snapshots and movement history |
| 🧾 **Settlements** | Settlement batches, status tracking, and reconciliation records |
| ⚙️ **Gateways** | Gateway registry, routing priority rules, and live health status |
| 📋 **Audit Logs** | Immutable activity trail for all API calls and admin actions |
| 🔐 **Admin Users** | Admin accounts, sessions, lockout state, and activity history |
| 🔔 **Webhooks** | Partner webhook endpoint registrations and delivery attempt records |

---

## 🛠️ Tech Stack

### ⚙️ Backend
| Technology | Purpose |
|---|---|
| Python 3.8+ | Core runtime |
| Flask 3.0 | Web framework |
| Flask-RESTX | REST API framework + auto Swagger UI docs |
| Flask-JWT-Extended | JWT authentication & session management |
| PyMySQL | MySQL database connector |
| bcrypt | Password hashing with salt |
| Pillow | CAPTCHA image generation |
| Flask-CORS | Cross-origin resource sharing policy |
| Marshmallow | Request/response serialisation & validation |

### 🎨 Frontend (Admin Panel)
| Technology | Purpose |
|---|---|
| React 18 | UI framework |
| JSX | Component syntax |
| Vite | Build tooling & fast dev server |
| Tailwind CSS 3.x | Utility-first styling system |
| shadcn/ui | Accessible, composable component library |
| React Router v6 | Client-side routing & protected routes |
| Axios | HTTP client for API calls |
| Sonner | Toast notification system |
| Lucide React | Consistent icon system |
| Recharts | Transaction charts and analytics visualisations |

### 🗃️ Infrastructure
| Component | Technology |
|---|---|
| Database | MySQL 8.0+ |
| API Protocol | REST / JSON |
| API Documentation | Swagger UI (auto-generated via Flask-RESTX) |
| Authentication | JWT Bearer Token |
| Password Security | bcrypt + salt |
| Environment Config | `.env` files per layer |

---

## 📡 API Reference

All endpoints are versioned under `/api/v1/` and fully documented via **Swagger UI** at `/api/docs`.

### 🔓 Health & System
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/health` | Platform health check |
| `GET` | `/api/docs` | Interactive Swagger API documentation |

### 🔒 Partner Authentication
| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/auth/token` | Generate partner access token |
| `POST` | `/api/v1/auth/refresh` | Refresh an existing access token |
| `POST` | `/api/v1/auth/revoke` | Revoke a token |

### 💳 Pay-In
| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/payin/initiate` | Initiate a pay-in transaction |
| `GET` | `/api/v1/payin/{txn_id}` | Get pay-in transaction details |
| `GET` | `/api/v1/payin/{txn_id}/status` | Check live pay-in status |
| `POST` | `/api/v1/payin/{txn_id}/verify` | Manually verify a pay-in |

### 💸 Pay-Out
| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/payout/initiate` | Initiate a payout disbursement |
| `GET` | `/api/v1/payout/{txn_id}` | Get payout transaction details |
| `GET` | `/api/v1/payout/{txn_id}/status` | Check live payout status |
| `POST` | `/api/v1/payout/{txn_id}/cancel` | Cancel a pending payout |

### 🏦 Wallet
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/wallet/balance` | Get current partner wallet balance |
| `GET` | `/api/v1/wallet/ledger` | Get full ledger movement history |
| `GET` | `/api/v1/wallet/settlements` | Get settlement records |

### 📊 Transactions
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/transactions` | List all transactions (filterable) |
| `GET` | `/api/v1/transactions/{txn_id}` | Get single transaction detail |
| `GET` | `/api/v1/transactions/summary` | Aggregated transaction summary stats |

### 🔔 Webhooks
| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/webhooks/register` | Register a partner webhook URL |
| `GET` | `/api/v1/webhooks` | List registered webhook endpoints |
| `DELETE` | `/api/v1/webhooks/{id}` | Remove a webhook endpoint |

### 🛡️ Admin Panel API
| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/admin/login` | Admin authentication |
| `POST` | `/api/admin/logout` | Admin logout |
| `GET` | `/api/admin/verify` | Verify admin JWT token |
| `GET` | `/api/admin/activity-logs` | Full admin audit log |
| `GET` | `/api/admin/dashboard/stats` | Live dashboard statistics |

> 🔒 All partner endpoints require a valid **JWT Bearer token**. Tokens are issued per partner via `/api/v1/auth/token` using API credentials. Admin endpoints use a separate authentication context.

---

## 📂 Project Structure

```
Stake_Money/
│
├── backend/                          # Python Flask-RESTX API
│   ├── app.py                        # Application entry point
│   ├── config.py                     # Environment configuration
│   ├── database.py                   # DB connection & initialisation
│   ├── extensions.py                 # Flask extensions (JWT, CORS, etc.)
│   │
│   ├── api/
│   │   ├── v1/
│   │   │   ├── auth/                 # Partner authentication endpoints
│   │   │   ├── payin/                # Pay-in transaction endpoints
│   │   │   ├── payout/               # Pay-out transaction endpoints
│   │   │   ├── wallet/               # Wallet & ledger endpoints
│   │   │   ├── transactions/         # Transaction history endpoints
│   │   │   └── webhooks/             # Webhook management endpoints
│   │   └── admin/                    # Admin panel API endpoints
│   │
│   ├── core/
│   │   ├── orchestrator.py           # Routing & orchestration engine
│   │   ├── gateway_manager.py        # Gateway adapter registry
│   │   ├── failover.py               # Failover & retry logic
│   │   └── ledger.py                 # Wallet & ledger engine
│   │
│   ├── gateways/                     # Gateway adapter implementations
│   │   ├── base_adapter.py           # Abstract base adapter interface
│   │   ├── gateway_one.py            # Gateway 1 adapter
│   │   └── gateway_n.py              # Gateway N adapter
│   │
│   ├── models/                       # Database models
│   ├── schemas/                      # Marshmallow serialisation schemas
│   ├── middleware/                   # Auth, logging, rate-limit middleware
│   ├── utils/
│   │   ├── captcha_generator.py      # CAPTCHA generation
│   │   ├── security.py               # Hashing & token utilities
│   │   └── audit_logger.py           # Audit trail writer
│   │
│   ├── requirements.txt
│   └── .env
│
├── frontend/                         # React JSX + Vite + Tailwind Admin Panel
│   ├── src/
│   │   ├── api/
│   │   │   └── api_client.js         # Axios API connector
│   │   ├── components/
│   │   │   ├── ui/                   # Reusable UI components
│   │   │   └── ProtectedRoute.jsx    # JWT route guard
│   │   ├── pages/
│   │   │   ├── Login.jsx             # Login with CAPTCHA
│   │   │   ├── Dashboard.jsx         # Live stats dashboard
│   │   │   ├── Transactions/         # Transaction management
│   │   │   ├── PayIn/                # Pay-in monitoring
│   │   │   ├── PayOut/               # Pay-out monitoring
│   │   │   ├── Wallet/               # Wallet & ledger views
│   │   │   ├── Partners/             # Partner management
│   │   │   ├── Gateways/             # Gateway config & health
│   │   │   ├── Security/             # Security settings
│   │   │   └── Settings/             # System settings
│   │   ├── layout/
│   │   │   └── DashboardLayout.jsx   # Main layout shell
│   │   ├── hooks/                    # Custom React hooks
│   │   ├── context/                  # Auth & app context providers
│   │   └── App.jsx
│   │
│   ├── public/
│   ├── index.html
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── package.json
│
└── README.md
```

---

## 🚀 Production Deployment Checklist

### ⚙️ Backend
- [ ] Rotate `JWT_SECRET_KEY` to a cryptographically strong random value
- [ ] Set `FLASK_ENV=production`
- [ ] Deploy behind a production WSGI server (Gunicorn + Nginx recommended)
- [ ] Enable HTTPS / TLS termination at the load balancer or reverse proxy
- [ ] Configure CORS to allow only whitelisted production origins
- [ ] Set up structured log aggregation and error alerting
- [ ] Enable per-partner API request rate limiting

### 🎨 Frontend
- [ ] Run `npm run build` and deploy the `dist/` folder to CDN or static host
- [ ] Set `VITE_API_BASE_URL` to the production backend URL
- [ ] Enforce HTTPS on all frontend routes
- [ ] Enable Content Security Policy (CSP) headers

### 🗄️ Database
- [ ] Rotate all default credentials before first production deployment
- [ ] Enable SSL/TLS for all database connections
- [ ] Configure automated daily backups with offsite storage
- [ ] Restrict database access to backend server IPs only
- [ ] Enable slow query logging and performance monitoring
- [ ] Set up a read replica for reporting and analytics queries

### 🔐 Security
- [ ] Rotate all partner API keys from default values
- [ ] Enable IP allowlisting for admin panel access
- [ ] Configure webhook HMAC signature verification
- [ ] Review all environment variables before go-live

---

## 🗺️ Roadmap

### 🔜 Coming Soon
- [ ] 🔑 Two-factor authentication (2FA) for admin panel
- [ ] 👥 Role-based access control (RBAC) for admin users
- [ ] 📧 Email & SMS transaction status notifications
- [ ] 🔁 Webhook delivery engine with exponential backoff retry
- [ ] ⚡ Real-time transaction feed via WebSocket

### 📅 Planned
- [ ] 📤 Export transactions and reports to CSV and PDF
- [ ] 📊 Advanced routing analytics and gateway performance dashboard
- [ ] 🔢 Per-partner API rate limiting and quota management
- [ ] 🔐 Partner self-service credential and webhook management
- [ ] 🤖 AI-powered fraud signal detection and anomaly alerting
- [ ] 🌍 Multi-currency support with live FX rate integration
- [ ] 📜 Partner-facing self-service transaction portal
- [ ] 🔗 Automated settlement and reconciliation engine
- [ ] 📱 Mobile admin monitoring app (React Native)
- [ ] 🧾 Automated invoice and settlement report generation

---

## 📚 Documentation Index

| Document | Description |
|---|---|
| 🏗️ System Architecture | Full architecture design and data flow diagrams |
| 🔐 Security Overview | Auth model, policies, and threat mitigations |
| 🔌 Partner API Reference | Complete API spec (also at `/api/docs` via Swagger UI) |
| ⚙️ Configuration Guide | Environment variables and gateway setup |
| 🔀 Routing Engine Guide | How routing rules, weights, and failover logic work |
| 📋 Audit Log Reference | Audit event types and log schema |
| 🧾 Reconciliation Guide | Ledger, settlement, and reconciliation process |

> 📬 Contact the platform team for partner onboarding, API credentials, and full integration documentation.

---

## ⚠️ Disclaimer

This is proprietary software. The codebase, API design, routing logic, and architecture are confidential. Do not expose credentials, internal endpoints, gateway configurations, or partner data in public channels, commits, or repositories.

---

## 📄 License

**Proprietary** — Stake_Money Payment Orchestration Platform. All rights reserved.
Unauthorised use, reproduction, redistribution, or reverse engineering is strictly prohibited.

---

<div align="center">

**💰 Stake_Money — One Platform. Every Gateway. Total Control.**

<sub>Built for scale, security, and the complexity of real-world payment infrastructure.</sub>

</div>
