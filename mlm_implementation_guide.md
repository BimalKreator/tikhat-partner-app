# MLM System Implementation Guide

## Overview
This MLM (Multi-Level Marketing) system implements a 10-level reward structure with profit sharing. Users must have **5 active direct referrals** to activate their MLM subscription.

## Key Features

### 1. **10-Level Reward System**
- **Level 1 (Associate)**: 10% profit share, Smart Watch (5 team members required)
- **Level 2 (Bronze)**: 9% profit share, Lenovo Tab + Bangkok Trip (25 team)
- **Level 3 (Silver)**: 8% profit share, HP Laptop + Malaysia Trip (125 team)
- **Level 4 (Gold)**: 7% profit share, TVS iQube + Singapore Trip (625 team)
- **Level 5 (Platinum)**: 6% profit share, Royal Enfield + Dubai Trip (3,125 team)
- **Level 6 (Diamond)**: 5% profit share, Tata Punch EV + Italy Trip (15,625 team)
- **Level 7 (Elite)**: 4% profit share, Mahindra BE6 + UK Trip (78,125 team)
- **Level 8 (Legend)**: 3% profit share, BMW 5 Series + Russia Trip (390,625 team)
- **Level 9 (Crown)**: 2% profit share, ₹2.5 Cr Villa + Australia Trip (1,953,125 team)
- **Level 10 (Emperor)**: 1% profit share, ₹5 Cr Villa Dubai + USA Trip (9,765,625 team)

### 2. **Activation Requirements**
- User must have 5 direct referrals
- Each referral must have at least one active deposit
- Once activated, user starts at Level 1 (Associate)

### 3. **Profit Distribution**
When a team member generates daily profit:
1. Team member gets their full profit in `earningsBalance`
2. Their direct sponsor gets a percentage in `networkBalance` based on sponsor's MLM level
3. MLM earnings are calculated as: `net_profit × (sponsor_level_percentage / 100)`

### 4. **Automatic Level Upgrades**
- System checks team size daily
- When team reaches next level threshold, user is automatically upgraded
- New reward is recorded and physical reward becomes claimable

## Database Collections

### `mlm_subscriptions`
```javascript
{
  id: "uuid",
  userId: "user_id",
  depositId: "deposit_id",  // Links to capital deposit
  planId: "plan_id",
  currentLevel: 1,
  currentTitle: "Associate",
  profitSharePercent: 10.0,
  totalDirectReferrals: 5,
  totalTeamSize: 125,
  totalTeamBusiness: 50000.0,
  isActive: true,
  activatedAt: "2025-01-15T...",
  createdAt: "2025-01-15T...",
  updatedAt: "2025-01-15T..."
}
```

### `mlm_rewards`
```javascript
{
  id: "uuid",
  userId: "user_id",
  mlmSubscriptionId: "sub_id",
  level: 2,
  title: "Bronze",
  profitSharePercent: 9.0,
  cashRewardUsd: 0,
  physicalReward: "Lenovo Tab + 3N Bangkok Trip",
  achievedAt: "2025-01-20T...",
  claimed: false,
  claimedAt: null
}
```

### `mlm_earnings`
```javascript
{
  id: "uuid",
  userId: "sponsor_id",  // Who receives the earning
  mlmSubscriptionId: "sub_id",
  fromUserId: "team_member_id",  // Who generated the profit
  fromDepositId: "deposit_id",
  date: "2025-01-15T...",
  baseNetProfit: 1000.0,  // Team member's profit
  profitSharePercent: 10.0,  // Sponsor's level %
  mlmEarning: 100.0,  // Actual MLM earning (1000 × 10%)
  level: 1,
  balanceType: "networking",
  createdAt: "2025-01-15T..."
}
```

## Installation Steps

### 1. Create Model Files

**File: `models/mlm_models.py`**
- Contains all MLM-related Pydantic models
- Already provided in artifacts above

### 2. Create Service Files

**File: `services/mlm_service.py`**
- Core MLM logic functions
- Team size calculation
- Level upgrade logic
- Profit distribution
- Already provided in artifacts above

### 3. Create Controller Files

**File: `controllers/mlm_controller.py`**
- API endpoint logic
- Dashboard aggregation
- Team management
- Already provided in artifacts above

### 4. Create Route Files

**File: `routes/mlm_routes.py`**
- FastAPI route definitions
- Already provided in artifacts above

### 5. Update Existing Files

**File: `controllers/earning_controller.py`**
Add MLM distribution to daily earnings processing:

```python
from services.mlm_service import distribute_mlm_earnings

# In process_daily_earnings_controller, after saving earning:
await distribute_mlm_earnings(
    from_user_id=user_id,
    from_deposit_id=deposit_id,
    net_profit=earning_data["netProfit"],
    date=today
)
```

### 6. Update Main App

**File: `main.py` or `app.py`**

```python
from routes.mlm_routes import router as mlm_router

app.include_router(mlm_router)
```

### 7. Update Deposit Approval Logic

**File: `controllers/deposit_controller.py`**

```python
from services.mlm_service import activate_mlm_subscription

# After approving a deposit:
async def approve_deposit_controller(deposit_id: str, admin_user: Dict):
    # ... existing approval logic ...
    
    # Activate MLM subscription if eligible
    await activate_mlm_subscription(
        user_id=deposit["userId"],
        deposit_id=deposit_id
    )
```

