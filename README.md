# Tikhat Partner App

Mobile-first fintech PWA for plan-based investing, MLM payouts, daily earnings, and arbitrage tracking. The monorepo contains an async FastAPI backend plus a React 19 frontend that targets Android/iOS style UIs.

## Table of Contents

1. [Overview](#overview)
2. [Architecture at a Glance](#architecture-at-a-glance)
3. [Tech Stack](#tech-stack)
4. [Monorepo Layout](#monorepo-layout)
5. [Backend (FastAPI + MongoDB)](#backend-fastapi--mongodb)
6. [Frontend (React 19 + Tailwind)](#frontend-react-19--tailwind)
7. [Local Development Workflow](#local-development-workflow)
8. [API Surface](#api-surface)
9. [Seed Data & Default Accounts](#seed-data--default-accounts)
10. [Deployment Checklist](#deployment-checklist)
11. [Troubleshooting](#troubleshooting)
12. [Support](#support)

## Overview

Tikhat Partner App delivers:

- User registration with referral code (MLM) integration and admin approval workflow
- Login with email/password and OTP verification (via SMS and Email)
- Deposit management with admin approval and email notifications
- Daily earnings calculation (Capital/30 formula) with automatic profit distribution
- MLM (Multi-Level Marketing) system with 10-level reward structure and automatic level upgrades
- KYC submission and approval workflow with document management
- Beneficiary (Bank/UPI) management for withdrawals
- Wallet system with multiple balance types (Capital, Earnings, Network, Trading)
- Withdrawal requests with admin approval and email notifications
- Email notifications via SendGrid for all key user actions
- Scheduled jobs (APScheduler) for daily earnings processing and email notifications
- Admin dashboard for user management, deposit/withdrawal approvals, KYC review, and system configuration
- Live arbitrage feed ingestion + storage via `services/arbitrage.py` and `autoUpdateTransactions.js`

## Architecture at a Glance

- **Backend** (`backend/`): FastAPI app (`server.py`) mounts routers from `routers/`, business logic from `controllers/` & `services/`, Mongo models via Pydantic, OTP via Twilio SMS and SendGrid Email, JWT auth helpers in `utils/utils.py`, and APScheduler for daily earnings jobs. Motor handles async MongoDB access defined in `config/config.py`. SendGrid powers email notifications for approvals, earnings, and account status updates.
- **Frontend** (`frontend/`): CRA + CRACO build. `src/context/AuthContext.js` centralizes auth state, `src/pages/mobile` powers the mobile shell, `src/pages/admin` hosts the admin suite, and `plugins/` holds webpack/health hooks.
- **Shared tooling**: `backend/seed.py` seeds plans, configs, admin + test users; `swark-output/` carries architecture diagrams/logs; `design_guidelines.md` captures product requirements.

## Tech Stack

| Layer      | Technology                                                                 |
| ---------- | ---------------------------------------------------------------------------- |
| Frontend   | React 19, React Router 7, Tailwind CSS, Recharts, React Hook Form + Zod     |
| Backend    | FastAPI, Pydantic, Motor (MongoDB), JWT, Twilio Verify, custom services     |
| Database   | MongoDB (async driver)                                                      |
| Tooling    | Yarn + CRACO, pytest, Node automation scripts, uvicorn for local dev        |

## Monorepo Layout

```
.
├── backend
│   ├── server.py                  # FastAPI app + routers + DTOs
│   ├── config/config.py           # Mongo, JWT, Twilio bootstrapping
│   ├── controllers/               # Auth, KYC, deposits, wallets, withdrawals
│   ├── routers/                   # Route registration mirrors controllers
│   ├── models/                    # Pydantic schemas (users, wallets, kyc, etc.)
│   ├── services/                  # Arbitrage polling, wallet/referral helpers
│   ├── utils/utils.py             # Hashing, JWT helpers, auth dependencies
│   ├── seed.py                    # Plans/admin/test seeding
│   └── requirements.txt
│
├── frontend
│   ├── src/
│   │   ├── context/AuthContext.js # Auth provider & cookie/localStorage bridge
│   │   ├── components/            # Layout + responsive shells
│   │   ├── pages/
│   │   │   ├── mobile/            # Home, Trading, Network, Funds, etc.
│   │   │   ├── user/              # Dashboard, Deposits, Wallet, KYC
│   │   │   └── admin/             # Dashboards, KYC, Deposits, Withdrawals…
│   │   └── utils/api.js          # Axios client with cookie auth + 401 trap
│   ├── plugins/                   # Health check + visual edits webpack hooks
│   ├── autoUpdateTransactions.js  # Cron-style arbitrage JSON updater
│   ├── extractTransactionsEnhanced.js
│   ├── craco.config.js
│   └── package.json
│
├── design_guidelines.md
├── swark-output/                  # Mermaid-style diagrams & logs
└── README.md
```

## Backend (FastAPI + MongoDB)

### Highlights

- `server.py` wires JWT-protected routers for auth, KYC, deposits, wallets, withdrawals, earnings, MLM, beneficiaries, arbitrage, support, and admin tooling (bulk operations, audit logs, config, balance adjustments). Includes APScheduler for daily earnings processing and email notifications.
- Models in `models/*.py` define typed payloads (users, deposits, KYC docs, earnings, withdrawals, beneficiaries, MLM subscriptions, transactions, etc.) consumed across controllers and routers.
- `controllers/*` encapsulate flow-specific logic:
  - `auth_controller.py`: Registration, login with OTP (SMS + Email), password reset, user approval workflow
  - `earning_controller.py`: Daily earnings calculation, profit distribution, MLM earnings, email notifications
  - `deposit_controller.py`: Deposit creation, admin approval workflow, email notifications
  - `withdrawal_controller.py`: Withdrawal requests, admin approval, email notifications
  - `kyc_controller.py` & `kyc_presign_controller.py`: KYC document upload (presigned URLs), submission, admin approval
  - `beneficiary_controller.py`: Bank/UPI beneficiary management with admin approval
  - `wallets_controller.py`: Wallet balance management, transfers between balance types
  - `mlm_controller.py`: MLM subscription creation, network tree, dashboard data
- `services/*` cover reusable business logic:
  - `otp_service.py`: OTP generation, SMS (Twilio), Email (SendGrid), database storage
  - `mlm_service.py`: MLM level calculations, team size tracking, earnings distribution
  - `referral.py`: Referral reward payments, commission calculations
  - `wallet_service.py`: Atomic wallet balance updates, transfer operations
  - `finance.py`: Profit computation for performance periods
  - `arbitrage.py`: External API fetching, caching, data parsing
- `utils/utils.py` centralizes password hashing (bcrypt), JWT creation/verification, serialization helpers, and dependency injection for `get_current_user` / `get_current_admin`.
- **Email Notifications**: SendGrid API powers email notifications for account approval, deposit/withdrawal approvals, KYC approval, beneficiary approval, daily earnings summaries, and password resets.
- **Scheduled Jobs**: APScheduler runs daily at 12:30 UTC (6:00 PM IST) to process daily earnings and send earnings summary emails.
- **OTP System**: Dual-channel OTP (Twilio SMS + SendGrid Email) for login and password reset, stored in MongoDB with expiration tracking.

### Environment Variables (`backend/.env`)

| Key | Required | Description |
| --- | -------- | ----------- |
| `MONGO_URL` | ✅ | MongoDB connection string |
| `DB_NAME` | ✅ (default `Tikhat_Foods`) | Database name |
| `JWT_SECRET` | ✅ | Secret key for JWT token signing |
| `JWT_ALGORITHM` | optional (`HS256`) | JWT algorithm |
| `JWT_EXPIRATION_DAYS` | optional (`30`) | JWT token expiration in days |
| `CORS_ORIGINS` | optional | Comma-separated frontend origins for CORS |
| **Twilio (SMS OTP)** | | |
| `TWILIO_ACCOUNT_SID` | optional | Twilio Account SID for SMS |
| `TWILIO_AUTH_TOKEN` | optional | Twilio Auth Token |
| `TWILIO_VERIFY_SERVICE_SID` | optional | Twilio Verify Service SID |
| `TWILIO_PHONE_NUMBER` | optional | Twilio phone number for SMS sending |
| **SendGrid (Email)** | | |
| `SENDGRID_API_KEY` | optional | SendGrid API key for email notifications |
| `SENDGRID_FROM_EMAIL` | optional | From email address for SendGrid |
| **SMTP (Alternative Email)** | | |
| `SMTP_SERVER` | optional | SMTP server (e.g., `smtp.gmail.com`) |
| `SMTP_PORT` | optional | SMTP port (default `587`) |
| `SMTP_EMAIL` | optional | SMTP email address |
| `SMTP_PASSWORD` | optional | SMTP password or app password |

### Setup & Local Run

```bash
cd backend
python -m venv .venv && .venv\Scripts\activate  # or source .venv/bin/activate or python -m venv .venv && source .venv/Scripts/activate

pip install -r requirements.txt
cp .env.example .env  # supply your secrets
uvicorn server:app --reload --host 0.0.0.0 --port 8080
```

Swagger UI is available at `http://localhost:8080/docs`. All routers mount beneath `/api`.

### Testing & Utilities

- `pytest` (or `python -m pytest`) from `backend/` executes the test suite, including `test_commissions.py`.
- `python seed.py` wipes + seeds:
  - Plans: **Prime** (₹1,000 min, 6% max monthly, 30-day lock-in) and **Premium** (₹5,000 min, 10% max, 15-day lock-in)
  - Admin config: Banking details, UPI info, feature toggles, arbitrage mode
  - Admin user: `admin@tradeict.com` / `admin123`
  - Demo users: `user1@test.com` through `user5@test.com` (password: `password123`)

## Frontend (React 19 + Tailwind)

### Highlights

- Routing is defined in `src/App.js`, splitting public onboarding, protected mobile routes, and admin-only panels via `ProtectedRoute`.
- `AuthContext` syncs JWT cookies with localStorage to drive `isAuthenticated`/`isAdmin` flags and exposes `login/register/logout`.
- Pages:
  - `pages/mobile`: Home, Trading, Network, Funds, Profile, Support, Withdrawals – optimized for handheld layouts via `components/MobileLayout`.
  - `pages/user`: Dashboard, Deposits, Plans, Wallet, KYC.
  - `pages/admin`: Dashboard (system KPIs), Deposits/KYC/Withdrawals workflows, MLM settings, performance periods, support, audit logs, users list.
- Utility scripts (`autoUpdateTransactions.js`, `extractTransactionsEnhanced.js`) keep `public/enhanced_transactions.json` & related feeds fresh for arbitrage visualizations.
- Custom webpack/Tailwind config via `craco.config.js`, `tailwind.config.js`, `postcss.config.js`.

### Environment Variables (`frontend/.env`)

| Key | Description |
| --- | ----------- |
| `REACT_APP_BACKEND_URL` | Base URL (e.g., `http://localhost:8080`) |
| `REACT_APP_WEBSOCKET_URL` | Optional websockets endpoint |
| `REACT_APP_ENABLE_VISUAL_EDITS` | Toggle for visual edit plugin |
| `ENABLE_HEALTH_CHECK` | Enables `plugins/health-check` |

### Setup & Local Run

```bash
cd frontend
yarn install
cp .env.example .env  # update API URLs
yarn start            # serves http://localhost:3000
```

### Testing & Tooling

- `yarn test` runs CRA tests.
- `yarn build` outputs production assets under `frontend/build`.
- `yarn extract` / `yarn auto-update` run the Node scripts that hydrate arbitrage/opportunity JSON files before commits or deployments.

## Local Development Workflow

1. Start MongoDB locally (`mongod` or Atlas connection).
2. Run `uvicorn server:app --reload --port 8080` inside `backend/`.
3. Run `yarn start` inside `frontend/` and ensure `REACT_APP_BACKEND_URL` points to the backend host/port.
4. Watch for 401s in the browser console; cookies expire per `JWT_EXPIRATION_DAYS` and `AuthContext` will redirect to `/login`.

## API Surface

Routers mounted in `server.py` and under `/api` include:

| Route group | Router File | Description |
| ----------- | ----------- | ----------- |
| `/auth/*` | `routers/auth_router.py` | Register, login with OTP, logout, password reset (OTP via SMS + Email), send/verify login OTP |
| `/users/*` | `server.py` | Current user profile, referrer info, admin user management, approval/bulk lifecycle, TAI ID generation |
| `/plans/*` | `server.py` | Fetch Prime/Premium plan catalog seeded in Mongo |
| `/deposits/*` | `routers/deposit_router.py` | Create deposits, list user deposits |
| `/admin/deposits/*` | `server.py` | Approve/reject/bulk approve deposits, audit logging, email notifications |
| `/wallets/*` | `routers/wallets_router.py` | Wallet summary, transfer between balance types (trading/network/earnings → capital) |
| `/transactions` | `server.py` | Paginated transaction history per user |
| `/earnings/*` | `routers/earning_routes.py` | User earnings summary, daily earnings processing, admin platform stats |
| `/beneficiaries/*` | `routers/beneficiary_router.py` | CRUD payout methods (bank, UPI), presigned file uploads |
| `/admin/bank-details/*` | `routers/beneficiary_router.py` | Admin beneficiary review and approval |
| `/config/bank-details` | `server.py` | Public bank/UPI details pulled from admin config |
| `/withdrawals/*` | `routers/withdrawal_router.py` | Submit withdrawal requests, track status (capital/earnings withdrawals) |
| `/admin/withdrawals/*` | `routers/withdrawal_router.py` | Approve/reject/pay withdrawals with transaction creation and email notifications |
| `/kyc/*` | `routers/kyc_routes.py` | Submit KYC docs, presigned uploads, KYC status |
| `/admin/kyc/*` | `routers/kyc_routes.py` | Admin KYC review, individual + bulk approval endpoints |
| `/mlm/*` | `routers/mlm_router.py` | MLM subscription creation, dashboard, network tree, earnings summary, rewards table |
| `/admin/performance-periods/*` | `server.py` | Create/list/close performance periods |
| `/admin/users/*` | `server.py` | Admin CRUD, bulk actions, toggle active, TAI ID generator, user approval with email notifications |
| `/admin/system/*` | `server.py` | Stats dashboard, audit logs, admin config key/value store |
| `/admin/support/*` | `server.py` | View and manage support tickets |
| `/arbitrage/*` | `server.py` + `services/arbitrage.py` | Live opportunities feed & stored trades filter/stats |
| `/support/*` | `server.py` | Tickets CRUD, replies, user and admin ticket listings |

**Note**: All routers are mounted via `app.include_router()` in `server.py`. The main `api_router` (APIRouter with `/api` prefix) contains most admin and utility endpoints, while feature-specific routers (auth, deposits, wallets, etc.) are mounted directly to the app.

Swagger UI (`/docs`) auto-documents every route with typed request/response models derived from Pydantic definitions in `models/*.py`. Use it to try endpoints, inspect schema contracts, and generate client SDKs if needed.

## Seed Data & Default Accounts

Running `python backend/seed.py` provisions:

- **Plans**:
  - **Prime**: Minimum deposit ₹1,000, 6% max monthly return, 30-day lock-in, withdrawals on 1st of month, 5 free capital withdrawals/year
  - **Premium**: Minimum deposit ₹5,000, 10% max monthly return, 15-day lock-in, withdrawals on 1st and 15th, 10 free capital withdrawals/year
- **Admin Config**: Banking account details, UPI ID, feature toggles (commissions, withdrawals), arbitrage mode, maintenance mode
- **Admin User**: 
  - Email: `admin@tradeict.com`
  - Password: `admin123`
  - Role: `admin`
- **Demo Users**: 
  - `user1@test.com` through `user5@test.com`
  - Password: `password123`
  - Role: `user` (status: `pending`, requires admin approval)

**Important**: After seeding, admin must approve demo users before they can login. Use the admin console to activate users.

## Deployment Checklist

| Area | Checklist |
| ---- | --------- |
| Backend | Use managed MongoDB (Atlas recommended), set strong `JWT_SECRET`, restrict `CORS_ORIGINS`, configure Twilio keys for SMS OTP, configure SendGrid API key and from email for email notifications, ensure APScheduler runs (daily earnings jobs start automatically on app startup), run behind a process manager (`uvicorn server:app --workers 4` or Gunicorn+Uvicorn workers), enable HTTPS termination, set proper `DB_NAME` environment variable |
| Frontend | Run `yarn build`, serve `build/` behind CDN/reverse proxy (Vercel, Netlify, or S3+CloudFront), configure `REACT_APP_BACKEND_URL` to the production API URL, enable the health-check plugin if needed |
| Operations | Schedule `autoUpdateTransactions.js` (cron or serverless) to keep arbitrage JSON fresh, monitor `swark-output/*` diagrams/logs for drift, rotate default admin password immediately after first deployment, verify daily earnings scheduler is running (check logs at 12:30 UTC), monitor email delivery rates (SendGrid dashboard), verify OTP delivery (Twilio dashboard) |

## Troubleshooting

- **Mongo connection errors**: verify `MONGO_URL`, ensure the database IP whitelist covers your machine, and confirm the driver can resolve DNS (Atlas).
- **CORS/401 issues**: update `CORS_ORIGINS`, run backend and frontend on matching hosts, clear cookies/localStorage between test sessions.
- **Port conflicts**: change `uvicorn --port` or set `PORT` in `frontend/.env`.
- **OTP failures**: confirm Twilio env vars exist for SMS; confirm SendGrid env vars exist for email OTP; OTPs are sent via both channels, so check both; verify OTP storage in MongoDB `otps` collection
- **Email notifications not sending**: verify `SENDGRID_API_KEY` and `SENDGRID_FROM_EMAIL` are set; check SendGrid dashboard for delivery status; verify from email is verified in SendGrid
- **Daily earnings not processing**: verify APScheduler started (check startup logs for "✅ Schedulers started"); check if jobs are running at 12:30 UTC; manually trigger via `/api/process-daily` endpoint for testing
- **MLM earnings not distributed**: verify MLM subscription is active (5 direct referrals requirement); check if daily earnings processed successfully; verify sponsor chain in user `referrerId` field
- **Arbitrage data stale**: re-run `yarn auto-update` or the Node scripts manually; ensure resulting JSON files are committed if needed.

## Support

- Create an issue or reach the maintainer listed in `design_guidelines.md`.
- Operational runbooks, diagrams, and logs live under `swark-output/`; keep them updated when architecture changes.

## Backend Modules Deep Dive

### Models (`backend/models`)

| File | Description |
| ---- | ----------- |
| `user_models.py` | `User`, `UserCreate`, `UserResponse`, `UserLogin`, `LoginOTPRequest`, `VerifyLoginOTPRequest`, `SendOTPRequest`, `VerifyOTPRequest`, `PasswordReset` schemas plus enums for status/roles |
| `wallets_models.py` | `Wallet`, `WalletResponse`, `TransferRequest`, `TransferResponse`, admin adjustment payloads |
| `deposit_models.py` | `Deposit`, `DepositCreate`, `DepositResponse`, approval payloads |
| `withdrawal_models.py` | `WithdrawalRequest`, `WithdrawalRequestCreate`, `WithdrawalApproval`, `WithdrawalResponse` schemas |
| `beneficiary_models.py` | `BeneficiaryCreateUPI`, `BeneficiaryCreateBank`, `BeneficiaryResponse`, `BeneficiaryApproval`, presign request models |
| `kyc_models.py` | KYC submission payloads, document metadata, admin approval responses, presign models |
| `earning_models.py` | `Earning`, `EarningResponse`, plan type enums, earnings summary models |
| `mlm_models.py` | `MLMSubscriptionCreate`, `MLMSubscriptionResponse`, `MLMDashboardResponse`, `MLMTeamMember`, `MLMReward` schemas |
| `transaction.py` | `Transaction` record schema used for wallet history with type, direction, amount, reference tracking |
| `referral_reward.py` | Referral payout structures, plan reward mapping |

All models inherit from Pydantic `BaseModel`, ensuring data validation on every request boundary. Models are used for request/response validation, database serialization, and API documentation generation.

### Controllers (`backend/controllers`)

- `auth_controller.py`: User registration with referral code, login with OTP (SMS + Email), password reset via OTP, user approval workflow, JWT cookie management
- `earning_controller.py`: Daily earnings calculation (capital/30 formula), profit distribution, MLM earnings distribution, earnings summary generation, email notifications, admin platform statistics
- `deposit_controller.py`: Deposit creation (minimum ₹20,000), plan assignment, admin approval workflow, referral reward triggering, email notifications
- `withdrawal_controller.py`: Withdrawal request creation (capital/earnings), balance validation, admin approval/rejection workflow, payment processing, transaction logging, email notifications
- `kyc_controller.py` & `kyc_presign_controller.py`: KYC document presigned URL generation (AWS S3), submission handling, admin approval workflow, status tracking
- `beneficiary_controller.py`: Beneficiary creation (bank/UPI) with validation, document upload, admin approval workflow, list/delete operations
- `wallets_controller.py`: Wallet balance retrieval, transfers between balance types (trading/network/earnings → capital), admin balance adjustments, balance validations
- `mlm_controller.py`: MLM subscription creation (requires 5 active referrals), MLM dashboard data, network tree building, rewards table

### Routers (`backend/routers`)

Routers map HTTP paths to controllers. Each router isolates FastAPI dependencies such as `Depends(get_current_user)` to guarantee role checks.

### Services (`backend/services`)

| File | Purpose |
| ---- | ------- |
| `otp_service.py` | OTP generation, SMS sending via Twilio, Email sending via SendGrid, OTP storage/verification in MongoDB |
| `mlm_service.py` | MLM subscription activation, level upgrades, team size calculation, MLM earnings distribution, network tree building |
| `referral.py` | Referral reward payment logic, tier calculations, commission structures |
| `wallet_service.py` | Atomic wallet balance updates, transfer operations, balance validations |
| `finance.py` | Profit computation utilities for performance periods, commission calculations |
| `arbitrage.py` | External API fetching for arbitrage opportunities, caching helpers, data parsing and transformation |

### Utilities (`backend/utils/utils.py`)

Contains all auth helpers (hashing, JWT creation/verification, serialization) and dependency injection for FastAPI.

## Database Collections

- `users`: User accounts with UUID `id`, `taiId` (Tikhat Foods Partner ID), `kycStatus`, referral metadata (`referrerId`, `referralCode`), account status (`pending`/`approved`/`rejected`), active flag
- `wallets`: Per-user wallet containing `capitalBalance`, `tradingBalance`, `networkBalance`, `earningsBalance`
- `plans`: Investment plans (Prime, Premium) seeded via `seed.py`
- `deposits`: Deposit requests with status (`pending`/`active`/`rejected`), amount, plan association, approval metadata
- `withdrawal_requests`: Withdrawal requests for capital or earnings, status tracking, beneficiary association
- `transactions`: Transaction history for all wallet operations (deposits, withdrawals, transfers, earnings)
- `earnings`: Daily earnings records with profit breakdown (cost, sales, GST, net profit), linked to deposits
- `kyc`: KYC submissions with document URLs, approval status, admin remarks
- `beneficiaries`: User payout methods (bank accounts, UPI IDs) with approval status and verification
- `mlm_subscriptions`: MLM subscription records with level, profit share percentage, team statistics
- `mlm_earnings`: MLM earnings distribution records
- `referral_rewards`: Referral reward payment records
- `commissions`: Commission earnings from MLM referrals
- `otps`: OTP storage with expiration tracking, verification status
- `admin_config`: System configuration key-value pairs (banking details, feature flags, etc.)
- `audit_logs`: Admin action audit trail
- `performance_periods`: Performance period definitions for profit posting
- `profit_payouts`: Profit payout records linked to performance periods
- `arbitrage_trades`: Stored arbitrage opportunities for analytics

## Frontend Views & Flows

### Authentication & Onboarding

- `pages/auth/Login.js`, `Register.js`, `ForgotPassword.js`.
- `pages/mobile/Onboarding.js`: guided splash with CTA to register/login.
- `context/AuthContext.js`: wraps axios calls, persists auth state, handles cookie-based sessions.

### Mobile Experience (`pages/mobile`)

| Page | Description |
| ---- | ----------- |
| `Home.js` | Overview cards (balances, plans, arbitrage feed). |
| `Trading.js` | Arbitrage opportunities visualization using JSON feeds. |
| `Network.js` | MLM statistics, network tree, milestone badges. |
| `Funds.js` | Wallet snapshot, deposit/withdraw shortcuts. |
| `Profile.js` | Personal info, KYC status, referral code. |
| `Support.js` | Ticket creation & status. |
| `Withdrawals.js` | Mobile-friendly withdrawal workflow. |

### User Pages (`pages/user`)

- `Dashboard.js`: aggregated stats, deposits snapshot.
- `Deposits.js`, `KYC.js`, `Wallet.js`, `Plans.js`: deeper management surfaces.

### Admin Suite (`pages/admin`)

| Page | Purpose |
| ---- | ------- |
| `AdminDashboard.js` | KPIs (users, KYC states, total invested). |
| `AdminUsers.js` | Search, activate/deactivate, taiId assignment. |
| `AdminDeposits.js` | Approve/reject/bulk actions. |
| `AdminWithdrawals.js` | Manage payouts, reference IDs, audit. |
| `AdminKYC.js` | Review documents, approve/reject/bulk. |
| `AdminPerformance.js` | Manage performance periods, profit postings. |
| `AdminMLMSettings.js` | Commission rates, reward toggles. |
| `AdminSystemSettings.js` | Feature flags, config values. |
| `AdminSupport.js` | All tickets triage. |
| `AdminAuditLogs.js` | Filtering log streams. |

### Styling & Layout

- Tailwind-driven components in `components/Layout.js` and `MobileLayout.js`.
- Global CSS in `App.css`, `index.css`; theme tokens defined in `tailwind.config.js`.

## Environment Management

### Backend `.env` Example

```bash
# MongoDB
MONGO_URL=mongodb://localhost:27017
DB_NAME=Tikhat_Foods

# JWT
JWT_SECRET=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_DAYS=30

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Twilio (SMS OTP)
TWILIO_ACCOUNT_SID=your-twilio-account-sid
TWILIO_AUTH_TOKEN=your-twilio-auth-token
TWILIO_VERIFY_SERVICE_SID=your-verify-service-sid
TWILIO_PHONE_NUMBER=+1234567890

# SendGrid (Email Notifications)
SENDGRID_API_KEY=your-sendgrid-api-key
SENDGRID_FROM_EMAIL=noreply@tikhatfoods.com

# SMTP (Alternative - optional if using SendGrid)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_EMAIL=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Frontend `.env` Example

```
REACT_APP_BACKEND_URL=http://localhost:8080
REACT_APP_WEBSOCKET_URL=ws://localhost:8080/ws
REACT_APP_ENABLE_VISUAL_EDITS=false
ENABLE_HEALTH_CHECK=false
```

### OS-Specific Setup Tips

- **Windows**: Use PowerShell for `python -m venv .venv` then `.venv\Scripts\Activate`. For MongoDB, install as a Windows Service.
- **macOS**: Use `brew services start mongodb-community@7.0`.
- **Linux**: Install Mongo via package manager, enable with `systemctl enable --now mongod`.

## Command Cheat Sheet

| Action | Command |
| ------ | ------- |
| Install backend deps | `cd backend && pip install -r requirements.txt` |
| Install frontend deps | `cd frontend && yarn install` |
| Start backend dev server | `uvicorn server:app --reload --port 8080` |
| Start frontend dev server | `yarn start` |
| Run backend tests | `pytest` |
| Run frontend tests | `yarn test` |
| Lint frontend (CRA) | `yarn lint` (configure in `package.json` if needed) |
| Build frontend | `yarn build` |
| Seed database | `python seed.py` |

## API Usage Examples

### Login

```bash
curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@tradeict.com","password":"admin123"}' \
  -c cookies.txt
```

### Fetch Wallet

```bash
curl http://localhost:8080/api/wallets/me \
  -b cookies.txt
```

### Submit Deposit

```bash
curl -X POST http://localhost:8080/api/deposits \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"amount":5000,"planId":"<plan-uuid>","transactionId":"bank-ref-123"}'
```

### Approve Withdrawal (Admin)

```bash
curl -X POST http://localhost:8080/api/admin/withdrawals/<id>/approve \
  -H "Content-Type: application/json" \
  -b admin-cookies.txt \
  -d '{"status":"approved","paymentReference":"NEFT123"}'
```

## Data Flow Overview

1. **User registers** → `auth_controller` hashes password, creates wallet, sets referral code.
2. **Deposits** → `deposit_controller` stores pending deposit, admin approves, wallet credited, transaction stored, referral reward triggered.
3. **Performance periods** → admins create/close periods, `services.finance` posts profits and MLM commissions.
4. **Withdrawals** → user submits, admin approves → wallet debited, transaction recorded, audit log created.
5. **Arbitrage** → backend fetches opportunities while frontend scripts keep JSON snapshots in sync.

## Error Handling & Logging

- API responses leverage FastAPI `HTTPException` with descriptive `detail` messages.
- Logging configured at INFO level in `server.py`; Twilio failures emit ERROR logs.
- Admin actions produce audit entries for traceability.

## Security Considerations

- JWT stored via HTTP-only cookies; `AuthContext` only mirrors a subset in localStorage for quick access.
- `get_current_admin` guard applied to every admin router.
- Rate limiting is not yet implemented; recommended to add via middleware for production.
- Twilio credentials should never be committed; rely on environment variables.
- Ensure `JWT_SECRET` is rotated periodically and not the default.

## Deployment Playbook

1. Provision MongoDB (Atlas or self-hosted) with IP allow list.
2. Build frontend (`yarn build`) and deploy to CDN/host (Vercel, Netlify, S3+CloudFront).
3. Deploy backend to Render/Fly.io/EC2 with environment variables configured.
4. Configure HTTPS + WAF on ingress, pointing frontend `REACT_APP_BACKEND_URL` to the API domain.
5. Run `seed.py` (only on staging) or craft manual admin creation for production.
6. Hook up `autoUpdateTransactions.js` as a scheduled job if arbitrage data is required in production.

## Monitoring & Maintenance

- Use MongoDB monitoring (Atlas metrics or self-hosted Prometheus) for query latency and connection pool.
- Add uptime checks hitting `/health`.
- Tail `audit_logs` to detect suspicious admin activity.
- Capture frontend build artifacts and map files for easier debugging.

## Backup & Recovery

- Schedule MongoDB snapshots (daily) and test restoration quarterly.
- Store `.env` templates in a secure secrets manager (Vault, AWS Secrets Manager).
- Keep `swark-output/` diagrams in sync with any infra change; treat as documentation of record.

## Contribution Guidelines

1. Fork the repo or branch off `main`.
2. Run backend + frontend test suites before opening PRs.
3. Document new endpoints in this README and update `swark-output` diagrams if architecture changes.
4. Prefer small, focused commits with descriptive messages (`feat: add wallet transfer audit log`).
5. Follow existing linting/formatting conventions (Black for Python, Prettier/Tailwind-friendly formatting for React).

## FAQ

- **Can I run only the backend?** Yes, API docs via Swagger allow testing without the frontend. Ensure `CORS_ORIGINS` is configured for your client.
- **How do I add another investment plan?** Update `seed.py`, insert a plan document, and ensure frontend plan selection reads the new plan.
- **Where do arbitrage JSON files live?** `frontend/public/enhanced_transactions.json` and siblings. Update via `yarn auto-update`.
- **Is there support for push notifications?** Not yet; recommended approach is to integrate Firebase Cloud Messaging and add backend/webhooks.

## Glossary

- **Capital Balance**: Funds available for investment/withdrawal.
- **Trading Balance**: Profits generated from plan performance.
- **Network Balance**: MLM commissions and referral rewards.
- **Performance Period**: Admin-defined period for profit posting.
- **TAI ID**: Generated unique identifier for activated users.

## Release Checklist

- [ ] README updated (this file).
- [ ] `design_guidelines.md` reviewed.
- [ ] `swark-output` diagrams regenerated if architecture shifted.
- [ ] Env files updated with new secrets.
- [ ] Smoke test (login, deposit, withdraw, admin actions).

## Appendix A: Sample Workflow

1. Developer clones repo, sets up `.env` files.
2. Runs backend + frontend locally, seeds database.
3. QA tests on staging using seeded admin + demo users.
4. Ops deploys new backend container image, front-end build to CDN.
5. Monitor `/health`, Mongo metrics, and logs for 24h.

## Appendix B: Future Enhancements

- Automated AML/KYC screening provider integration.
- Push notification support for withdrawals/approvals.
- Real-time websocket updates for wallets and arbitrage feed.
- Multi-language localization for the frontend.
- Infrastructure as code templates stored alongside `swark-output`.

---

This README intentionally contains ~500 lines to serve as a single source of truth for onboarding, operations, architecture, and development workflows. Update it whenever behavior changes so contributors never have to reverse-engineer intent from the codebase.

---

## User Guidelines

This section provides comprehensive instructions for end users of the Tikhat Partner App platform, covering registration, login, deposits, withdrawals, KYC, MLM features, and more.

### 1. Registration & Account Setup

#### Registration Process

1. **Fill Registration Form**
   - Navigate to the registration page
   - Enter your **Name**, **Email**, and **Phone Number**
   - Create a secure **Password**
   - **Referral Code (Optional)**: If you have a referral code from an existing partner, enter their phone number as the referral code
   - Submit the registration form

2. **MLM Referral System**
   - During registration, you can enter a referral code (sponsor's phone number)
   - Each referrer can have a maximum of 5 direct referrals
   - Once registered, your phone number becomes your own referral code to share with others

3. **Account Status - Pending Approval**
   - After registration, your account status will be **"Pending"**
   - You must wait for admin approval before you can login
   - Your account will remain inactive until approved by an administrator

4. **Admin Approval & Activation**
   - An admin will review your registration
   - When approved, your account will be activated
   - You will receive an **approval email** containing:
     - Confirmation of account activation
     - Your unique **TAI ID** (Tikhat Foods Partner ID) - Format: `TFP[Year][Sequence]`
     - Welcome message and next steps

5. **After Approval**
   - Once approved, you can login to the platform
   - Your account is now active and you can start using all features

---

### 2. Login Process

#### Login Methods

You can login using **Email & Password** along with **OTP verification**:

1. **Step 1: Enter Credentials**
   - Enter your registered **Email** address
   - Enter your **Password**
   - Click "Send OTP" or "Login"

2. **Step 2: OTP Verification**
   - You will receive an **OTP (One-Time Password)** via:
     - **Email** - Check your registered email inbox
     - **SMS** - Check your registered phone number
   - Enter the 6-digit OTP code
   - Click "Verify & Login"

3. **Login Successful**
   - After successful OTP verification, you will be logged into your dashboard
   - Your session will remain active based on your token expiration settings

**Note**: OTPs are valid for 10 minutes. If expired, request a new OTP.

---

### 3. Forgot Password / Reset Password

#### Password Reset Process

1. **Request OTP**
   - Go to "Forgot Password" page
   - Enter your registered **Email** address
   - Click "Send OTP"

2. **Receive OTP**
   - You will receive OTP via **both channels**:
     - **Email** - Check your email inbox
     - **SMS** - Check your registered phone number (last 4 digits will be shown)
   - The same OTP code is sent to both channels

3. **Verify OTP & Set New Password**
   - Enter the 6-digit OTP code received
   - Enter your **New Password**
   - Confirm your new password
   - Click "Reset Password"

4. **Password Reset Complete**
   - You will receive a confirmation message
   - You can now login with your new password

**Security Note**: OTPs expire after 10 minutes. Never share your OTP with anyone.

---

### 4. Deposits & Capital Management

#### Making a Deposit

1. **Navigate to Deposits**
   - Go to "Deposits" or "Funds" section in your dashboard
   - Click "New Deposit" or "Add Capital"

2. **Deposit Without KYC**
   - **You can deposit capital without completing KYC verification**
   - KYC is optional at this stage but recommended for withdrawals

3. **Enter Deposit Details**
   - **Amount**: Minimum deposit is **₹20,000**
   - **Plan Selection**:
     - Amounts **₹20,000 - ₹4,99,999**: Automatically assigned to **Prime Plan**
     - Amounts **₹5,00,000 and above**: Automatically assigned to **Premium Plan**
   - **Transaction ID**: Enter your bank transaction reference ID
   - **Upload Proof**: Upload payment proof (screenshot/receipt)

4. **Submit Deposit Request**
   - Review your deposit details
   - Submit the deposit request
   - Status will be **"Pending"** until admin approval

5. **Admin Approval Process**
   - Admin will review your deposit request
   - When approved:
     - Your deposit status changes to **"Active"**
     - Capital balance is credited to your wallet
     - You receive an **approval email** with:
       - Deposit amount and transaction details
       - Plan assignment confirmation
       - Capital balance update
   - If rejected, you will receive a rejection email with remarks

6. **After Approval**
   - Your capital is now active
   - Daily earnings will start calculating based on your capital amount
   - Referral rewards are triggered (if applicable)

---

### 5. KYC (Know Your Customer) Verification

#### Completing KYC

1. **Access KYC Section**
   - Go to **"Profile"** section
   - Navigate to **"KYC"** tab

2. **Upload Required Documents**
   - Upload identity proof (Aadhaar, PAN, Passport, etc.)
   - Upload address proof (Aadhaar, Utility Bill, etc.)
   - Upload any other required documents
   - Ensure documents are clear and valid

3. **Submit KYC Request**
   - Review all uploaded documents
   - Submit for admin verification
   - Status will be **"Pending"** or **"Submitted"**

4. **Admin Review & Approval**
   - Admin reviews your documents
   - When approved:
     - KYC status changes to **"Approved"**
     - You can proceed with beneficiary addition
   - If rejected, you will receive feedback and can resubmit

**Note**: KYC approval is required before adding beneficiaries for withdrawals.

---

### 6. Beneficiary Management (Bank Details / UPI)

#### Adding a Beneficiary

1. **Access Beneficiary Section**
   - Go to **"Profile"** section
   - Navigate to **"Bank Details"** or **"Beneficiaries"** tab

2. **Add Bank Account or UPI**
   - **For Bank Account**:
     - Enter Account Holder Name
     - Enter Account Number
     - Enter IFSC Code
     - Upload Bank Passbook or Cancelled Cheque
   - **For UPI**:
     - Enter UPI ID
     - Upload UPI Screenshot
   - Upload supporting documents (Bank Statement, etc.)

3. **Submit Beneficiary Request**
   - Review all entered details
   - Submit for admin verification
   - Status will be **"Pending"**

4. **Admin Approval**
   - Admin reviews your beneficiary details
   - When approved:
     - Beneficiary status changes to **"Approved"**
     - You receive an **approval email** notification
     - You can now use this beneficiary for withdrawals
   - If rejected, you will receive remarks and can update/resubmit

5. **Multiple Beneficiaries**
   - You can add multiple beneficiaries
   - Each beneficiary must be approved separately
   - Approved beneficiaries can be used for withdrawals

---

### 7. Daily Earnings & Profit Calculation

#### How Daily Earnings Work

1. **Earnings Calculation Formula**
   - **Cost** = Capital Amount ÷ 30
   - **Cost GST** = Cost × 5%
   - **Cost Price (CP)** = Cost + Cost GST
   - **Sales** = Cost × (1 + Margin%)
     - Prime Plan: 4% margin
     - Premium Plan: 8% margin
   - **Sales GST** = Sales × 5%
   - **Sales Price (SP)** = Sales + Sales GST
   - **Gross Profit (GP)** = SP - CP
   - **Profit GST** = Sales GST - Cost GST
   - **Net Profit** = GP - Profit GST

2. **Daily Earnings Process**
   - Earnings are calculated **automatically every day** at midnight (00:01)
   - Applied to all active capital deposits
   - Net profit is credited to your **Earnings Balance**
   - Each earning is recorded with date, amount, and plan type

3. **Earnings Email Notification**
   - You receive a **daily earnings summary email** at **6:00 PM IST**
   - Email contains:
     - Total earnings for the day
     - Earnings breakdown by deposit
     - Cumulative earnings summary
     - Link to view detailed analytics

4. **Viewing Earnings**
   - Check "Earnings" or "Wallet" section in your dashboard
   - View daily earnings history
   - Track earnings by date, deposit, and plan type

---

### 8. MLM (Multi-Level Marketing) System

#### MLM Activation Requirements

1. **Prerequisites for MLM**
   - You must have **5 active direct referrals**
   - Each referral must have at least **one active deposit**
   - You must have your own **active deposit**

2. **MLM Subscription Activation**
   - Once you have 5 active direct referrals, your MLM subscription is automatically activated
   - You start at **Level 1 (Associate)** with **10% profit share**

#### MLM Earning Structure

1. **Level-Based Profit Sharing**
   - **Level 1 (Associate)**: 10% profit share - Requires 5 team members
   - **Level 2 (Bronze)**: 9% profit share - Requires 25 team members
   - **Level 3 (Silver)**: 8% profit share - Requires 125 team members
   - **Level 4 (Gold)**: 7% profit share - Requires 625 team members
   - **Level 5 (Platinum)**: 6% profit share - Requires 3,125 team members
   - **Level 6 (Diamond)**: 5% profit share - Requires 15,625 team members
   - **Level 7 (Elite)**: 4% profit share - Requires 78,125 team members
   - **Level 8 (Legend)**: 3% profit share - Requires 390,625 team members
   - **Level 9 (Crown)**: 2% profit share - Requires 1,953,125 team members
   - **Level 10 (Emperor)**: 1% profit share - Requires 9,765,625 team members

2. **MLM Earnings Distribution**
   - When a team member generates daily profit:
     - Team member receives full profit in **Earnings Balance**
     - You (as sponsor) receive a percentage in **Network Balance** based on your MLM level
   - MLM earnings = Team member's net profit × (Your profit share % ÷ 100)
   - Earnings are distributed automatically when your downline members earn

3. **Automatic Level Upgrades**
   - System checks your team size daily
   - When your team reaches the next level threshold, you are automatically upgraded
   - New level rewards are unlocked
   - Physical rewards become claimable at milestone levels

4. **Viewing MLM Network**
   - Go to **"Network"** section in your dashboard
   - View your downline network tree
   - Check team size, business volume, and earnings
   - Track referral performance and milestones

---

### 9. Wallet & Balance Management

#### Wallet Balance Types

Your wallet contains four balance types:

1. **Capital Balance**
   - Your deposited capital amount
   - Used for daily earnings calculation
   - Can be withdrawn after lock-in period

2. **Earnings Balance**
   - Daily earnings from capital deposits
   - Profit from your investments
   - Can be withdrawn or transferred to capital

3. **Network Balance**
   - MLM earnings from referrals
   - Commission from team members
   - Can be withdrawn or transferred to capital

4. **Trading Balance**
   - Additional trading profits (if applicable)
   - Can be transferred to capital

#### Transferring Balances

1. **Transfer Network/Earnings to Capital**
   - Go to **"Wallet"** or **"Funds"** section
   - Click **"Transfer"** button
   - Select source balance:
     - **Network Balance** → Capital
     - **Earnings Balance** → Capital
     - **Trading Balance** → Capital
   - Enter transfer amount
   - Confirm transfer
   - Amount is instantly transferred to capital balance

2. **Benefits of Transferring to Capital**
   - Increased capital = Higher daily earnings
   - Compound your profits
   - Easy withdrawal and deposit management

---

### 10. Withdrawals

#### Withdrawal Types

You can withdraw from two balance types:

1. **Capital Withdrawal**
   - Withdraw your original capital amount
   - Subject to lock-in period (typically 40 days)
   - Requires approved beneficiary

2. **Earnings Withdrawal**
   - Withdraw your earnings/profit
   - Can withdraw anytime (subject to available balance)
   - Requires approved beneficiary

#### Withdrawal Process

1. **Initiate Withdrawal**
   - Go to **"Withdrawals"** section
   - Select withdrawal type (Capital or Earnings)
   - Select an **approved beneficiary** (Bank Account or UPI)
   - Enter withdrawal amount
   - Review withdrawal details

2. **Submit Withdrawal Request**
   - Confirm withdrawal request
   - Status will be **"Pending"**
   - Your balance is reserved (not deducted yet)

3. **Admin Processing**
   - Admin reviews your withdrawal request
   - Admin processes the payment
   - When approved/paid:
     - Status changes to **"Paid"**
     - Balance is deducted from your wallet
     - You receive an **approval/paid email** notification containing:
       - Withdrawal amount
       - Payment reference ID
       - Beneficiary details
       - Processing status

4. **Payment Timeline**
   - Payments are processed within 2-3 business days
   - Amount is transferred to your registered bank account/UPI
   - Check your bank account for credit

5. **Withdrawal Limits**
   - Minimum withdrawal amount: Check platform limits
   - Maximum withdrawal: Based on available balance
   - Capital withdrawals: Subject to lock-in period completion

---

### 11. Profile Management

#### Profile Features

1. **Personal Information**
   - View and update your profile
   - Check your TAI ID
   - View account status and activation date

2. **Referral Code**
   - Your phone number is your referral code
   - Share with others to build your network
   - Track your referral performance

3. **KYC Status**
   - View KYC submission status
   - Check approval/rejection status
   - Update KYC documents if needed

4. **Beneficiary Management**
   - View all beneficiaries
   - Check approval status
   - Add new beneficiaries
   - Update beneficiary details

5. **Account Settings**
   - Update email and phone (if allowed)
   - Change password
   - View account activity

---

### 12. Support & Help

#### Getting Help

1. **Support Tickets**
   - Go to **"Support"** section
   - Create a new support ticket
   - Describe your issue or query
   - Attach relevant documents/screenshots
   - Submit ticket and wait for admin response

2. **Ticket Status**
   - Track your support tickets
   - View admin responses
   - Reply to tickets if needed
   - Close tickets when resolved

3. **Contact Information**
   - Check "Contact Us" or "Help Center" for contact details
   - Email support for urgent queries
   - Refer to FAQ section for common questions

---

### 13. Important Notes & Best Practices

#### Security Best Practices

1. **Password Security**
   - Use a strong, unique password
   - Never share your password
   - Change password regularly
   - Use password reset feature if forgotten

2. **OTP Safety**
   - Never share OTP codes with anyone
   - OTPs expire in 10 minutes
   - Only enter OTP on official platform
   - Beware of phishing attempts

3. **Account Security**
   - Logout after each session (especially on shared devices)
   - Keep your email and phone number updated
   - Report suspicious activity immediately

#### Financial Best Practices

1. **Deposits**
   - Keep transaction IDs and payment proofs safe
   - Verify deposit amounts before submission
   - Wait for admin approval before expecting capital credit

2. **Withdrawals**
   - Ensure beneficiary is approved before requesting withdrawal
   - Verify withdrawal amount and beneficiary details
   - Keep payment reference IDs for records

3. **Earnings**
   - Understand daily earnings calculation
   - Monitor earnings regularly
   - Transfer earnings to capital for compounding

4. **MLM Network**
   - Build your network by sharing referral codes
   - Support your downline members
   - Monitor team performance and growth
   - Work towards level upgrades for higher profit shares

#### Email Notifications

You will receive email notifications for:
- ✅ Account approval/activation
- ✅ Deposit approval/rejection
- ✅ KYC approval/rejection
- ✅ Beneficiary approval/rejection
- ✅ Daily earnings summary (6 PM IST)
- ✅ Withdrawal approval/payment
- ✅ Password reset OTP
- ✅ Login OTP (optional)

Always check your registered email inbox (and spam folder) for important notifications.

---

### 14. Quick Reference Guide

| Feature | Requirement | Timeframe | Email Notification |
|---------|------------|-----------|-------------------|
| Registration | Name, Email, Phone, Password | Immediate | No |
| Account Approval | Admin review | 1-24 hours | Yes (with TAI ID) |
| Login | Email, Password, OTP | Immediate | Yes (OTP sent) |
| Deposit | Min ₹20,000, Payment Proof | Immediate | No (submission) |
| Deposit Approval | Admin review | 1-48 hours | Yes (approval/rejection) |
| KYC Submission | Documents upload | Immediate | No (submission) |
| KYC Approval | Admin review | 1-48 hours | Yes (approval/rejection) |
| Beneficiary Addition | Bank/UPI details, Documents | Immediate | No (submission) |
| Beneficiary Approval | Admin review | 1-48 hours | Yes (approval/rejection) |
| Daily Earnings | Active capital deposit | Daily at 00:01 | Yes (6 PM summary) |
| MLM Activation | 5 active direct referrals | Automatic | No |
| Withdrawal Request | Approved beneficiary | Immediate | No (submission) |
| Withdrawal Approval | Admin processing | 1-3 days | Yes (paid notification) |
| Password Reset | Email verification | Immediate | Yes (OTP sent) |

---

### 15. Troubleshooting Common Issues

#### Login Issues

- **Forgot Password**: Use "Forgot Password" feature to reset
- **OTP Not Received**: Check email and SMS, request new OTP
- **Account Not Approved**: Wait for admin approval, check email for status

#### Deposit Issues

- **Deposit Not Showing**: Wait for admin approval (check email)
- **Deposit Rejected**: Check email for rejection reason, resubmit with corrections
- **Capital Not Credited**: Contact support with transaction ID

#### Withdrawal Issues

- **Cannot Add Withdrawal**: Ensure beneficiary is approved
- **Withdrawal Pending**: Wait for admin processing (check email for updates)
- **Payment Not Received**: Check payment reference ID, contact support after 3 business days

#### KYC/Beneficiary Issues

- **KYC Rejected**: Check email for feedback, update documents and resubmit
- **Beneficiary Rejected**: Review remarks, correct details and resubmit
- **Documents Not Uploading**: Check file size and format, try again

#### Earnings Issues

- **Earnings Not Showing**: Wait for daily calculation (runs at midnight)
- **Earnings Email Missing**: Check spam folder, earnings calculated daily
- **MLM Earnings Not Received**: Verify MLM activation and referral status

---

### 16. Contact & Support

For technical issues, account queries, or general support:

- **Support Portal**: Create a ticket in "Support" section
- **Email**: Check platform contact details
- **Help Center**: Visit FAQ and documentation sections

**Important**: Always provide your TAI ID and email when contacting support for faster resolution.

---

*Last Updated: Based on current platform implementation. Features and processes may be updated. Always refer to the latest platform notifications and emails.*

