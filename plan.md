# E-Commerce Website Backend — Implementation Plan

## Tech Stack

| Layer        | Technology                          |
| ------------ | ----------------------------------- |
| Framework    | FastAPI                             |
| Language     | Python 3.12+                        |
| Database     | PostgreSQL                          |
| ORM          | SQLAlchemy 2.x (async)              |
| Migrations   | Alembic                             |
| Payment      | Razorpay Python SDK                 |
| Auth         | JWT (python-jose + passlib[bcrypt]) |
| Pkg Manager  | uv                                  |
| Validation   | Pydantic v2 (built into FastAPI)    |

---

## 1. Database Schema

### 1.1 `users`

| Column         | Type         | Constraints                  |
| -------------- | ------------ | ---------------------------- |
| id             | UUID         | PK, default gen_random_uuid  |
| name           | VARCHAR(120) | NOT NULL                     |
| email          | VARCHAR(255) | UNIQUE, NOT NULL             |
| hashed_password| TEXT         | NOT NULL                     |
| phone          | VARCHAR(15)  | NULLABLE                     |
| is_active      | BOOLEAN      | DEFAULT TRUE                 |
| created_at     | TIMESTAMPTZ  | DEFAULT now()                |
| updated_at     | TIMESTAMPTZ  | DEFAULT now(), on-update now |

### 1.2 `addresses`

| Column    | Type         | Constraints                 |
| --------- | ------------ | --------------------------- |
| id        | UUID         | PK                          |
| user_id   | UUID         | FK → users.id, NOT NULL     |
| line1     | VARCHAR(255) | NOT NULL                    |
| line2     | VARCHAR(255) | NULLABLE                    |
| city      | VARCHAR(100) | NOT NULL                    |
| state     | VARCHAR(100) | NOT NULL                    |
| pincode   | VARCHAR(10)  | NOT NULL                    |
| country   | VARCHAR(60)  | DEFAULT 'India'             |
| is_default| BOOLEAN      | DEFAULT FALSE               |

### 1.3 `categories`

| Column    | Type         | Constraints             |
| --------- | ------------ | ----------------------- |
| id        | UUID         | PK                      |
| name      | VARCHAR(100) | UNIQUE, NOT NULL        |
| slug      | VARCHAR(120) | UNIQUE, NOT NULL        |
| created_at| TIMESTAMPTZ  | DEFAULT now()           |

### 1.4 `products`

| Column      | Type           | Constraints                   |
| ----------- | -------------- | ----------------------------- |
| id          | UUID           | PK                            |
| name        | VARCHAR(200)   | NOT NULL                      |
| slug        | VARCHAR(220)   | UNIQUE, NOT NULL              |
| description | TEXT           | NULLABLE                      |
| price       | NUMERIC(10,2)  | NOT NULL, CHECK >= 0          |
| stock       | INTEGER        | NOT NULL, DEFAULT 0, CHECK>=0 |
| category_id | UUID           | FK → categories.id, NULLABLE  |
| image_url   | TEXT           | NULLABLE                      |
| is_active   | BOOLEAN        | DEFAULT TRUE                  |
| created_at  | TIMESTAMPTZ    | DEFAULT now()                 |
| updated_at  | TIMESTAMPTZ    | DEFAULT now()                 |

### 1.5 `carts`

| Column    | Type        | Constraints               |
| --------- | ----------- | ------------------------- |
| id        | UUID        | PK                        |
| user_id   | UUID        | FK → users.id, UNIQUE     |
| created_at| TIMESTAMPTZ | DEFAULT now()             |
| updated_at| TIMESTAMPTZ | DEFAULT now()             |

> One cart per user (UNIQUE on user_id).

### 1.6 `cart_items`

| Column     | Type          | Constraints                              |
| ---------- | ------------- | ---------------------------------------- |
| id         | UUID          | PK                                       |
| cart_id    | UUID          | FK → carts.id, NOT NULL                  |
| product_id | UUID          | FK → products.id, NOT NULL               |
| quantity   | INTEGER       | NOT NULL, DEFAULT 1, CHECK >= 1          |
| created_at | TIMESTAMPTZ   | DEFAULT now()                            |
| —          | —             | UNIQUE(cart_id, product_id)              |

### 1.7 `orders`