## API Endpoints

### 1. Create MLM Subscription
```http
POST /mlm/subscribe
Authorization: Bearer <token>
Content-Type: application/json

{
  "depositId": "deposit-uuid"
}
```

**Response:**
```json
{
  "id": "mlm-sub-uuid",
  "userId": "user-uuid",
  "depositId": "deposit-uuid",
  "currentLevel": 1,
  "currentTitle": "Associate",
  "profitSharePercent": 10.0,
  "totalDirectReferrals": 5,
  "totalTeamSize": 5,
  "totalTeamBusiness": 100000.0,
  "isActive": true,
  "nextLevel": {
    "level": 2,
    "title": "Bronze",
    "requiredTeam": 25,
    "currentTeam": 5
  },
  "activatedAt": "2025-01-15T..."
}
```

### 2. Get MLM Dashboard
```http
GET /mlm/dashboard
Authorization: Bearer <token>
```

**Response:**
```json
{
  "subscription": { /* subscription details */ },
  "teamMembers": [
    {
      "userId": "member-uuid",
      "name": "John Doe",
      "email": "john@example.com",
      "phone": "+919876543210",
      "level": 1,
      "joinedAt": "2025-01-10T...",
      "totalBusiness": 50000.0,
      "isActive": true,
      "currentMLMLevel": 1,
      "currentMLMTitle": "Associate"
    }
  ],
  "monthlyEarnings": 5000.0,
  "totalEarnings": 15000.0,
  "rewardsEarned": [ /* reward objects */ ],
  "nextReward": {
    "level": 2,
    "title": "Bronze",
    "requiredTeam": 25,
    "currentTeam": 5,
    "physicalReward": "Lenovo Tab + 3N Bangkok Trip",
    "profitSharePercent": 9.0
  }
}
```

### 3. Get Rewards Table
```http
GET /mlm/rewards
```

**Response:**
```json
[
  {
    "level": 1,
    "title": "Associate",
    "profitSharePercent": 10.0,
    "cashRewardUsd": 0,
    "physicalReward": "Smart Watch",
    "requiredTeam": 5
  },
  // ... 9 more levels
]
```

### 4. Get Team Details
```http
GET /mlm/team
Authorization: Bearer <token>
```

### 5. Get MLM Earnings
```http
GET /mlm/earnings/{user_id}
Authorization: Bearer <token>
```

## Workflow

### User Journey

1. **User Signs Up**
   - Uses referral code from sponsor
   - `referrerId` is set in User model

2. **User Makes Deposit**
   - Creates deposit ≥ ₹20,000
   - Deposit goes to "pending" status

3. **Admin Approves Deposit**
   - Deposit status → "active"
   - System checks if user has 5 active direct referrals
   - If yes: MLM subscription created (Level 1)
   - If no: MLM subscription created but inactive

4. **Daily Earnings Processing (Cron Job)**
   - For each active deposit:
     - Calculate daily profit
     - Credit to user's `earningsBalance`
     - Find user's sponsor
     - Calculate MLM earning for sponsor
     - Credit to sponsor's `networkBalance`
     - Check if sponsor qualifies for level upgrade

5. **Level Upgrades**
   - Automatic when team size reaches threshold
   - Reward record created
   - User notified (implement notification)

6. **Claiming Rewards**
   - User views rewards in dashboard
   - Admin marks reward as "claimed" after delivery

## Testing Checklist

- [ ] User can create MLM subscription after 5 referrals
- [ ] MLM subscription blocked if < 5 referrals
- [ ] Daily earnings correctly distributed to sponsors
- [ ] Team size calculated correctly (recursive)
- [ ] Level upgrades trigger automatically
- [ ] Rewards are recorded when level is achieved
- [ ] Dashboard shows correct statistics
- [ ] Network balance increases with team earnings
- [ ] Multiple levels of sponsorship work correctly

## Performance Considerations

1. **Team Size Calculation**: Recursive function can be slow for large teams
   - Consider caching team size
   - Update incrementally instead of full recalculation

2. **Daily Processing**: Process in batches
   - Limit concurrent database operations
   - Use proper indexing on collections

3. **Dashboard Queries**: Implement pagination
   - Limit team members shown
   - Add filters for team view

## MongoDB Indexes

```javascript
// mlm_subscriptions
db.mlm_subscriptions.createIndex({ userId: 1, isActive: 1 })
db.mlm_subscriptions.createIndex({ depositId: 1 })

// mlm_earnings
db.mlm_earnings.createIndex({ userId: 1, date: -1 })
db.mlm_earnings.createIndex({ fromUserId: 1 })

// mlm_rewards
db.mlm_rewards.createIndex({ userId: 1, level: 1 })
```

## Future Enhancements

1. **Notification System**: Alert users of level upgrades
2. **Genealogy Tree**: Visual representation of downline
3. **Compression System**: Binary/unilevel compression
4. **Rank Qualifications**: Additional requirements beyond team size
5. **Bonus Pools**: Shared pools for top performers
6. **Withdrawal System**: Cash out networking balance
7. **Admin Dashboard**: Track all MLM activities platform-wide