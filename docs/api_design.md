# REST API Design — AI Budget Planning Agent

Base URL: `http://localhost:8000`

---

## Authentication Endpoints

| Method | Endpoint           | Auth | Description              |
|--------|--------------------|------|--------------------------|
| POST   | /api/auth/register | No   | Register new user        |
| POST   | /api/auth/login    | No   | Login, receive JWT token |
| GET    | /api/auth/me       | JWT  | Get current user info    |

### POST /api/auth/register
**Request Body:**
```json
{ "email": "user@example.com", "password": "SecurePass1" }
```
**Response 201:**
```json
{ "id": 1, "email": "user@example.com", "is_active": true }
```

### POST /api/auth/login
**Request Body:**
```json
{ "email": "user@example.com", "password": "SecurePass1" }
```
**Response 200:**
```json
{ "access_token": "eyJhbGci...", "token_type": "bearer" }
```

---

## Profile Endpoints (JWT Required)

| Method | Endpoint     | Description                        |
|--------|--------------|------------------------------------|
| POST   | /api/profile | Create or update financial profile |
| GET    | /api/profile | Get current financial profile      |
| DELETE | /api/profile | Delete profile                     |

### POST /api/profile
**Request Body:**
```json
{
  "name": "Ravi Kumar",
  "age": 28,
  "occupation": "Software Engineer",
  "monthly_income": 75000,
  "fixed_expenses": 20000,
  "variable_expenses": 15000,
  "existing_savings": 50000,
  "total_debt": 100000,
  "financial_goal": "Buy a car",
  "goal_amount": 500000,
  "goal_timeframe_months": 24,
  "expense_details": "{\"rent\": 12000, \"emi\": 8000, \"food\": 8000}"
}
```

---

## Budget Endpoints (JWT Required)

| Method | Endpoint               | Description                    |
|--------|------------------------|--------------------------------|
| POST   | /api/budget/generate   | Generate AI budget plan        |
| GET    | /api/budget/history    | Get all past budgets           |
| GET    | /api/budget/{id}       | Get specific budget by ID      |
| DELETE | /api/budget/{id}       | Delete a budget                |

### POST /api/budget/generate
**Request Body:**
```json
{ "additional_context": "I want to save more aggressively this month" }
```

**Response 201:**
```json
{
  "id": 1,
  "health_score": 72.5,
  "monthly_savings_target": 15000,
  "goal_completion_months": 18,
  "budget_breakdown": "{...}",
  "recommendations": "[...]",
  "expense_categories": "{...}",
  "month_year": "July-2026",
  "ai_response": "{full AI JSON...}",
  "created_at": "2026-07-03T10:00:00"
}
```

---

## Health Check

| Method | Endpoint | Auth | Description   |
|--------|----------|------|---------------|
| GET    | /health  | No   | App liveness  |

---

## Error Response Format
```json
{
  "detail": "Error message here"
}
```

## HTTP Status Codes Used
- 200 OK
- 201 Created
- 204 No Content
- 400 Bad Request (validation errors)
- 401 Unauthorized (invalid/missing JWT)
- 403 Forbidden (inactive account)
- 404 Not Found
- 502 Bad Gateway (AI service error)
- 503 Service Unavailable (AI key not configured)