| Column          | Type           | Constraints                          |
| --------------- | -------------- | ------------------------------------ |
| id              | UUID           | PK                                   |
| user_id         | UUID           | FK → users.id, NOT NULL              |
| address_id      | UUID           | FK → addresses.id, NOT NULL          |
| status          | VARCHAR(30)    | NOT NULL, DEFAULT 'pending'          |
| total_amount    | NUMERIC(12,2)  | NOT NULL                             |
| razorpay_order_id | VARCHAR(100) | NULLABLE                             |
| created_at      | TIMESTAMPTZ    | DEFAULT now()                        |
| updated_at      | TIMESTAMPTZ    | DEFAULT now()                        |

> `status` enum values: `pending`, `confirmed`, `shipped`, `delivered`, `cancelled`

### 1.8 `order_items`

| Column     | Type          | Constraints                     |
| ---------- | ------------- | ------------------------------- |
| id         | UUID          | PK                              |
| order_id   | UUID          | FK → orders.id, NOT NULL        |
| product_id | UUID          | FK → products.id, NOT NULL      |
| quantity   | INTEGER       | NOT NULL, CHECK >= 1            |
| unit_price | NUMERIC(10,2) | NOT NULL                        |

### 1.9 `payments`

| Column               | Type          | Constraints                   |
| -------------------- | ------------- | ----------------------------- |
| id                   | UUID          | PK                            |
| order_id             | UUID          | FK → orders.id, UNIQUE        |
| razorpay_payment_id  | VARCHAR(100)  | NULLABLE                      |
| razorpay_order_id    | VARCHAR(100)  | NOT NULL                      |
| razorpay_signature   | VARCHAR(255)  | NULLABLE                      |
| amount               | NUMERIC(12,2) | NOT NULL                      |
| currency             | VARCHAR(10)   | DEFAULT 'INR'                 |
| status               | VARCHAR(30)   | DEFAULT 'created'             |
| created_at           | TIMESTAMPTZ   | DEFAULT now()                 |
| updated_at           | TIMESTAMPTZ   | DEFAULT now()                 |

> `status` enum values: `created`, `authorized`, `captured`, `failed`, `refunded`

### ER Relationships (summary)

```
users  1──*  addresses
users  1──1  carts
carts  1──*  cart_items
products 1──* cart_items
categories 1──* products
users  1──*  orders
orders 1──*  order_items
products 1──* order_items
orders 1──1  payments
```

---

## 2. Project File Structure (SOLID Principles)

```
e-commerce-website-backend/
├── pyproject.toml              # uv / project metadata & dependencies
├── uv.lock                     # auto-generated lock file
├── alembic.ini                 # alembic config
├── alembic/                    # migration scripts
│   ├── env.py
│   └── versions/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app factory, lifespan, middleware
│   │
│   ├── core/                   # Cross-cutting concerns (Single Responsibility)
│   │   ├── __init__.py
│   │   ├── config.py           # Settings via pydantic-settings (env vars)
│   │   ├── database.py         # Async engine, session factory
│   │   ├── security.py         # JWT creation / verification, password hashing
│   │   └── dependencies.py     # Reusable FastAPI Depends (get_db, get_current_user)
│   │
│   ├── models/                 # SQLAlchemy ORM models (one file per domain entity)
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── address.py
│   │   ├── category.py
│   │   ├── product.py
│   │   ├── cart.py
│   │   ├── cart_item.py
│   │   ├── order.py
│   │   ├── order_item.py
│   │   └── payment.py
│   │
│   ├── schemas/                # Pydantic request/response schemas
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── address.py
│   │   ├── category.py
│   │   ├── product.py
│   │   ├── cart.py
│   │   ├── order.py
│   │   └── payment.py
│   │
│   ├── services/               # Business logic (Open/Closed, Single Responsibility)
│   │   ├── __init__.py
│   │   ├── user.py             # Registration, profile
│   │   ├── auth.py             # Login, token refresh
│   │   ├── product.py          # List, search, detail
│   │   ├── category.py         # CRUD categories
│   │   ├── cart.py             # Add/remove/update cart items
│   │   ├── order.py            # Place order, order history, status
│   │   └── payment.py          # Razorpay order creation, verification
│   │
│   ├── apis/                   # Route handlers / controllers
│   │   ├── __init__.py
│   │   ├── router.py           # Aggregates all sub-routers
│   │   ├── auth.py             # POST /register, /login, /refresh
│   │   ├── user.py             # GET/PUT /me, address CRUD
│   │   ├── product.py          # GET /products, /products/{slug}
│   │   ├── category.py         # GET /categories
│   │   ├── cart.py             # GET/POST/PUT/DELETE /cart
│   │   ├── order.py            # POST /orders, GET /orders, GET /orders/{id}
│   │   └── payment.py          # POST /payments/create, /payments/verify
│   │
│   └── utils/                  # Pure helper functions (no business logic)
│       ├── __init__.py
│       ├── slug.py             # Slug generation helpers
│       ├── pagination.py       # Pagination query params & response wrapper
│       └── razorpay_client.py  # Razorpay SDK client singleton
│
└── tests/                      # Mirrors app/ structure
    ├── conftest.py
    ├── test_auth.py
    ├── test_product.py
    ├── test_cart.py
    ├── test_order.py
    └── test_payment.py
```

