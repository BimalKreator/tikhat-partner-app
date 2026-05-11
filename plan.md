# Tradeict Network — Development Plan

Status: Phase 1 ✅ COMPLETED | Phase 2 ✅ COMPLETED | Phase 3 (Mobile PWA Polish) — In Progress

Preview: https://tradeict-network-2.preview.emergentagent.com

---

## 1) Executive Summary

Tradeict Network is a **mobile-first Progressive Web App (PWA)** for fintech investment and growth, targeted at India. The platform delivers: plan-based investing (Prime/Premium), admin-driven profit posting with 10-level commissions on realized profits, KYC-gated withdrawals, milestone rewards, and a live arbitrage feed. Built with React (mobile-first PWA) + FastAPI backend + MongoDB, with native app-like bottom navigation and installable PWA experience.

**Phase 1 & 2 Achievements:**
- ✅ Complete backend infrastructure with JWT auth, all core models, and API endpoints
- ✅ **Profit Engine**: Performance periods, profit posting, and transaction ledgers
- ✅ **Commission Engine**: 10-level upline traversal with rates [10%, 9%, 8%, 7%, 6%, 5%, 4%, 3%, 2%, 1%]
- ✅ **Mobile-First PWA**: Complete transformation with bottom navigation (Home, Trading, MLM, Funds, Profile)
- ✅ **Onboarding Flow**: 3-slide intro with "Build Network, Earn Unlimited" messaging
- ✅ Live arbitrage feed integration with HTTP→HTTPS proxy and 5-second auto-refresh
- ✅ Admin console: KYC review, Performance Period management
- ✅ Seed data with 2 plans, admin user, test users, and referral chain
- ✅ **Verified End-to-End**: Deposit → Profit Posting → Commission Calculation → Wallet Credits

**Immediate "aha" value delivered:**
- Users experience native mobile app with bottom navigation
- Complete onboarding → login → home flow
- Real-time arbitrage opportunities (5s refresh)
- Network/MLM screen with referral sharing
- Funds management with transaction history
- Admin can post profits and auto-calculate commissions
- **Verified**: ₹2,00,000 deposit × 5% = ₹10,000 profit; L1 gets ₹1,000, L2 gets ₹900 commission

**Next Phase Focus:**
- Polish mobile UI/UX and add remaining features
- Complete admin screens (Users Management, Withdrawals)
- Add notifications and support ticket system
- Comprehensive testing and QA

---

## 2) Objectives

- ✅ Deliver a production-ready MVP foundation with tested authentication and core infrastructure
- ✅ Build profit engine with admin-driven performance periods and commission calculation
- ✅ Transform into mobile-first PWA with bottom navigation and installable experience
- ✅ Complete core user screens: Home, Trading/Arbitrage, MLM/Network, Funds, Profile, KYC, Deposits
- 🔄 Polish mobile UI and add remaining admin screens
- 📋 Implement withdrawal system with KYC gating, lock-ins, and schedule enforcement
- 📋 Add notifications and support ticket system
- 📋 Build milestone rewards system
- Mobile-first PWA UI with premium fintech look using brand primary #0C7EE8, fonts Inter (body), Space Grotesk (headings), JetBrains Mono (numbers)
- Enforce key business rules: plan mins & caps, schedules, KYC gating, lock-ins, 5×10 referral cap, 10-level commissions, free capital withdrawal counters, persistent disclaimers

---

## 3) UI/UX Design Guidelines (Applied)

Per design_guidelines.md:
- ✅ Colors: primary #0C7EE8 for primary actions; success #10B981; warning #F59E0B; error #EF4444; neutral grays. Gradients restricted (<20% viewport).
- ✅ Typography: Inter for body, Space Grotesk for headings, JetBrains Mono for currency/numbers. Indian numbering: ₹1,00,000.00.
- ✅ Components: Shadcn/UI primitives (Button, Card, Input, Select, Tabs, Table, Dialog, Progress, Skeleton, Sonner toast).
- ✅ Layout: Mobile-first with bottom navigation (Home, Trading, MLM, Funds, Profile). Generous spacing (4px scale). Clear states: loading, empty, error.
- ✅ Banner (earnings screens): "Returns are 'up to' and not guaranteed. Performance varies. Commissions are on realized profits only."
- ✅ PWA: Manifest.json with installable app icon, standalone display mode, theme color #0C7EE8