### How SOLID is applied

| Principle                 | How it's applied                                                                                             |
| ------------------------- | ------------------------------------------------------------------------------------------------------------ |
| **S — Single Responsibility** | Each file has one job: `services/cart.py` only holds cart business logic; `apis/cart.py` only routes.      |
| **O — Open/Closed**          | Services accept DB session via DI; new behaviour is added by writing new service methods, not modifying old ones. |
| **L — Liskov Substitution**  | Pydantic schemas use inheritance (`ProductBase → ProductCreate → ProductRead`) keeping contracts stable.  |
| **I — Interface Segregation** | Schemas expose only what the client needs (e.g., `UserRead` hides `hashed_password`).                    |
| **D — Dependency Inversion**  | Routes depend on service abstractions injected via FastAPI `Depends`, not on concrete implementations.    |

---

## 3. API Endpoints

### 3.1 Auth

| Method | Path               | Description           | Auth  |
| ------ | ------------------ | --------------------- | ----- |
| POST   | `/auth/register`   | Register new user     | No    |
| POST   | `/auth/login`      | Get JWT tokens        | No    |
| POST   | `/auth/refresh`    | Refresh access token  | Yes   |

### 3.2 User / Address

| Method | Path                    | Description              | Auth  |
| ------ | ----------------------- | ------------------------ | ----- |
| GET    | `/users/me`             | Get current user profile | Yes   |
| PUT    | `/users/me`             | Update profile           | Yes   |
| POST   | `/users/me/addresses`   | Add address              | Yes   |
| GET    | `/users/me/addresses`   | List addresses           | Yes   |
| PUT    | `/users/me/addresses/{id}` | Update address        | Yes   |
| DELETE | `/users/me/addresses/{id}` | Delete address        | Yes   |

### 3.3 Products & Categories

| Method | Path                    | Description                     | Auth  |
| ------ | ----------------------- | ------------------------------- | ----- |
| GET    | `/categories`           | List all categories             | No    |
| GET    | `/products`             | List products (filter, paginate)| No    |
| GET    | `/products/{slug}`      | Product detail                  | No    |

### 3.4 Cart

| Method | Path              | Description                    | Auth  |
| ------ | ----------------- | ------------------------------ | ----- |
| GET    | `/cart`           | Get current user's cart        | Yes   |
| POST   | `/cart/items`     | Add item to cart               | Yes   |
| PUT    | `/cart/items/{id}`| Update item quantity           | Yes   |
| DELETE | `/cart/items/{id}`| Remove item from cart          | Yes   |
| DELETE | `/cart`           | Clear entire cart              | Yes   |

### 3.5 Orders

| Method | Path              | Description                    | Auth  |
| ------ | ----------------- | ------------------------------ | ----- |
| POST   | `/orders`         | Place order from cart          | Yes   |
| GET    | `/orders`         | List user's orders             | Yes   |
| GET    | `/orders/{id}`    | Order detail with items        | Yes   |

### 3.6 Payments (Razorpay)

| Method | Path                  | Description                             | Auth  |
| ------ | --------------------- | --------------------------------------- | ----- |
| POST   | `/payments/create`    | Create Razorpay order for a given order | Yes   |
| POST   | `/payments/verify`    | Verify Razorpay signature & capture     | Yes   |

---

## 4. Razorpay Integration Flow

```
Client                    Backend                         Razorpay
  │                          │                                │
  ├── POST /orders ─────────►│  create order in DB            │
  │                          │                                │
  ├── POST /payments/create ►│  razorpay.order.create() ─────►│
  │◄─── razorpay_order_id ──│◄─── order object ──────────────│
  │                          │                                │
  │  (client opens Razorpay  │                                │
  │   checkout with order_id)│                                │
  │                          │                                │
  ├── POST /payments/verify ►│  verify_signature()            │
  │                          │  update payment + order status │
  │◄─── success/failure ────│                                │
```

---

## 5. Environment Variables (`.env`)

```env
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/ecommerce
SECRET_KEY=<random-256-bit-hex>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=10080

RAZORPAY_KEY_ID=rzp_test_xxxxx
RAZORPAY_KEY_SECRET=xxxxxxxxxx
```

---

## 6. Dependencies (`pyproject.toml` — managed by `uv`)

```toml
[project]
name = "ecommerce-backend"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "fastapi",
    "uvicorn[standard]",
    "sqlalchemy[asyncio]",
    "asyncpg",
    "alembic",
    "pydantic-settings",
    "python-jose[cryptography]",
    "passlib[bcrypt]",
    "razorpay",
    "python-multipart",
]

[project.optional-dependencies]
dev = [
    "pytest",
    "pytest-asyncio",
    "httpx",
    "ruff",
]
```

---

## 7. Implementation Steps (Ordered)

### Phase 1 — Foundation

- [ ] Initialise project with `uv init`, add dependencies
- [ ] Set up `app/core/config.py` (pydantic-settings)
- [ ] Set up `app/core/database.py` (async engine + session)
- [ ] Set up `app/core/security.py` (JWT + password hashing)
- [ ] Set up `app/core/dependencies.py` (get_db, get_current_user)
- [ ] Create all SQLAlchemy models in `app/models/`
- [ ] Configure Alembic and generate initial migration
- [ ] Run migration against PostgreSQL

### Phase 2 — Auth & Users

- [ ] `app/schemas/user.py` — UserCreate, UserRead, UserUpdate, Token
- [ ] `app/services/auth.py` — register, authenticate, create_tokens
- [ ] `app/services/user.py` — get_profile, update_profile
- [ ] `app/apis/auth.py` — /register, /login, /refresh
- [ ] `app/apis/user.py` — /me, address CRUD
- [ ] Test auth flow end-to-end

### Phase 3 — Products & Categories

- [ ] `app/schemas/product.py`, `app/schemas/category.py`
- [ ] `app/services/product.py` — list, filter, detail
- [ ] `app/services/category.py` — list
- [ ] `app/apis/product.py`, `app/apis/category.py`
- [ ] `app/utils/slug.py`, `app/utils/pagination.py`

### Phase 4 — Cart

- [ ] `app/schemas/cart.py`
- [ ] `app/services/cart.py` — add, remove, update quantity, clear, get
- [ ] `app/apis/cart.py`

### Phase 5 — Orders & Payment

- [ ] `app/schemas/order.py`, `app/schemas/payment.py`
- [ ] `app/utils/razorpay_client.py` — Razorpay SDK client
- [ ] `app/services/order.py` — place_order (cart → order, stock deduction)
- [ ] `app/services/payment.py` — create_razorpay_order, verify_payment
- [ ] `app/apis/order.py`, `app/apis/payment.py`
- [ ] Test full checkout + payment flow

### Phase 6 — Polish

- [ ] Wire all routers in `app/apis/router.py` and mount in `app/main.py`
- [ ] Add CORS middleware
- [ ] Write tests (`tests/`)
- [ ] Lint with ruff, fix issues
- [ ] Write a README with setup instructions
```

The plan is ready at `plan.md`. Here's a summary of what it covers:

1. **Database Schema** — 9 tables (`users`, `addresses`, `categories`, `products`, `carts`, `cart_items`, `orders`, `order_items`, `payments`) with full column definitions, types, constraints, and ER relationships.

2. **File Structure** — SOLID-aligned layout with separate folders for `core/` (config, db, security, DI), `models/` (one ORM model per file), `schemas/` (Pydantic), `services/` (business logic), `apis/` (route handlers), and `utils/` (helpers like pagination, slug generation, Razorpay client).

3. **API Endpoints** — 19 endpoints across Auth, User/Address, Products, Categories, Cart, Orders, and Payments.

4. **Razorpay Integration Flow** — Sequence diagram showing the 3-step flow (create order → open checkout → verify signature).

5. **Dependencies & Environment** — `pyproject.toml` spec for `uv`, and required `.env` variables.

6. **Implementation Phases** — 6 ordered phases from foundation setup through final polish, each with concrete checkboxes.