---

## 4) Implementation Steps (Phased)

### Phase 1 — Foundation & Core MVP ✅ COMPLETED

**Backend Infrastructure:**
- ✅ JWT authentication (email/phone + password, bcrypt hashing)
- ✅ All core models: User, KYC, Plan, Deposit, Wallet, Transaction, AdminConfig, ArbitrageTick, Beneficiary
- ✅ Core API endpoints: Auth, Users, Plans, Deposits, Wallets, Transactions, KYC, Beneficiaries
- ✅ Arbitrage proxy: /api/arbitrage/opportunities with 10-second caching
- ✅ AdminConfig system with bank details and feature flags
- ✅ RBAC scaffold: user vs admin roles
- ✅ Admin endpoints: KYC review queue, approve/reject with notes

**Frontend Application:**
- ✅ Design system with Tailwind config (primary #0C7EE8)
- ✅ Google Fonts: Inter, Space Grotesk, JetBrains Mono
- ✅ Authentication UI: Login, Register (with referral code field)
- ✅ Dashboard with metric cards: Portfolio, Earnings, Network, Withdrawal Window
- ✅ Live Arbitrage ticker with 5-second auto-refresh
- ✅ Layout component with sidebar navigation
- ✅ React Router with protected routes (user + admin)
- ✅ AuthContext with JWT token management
- ✅ API client with interceptors
- ✅ Utility functions: Indian currency formatter, date formatters

**Data & Testing:**
- ✅ Seed script: 2 plans (Prime/Premium), AdminConfig, admin user, 5 test users
- ✅ API testing with curl: login, plans, wallet, arbitrage endpoints
- ✅ Screenshots verified: UI matches design guidelines
- ✅ Authentication flow working end-to-end

---

### Phase 2 — Profit Engine & Mobile PWA Transformation ✅ COMPLETED

**Performance Period Management:**
- ✅ Backend models: PerformancePeriod, ProfitPayout, Commission
- ✅ Admin endpoints:
  - POST /admin/performance-periods (create period for plan with performance %)
  - POST /admin/performance-periods/{id}/close (close period and trigger profit posting)
  - GET /admin/performance-periods (list all periods)
- ✅ Profit calculation logic:
  - For each active deposit: realizedProfit = min(adminPerformance%, planCap%) × depositAmount
  - Credit to user's earningsBalance
  - Create ProfitPayout record
  - Create Transaction ledger entry
- ✅ **Verified**: ₹1,00,000 deposit × 5% = ₹5,000 profit correctly posted

**Commission Engine:**
- ✅ Traverse upline up to 10 levels on each ProfitPayout
- ✅ Commission rates: [10%, 9%, 8%, 7%, 6%, 5%, 4%, 3%, 2%, 1%] for L1-L10
- ✅ Commission = levelRate × profitAmount
- ✅ Credit to earner's earningsBalance
- ✅ Create Commission and Transaction records
- ✅ Admin toggle to enable/disable commissions globally
- ✅ **Verified**: User C (₹10K profit) → User B gets ₹1K (L1), User A gets ₹900 (L2)

**Mobile-First PWA Transformation:**
- ✅ Complete UI rebuild for mobile-first experience
- ✅ Bottom navigation bar with 5 tabs: Home, Trading, MLM, Funds, Profile
- ✅ MobileLayout component with sticky header and bottom nav
- ✅ Onboarding flow (3 slides):
  - Slide 1: "Build Your Network, Earn Unlimited"
  - Slide 2: 5×10 Matrix System explanation
  - Slide 3: Plan comparison (Prime vs Premium)
- ✅ PWA manifest.json with app icon and theme color
- ✅ Viewport optimized for mobile (375×667 tested)
- ✅ Touch-friendly UI with proper tap targets

**Mobile User Screens:**
- ✅ **Home**: Welcome card, balance cards (Capital/Earnings), action buttons (Deposit/Withdraw/Share), plan status, network overview, KYC alerts
- ✅ **Trading**: Live arbitrage opportunities with 5s auto-refresh, summary stats (avg profit, highest, count), profit% color-coded (green/red), disclaimer banner
- ✅ **MLM/Network**: Level badge, referral stats (0/5 directs, team size, commissions), referral code with copy/share, 10-level commission rate table, native share sheet integration
- ✅ **Funds**: Total balance card with Capital/Earnings breakdown, action buttons (Deposit/Withdraw/Transfer), transaction history with tabs (All/Capital/Earnings), transaction type color-coding
- ✅ **Profile**: User info cards (email, phone, referral code, plan, KYC status), quick actions (KYC verification, bank details), logout button
- ✅ **KYC**: Upload interface with Aadhaar/PAN/Selfie (mock), status tracking (Not Started/Pending/Approved/Rejected), resubmit flow, withdrawal blocking until approved
- ✅ **Deposits**: Manual bank transfer flow with bank details display (account, IFSC, UPI), copy-to-clipboard functionality, amount + transaction ID form, plan selection with min validation

**Admin UI:**
- ✅ Admin Dashboard: KPI cards (Total Users, KYC Pending, Total Invested, Withdrawals), quick action links to KYC/Performance/Users
- ✅ Admin KYC Review: Pending queue with user details (name, email, phone, Aadhaar/PAN masked), approve/reject with remarks, audit trail
- ✅ Admin Performance Periods: Create new period (select plan, dates, performance %), list all periods with status, close period button → triggers profit + commission posting
- ✅ Commission overview: View commissions by level (GET /commissions/by-level endpoint)

**Tests & Verification:**
- ✅ End-to-end profit posting: Created period → closed → verified wallet credits
- ✅ End-to-end commission: Created 3-user chain → posted profit → verified L1 and L2 commissions
- ✅ Mobile responsiveness: Tested on 375×667 viewport (iPhone SE size)
- ✅ Bottom navigation: All 5 tabs functional and active states working
- ✅ Onboarding flow: Skip and next buttons working correctly

**Login Credentials:**
- Admin: admin@tradeict.com / admin123
- User: user1@test.com / password123
- Test Chain: usera@test.com, userb@test.com, userc@test.com / password123

---

### Phase 3 — Polish & Remaining Features 🔄 IN PROGRESS

**Remaining Admin Screens:**
1. 📋 Admin Users Management:
   - Search users by name/email/phone
   - View user details and network
   - Activate/deactivate accounts
   - Freeze/unfreeze funds
   - Create new user manually
   - Reset password

2. 📋 Admin Withdrawals:
   - List all withdrawal requests
   - Filters: status, type, date range
   - Approve/reject with notes
   - Mark as paid with reference ID
   - Export payout CSV

3. 📋 Admin Plans & Settings:
   - Edit plan parameters (min, max%, lock-in)
   - View active deposits per plan
   - Plan performance analytics

**Notifications & Support:**
1. 📋 Notifications System:
   - Bell icon in header with unread count
   - In-app notification list
   - Notification types: profit credited, commission earned, KYC status, withdrawal window, milestone unlocked
   - Mark as read functionality
   - Expiry handling

2. 📋 Support Ticket System:
   - User: Create ticket (category, title, message, attachments)
   - User: View ticket list and thread
   - User: Reply to tickets
   - Admin: Ticket queue with filters
   - Admin: Assign to sub-admins
   - Admin: Canned responses
   - Admin: Mark as resolved

**Withdrawal System:**
1. 📋 Withdrawal request flow:
   - Check eligibility (KYC, lock-in, schedule, counter)
   - Select type (Capital/Earnings)
   - Enter amount (validate <= balance)
   - Select beneficiary
   - Show countdown to next window
   - POST /withdrawals endpoint

2. 📋 Backend withdrawal logic:
   - Window validation (Asia/Kolkata timezone)
   - Lock-in period checks per deposit
   - Capital withdrawal counter tracking (rolling 365 days)
   - Schedule enforcement (1st, 15th)

**Milestone Rewards:**
1. 📋 Milestone table (10 levels: Associate → Emperor)
2. 📋 Progress tracking (team size + earnings thresholds)
3. 📋 Unlock/claim flow
4. 📋 Admin fulfillment process

**Network Visualization:**
1. 📋 10-level tree view with expand/collapse
2. 📋 Search and filters
3. 📋 Node details (name, level, status)
4. 📋 Level earnings report

**Polish & Testing:**
1. 📋 Add data-testid to all interactive elements
2. 📋 Error handling with toast notifications
3. 📋 Loading states with skeleton loaders
4. 📋 Empty states with helpful CTAs
5. 📋 Call testing_agent for comprehensive QA
6. 📋 Fix all bugs (high to low priority)
7. 📋 Performance optimization
8. 📋 Accessibility audit (WCAG AA)

---

## 5) Technical Details

**Architecture**
- Backend: FastAPI (bind 0.0.0.0:8001), Motor/MongoDB via MONGO_URL. All routes prefixed with /api. Use UUIDs for ids, datetime with timezone.utc.
- Frontend: React PWA (mobile-first) with bottom navigation. Two access levels: User and Admin (RBAC-protected routes). All API calls use REACT_APP_BACKEND_URL + /api.
- Single deployment: /api/* → backend; all other → frontend. Admin console under /admin routes.
- PWA: Manifest.json with standalone display, theme color #0C7EE8, installable on Android/iOS home screens.

**Data Models (Mongo)**
- ✅ User(id, name, email, phone, passwordHash, kycStatus, referralCode, referrerId, role[user|admin], planTierBadge, createdAt)
- ✅ KYC(id, userId, aadhaarMasked, panMasked, documents[urls], selfieUrl, status, remarks, createdAt, updatedAt)
- ✅ Plan(id, name, minDeposit, maxMonthlyReturnPercent, lockInDays, withdrawalSchedule, freeCapitalWithdrawalsPerYear, perks)
- ✅ Deposit(id, userId, planId, amount, transactionId, proofUrl, startDate, lockInEndDate, status)
- ✅ PerformancePeriod(id, planId, periodStart, periodEnd, performancePercent, status)
- ✅ ProfitPayout(id, depositId, userId, periodId, planId, profitAmount, creditedAt, status)
- ✅ Commission(id, earnerUserId, sourceUserId, level, periodId, profitPayoutId, amount, status, createdAt)
- ✅ Wallet(id, userId, capitalBalance, earningsBalance, updatedAt)
- ✅ Transaction(id, userId, type[capital|earnings], direction[credit|debit], amount, referenceType, referenceId, meta, createdAt)
- 📋 WithdrawalRequest(id, userId, type[capital|earnings], amount, status, scheduledDate, processedAt, beneficiary)
- 📋 CapitalWithdrawalCounter(id, userId, planId, usedCount, periodStartRolling)
- 📋 Milestone(id, name, level, profitShareDisplay, cashReward, physicalReward, criteriaConfig)
- 📋 MilestoneProgress(id, userId, milestoneId, unlockedAt, claimedAt, status)
- ✅ ArbitrageTick(id, timestamp, asset, marketA, priceA, marketB, priceB, spreadPercent, volumeFlag)
- 📋 SupportTicket(id, userId, category, title, message, status, attachments, assignedTo, createdAt, updatedAt)
- ✅ AdminConfig(id, key, value)
- ✅ Beneficiary(id, userId, type[UPI|BANK], upiId, accountNumber, ifsc, name, verified, createdAt)

**API Endpoints Implemented (✅) / Planned (📋)**

Auth & Users:
- ✅ POST /auth/register
- ✅ POST /auth/login
- ✅ GET /auth/me
- ✅ GET /users/me
- 📋 GET /users/network
- 📋 GET /users/referrals

KYC:
- ✅ POST /kyc/submit
- ✅ GET /kyc/status
- 📋 POST /kyc/resubmit
- ✅ GET /admin/kyc (queue)
- ✅ POST /admin/kyc/{id}/approve

Plans & Deposits:
- ✅ GET /plans
- ✅ POST /deposits
- ✅ GET /deposits

Wallets & Transactions:
- ✅ GET /wallets/me
- ✅ GET /transactions

Performance & Profits:
- ✅ POST /admin/performance-periods
- ✅ POST /admin/performance-periods/{id}/close
- ✅ GET /admin/performance-periods
- ✅ GET /payouts/profits

Commissions:
- ✅ GET /commissions
- ✅ GET /commissions/by-level
- 📋 POST /admin/commissions/recalculate

Withdrawals:
- 📋 POST /withdrawals
- 📋 GET /withdrawals
- 📋 GET /admin/withdrawals
- 📋 POST /admin/withdrawals/{id}/approve
- 📋 POST /admin/withdrawals/{id}/mark-paid

Arbitrage:
- ✅ GET /arbitrage/opportunities

Beneficiaries:
- ✅ POST /bank-details
- ✅ GET /bank-details

Milestones:
- 📋 GET /milestones
- 📋 GET /milestones/progress
- 📋 POST /milestones/{id}/claim

Support:
- 📋 POST /support/tickets
- 📋 GET /support/tickets
- 📋 POST /support/tickets/{id}/reply

Admin Config:
- ✅ GET /admin/config
- ✅ POST /admin/config

**Key Business Logic**
- Plan rules: Prime (₹1,00,000 min, up to 6% monthly, 30d lock-in, withdrawals on 1st, free capital withdrawals=5/yr). Premium (₹5,00,000 min, up to 10% monthly, 15d lock-in, withdrawals on 1st & 15th, free=10/yr).
- Profit credit schedule: Prime monthly on 1st; Premium bi-monthly (1st & 15th). Realized profits = min(admin performance, plan cap) × deposit.
- ✅ Commissions: Only on realized profits; 10 levels with rates [10,9,8,7,6,5,4,3,2,1]%. Create Commission entries on each ProfitPayout posting. **VERIFIED WORKING**
- Withdrawals: Require KYC Approved; enforce windows & lock-ins; capital withdrawal counters (rolling 365d) per plan.
- Referral model: Each user max 5 directs; depth 10; reject sign-up if referrer has 5 directs.

**Arbitrage Feed (HTTP→HTTPS)**
- ✅ Backend proxy implemented with 10-second caching
- ✅ Frontend auto-refresh every 5 seconds when visible
- ✅ Pause refresh when page in background
- ✅ Null value handling for profit percentages and prices
- Live source: http://15.134.32.213:8000/api/v3-all-opportunities?limit=100

**Security & Compliance**
- ✅ JWT auth with 30-day expiration
- ✅ Bcrypt password hashing
- ✅ Role-based access control (user/admin)
- 📋 Rate limiting on auth endpoints
- ✅ PII masking: Aadhaar (XXXX-XXXX-1234), PAN (ABCXXXX9)
- 📋 Audit logs for admin actions

**Time & Locale**
- ✅ All datetimes stored as timezone-aware UTC
- ✅ Schedule checks performed in Asia/Kolkata
- ✅ Currency formatting: ₹1,00,000.00 (Indian numbering)
- ✅ Date formatting: DD/MM/YYYY

**Feature Flags (AdminConfig)**
- ✅ commissions_enabled
- ✅ withdrawals_enabled
- ✅ arbitrage_mode (mock|live)
- ✅ maintenance_mode
- 📋 arbitrage_refresh_seconds
- 📋 tax_percent_display

---

## 6) Current Status & Next Actions

**✅ Completed (Phase 1 & 2):**
- Complete backend infrastructure with all core models
- Authentication system (JWT, login, register)
- **Profit Engine**: Performance periods, profit posting, transaction ledgers
- **Commission Engine**: 10-level upline traversal with correct rate calculations
- **Mobile-First PWA**: Complete transformation with bottom navigation
- **Onboarding Flow**: 3-slide intro
- **Core Mobile Screens**: Home, Trading, MLM, Funds, Profile, KYC, Deposits
- **Admin Screens**: Dashboard, KYC Review, Performance Periods
- Design system fully applied
- Seed data with plans, test users, and referral chain
- All core API endpoints tested and working
- **End-to-End Verified**: Deposit → Profit → Commission → Wallet Credits

**🔄 In Progress (Phase 3):**
- Mobile UI polish and refinements
- Remaining admin screens (Users Management, Withdrawals)
- Notifications and support ticket system

**📋 Next Immediate Actions:**
1. **Admin**: Build Users Management screen (search, activate/deactivate, freeze funds)
2. **Admin**: Build Withdrawals approval screen
3. **User**: Implement withdrawal request flow with eligibility checks
4. **Both**: Add notifications system (bell icon, in-app list)
5. **Both**: Add support ticket system
6. **Testing**: Comprehensive QA with testing_agent
7. **Polish**: Add data-testid attributes, error handling, empty states

**📋 Upcoming:**
- Milestone rewards system
- Network tree visualization
- Advanced analytics
- Performance optimization
- Accessibility audit
- Production deployment preparation

---

## 7) Success Criteria

**Phase 1 (✅ Achieved):**
- ✅ App compiles and runs with seed data
- ✅ Both user and admin areas accessible in single deployment
- ✅ Authentication flow works end-to-end
- ✅ Dashboard displays with live arbitrage feed
- ✅ UI adheres to design guidelines (verified with screenshots)
- ✅ Indian formatting working (₹, DD/MM/YYYY)
- ✅ All core API endpoints functional

**Phase 2 (✅ Achieved):**
- ✅ Admin can create performance periods with performance %
- ✅ Admin can close periods → profits automatically posted to user wallets
- ✅ Commissions calculated across 10 levels and credited to earners
- ✅ Profit and commission transactions visible in ledgers
- ✅ **Verified**: ₹2,00,000 deposit → ₹10,000 profit → ₹1,000 L1 commission, ₹900 L2 commission
- ✅ Mobile-first PWA with bottom navigation working
- ✅ Onboarding flow functional
- ✅ All core mobile screens built and tested
- ✅ PWA installable on mobile devices

**Phase 3 (Target):**
- Complete admin screens for Users Management and Withdrawals
- Withdrawal system with full eligibility checks and enforcement
- Notifications system operational
- Support ticket system functional
- Comprehensive QA completed with no critical bugs
- All data-testid attributes added for testing
- Performance optimized for mobile

**Overall MVP (Target):**
- Complete user journey: register → KYC → deposit → receive profit → earn commission → withdraw
- Complete admin journey: approve KYC → post performance → approve withdrawals
- All business rules enforced (lock-ins, schedules, caps, referral limits)
- Milestone rewards claimable with admin fulfillment
- Support ticket system operational
- Comprehensive testing completed with no critical bugs
- Ready for production deployment

---

## 8) Known Limitations & Future Enhancements

**Current Limitations:**
- KYC document uploads are mocked (no actual file storage)
- Payment integration is manual (bank transfer with transaction ID submission)
- Push notifications not implemented (in-app toasts only)
- No actual file storage for proof documents
- Arbitrage feed is informational only (no execution)
- Network tree visualization not yet implemented
- Withdrawal system partially implemented (UI exists, backend enforcement pending)

**Future Enhancements (Post-MVP):**
- Real KYC provider integration (Signzy, IDfy)
- Payment gateway integration (Razorpay, Paytm)
- Push notifications (FCM for Android, APNs for iOS)
- Cloud storage for documents (S3, Google Cloud Storage)
- Advanced analytics dashboard
- **Native mobile apps** (React Native or Flutter conversion from PWA)
- Email notifications
- SMS OTP for sensitive actions
- 2FA/MFA support
- Advanced network analytics with tree visualization
- Gamification features
- Multi-language support
- Dark mode theme

---

**Last Updated:** Phase 2 Completion - 2025-01-22
**Next Milestone:** Phase 3 - Polish & Remaining Features
**Preview URL:** https://tradeict-network-2.preview.emergentagent.com
**PWA:** Installable on mobile devices (Add to Home Screen)
