# Restaurant Management System

## Architecture

```
React SPA (Vite)  ─── ports 5173
     │
     │  /api/*  proxy
     ▼
JWT Auth  ─── /api/token/  /api/token/refresh/
     │
     ▼
┌──────────────────────────┐
│         API              │
│  ┌────────────────────┐  │
│  │ Branches           │  │
│  │ Tables             │  │
│  │ Menu               │  │
│  │ Reservations       │  │
│  │ Orders             │  │
│  │ Billing            │  │
│  │ Kitchen            │  │
│  │ Reports            │  │
│  │ Dashboard          │  │
│  │ Notifications      │  │
│  │ Audit Logs         │  │
│  │ Inventory          │  │
│  └────────────────────┘  │
└──────────────────────────┘
     │
     ▼
  PostgreSQL
```

---

## Completed Features

| # | Feature | Status |
|---|---------|--------|
| 1 | Django project + Docker + PostgreSQL |
| 2 | Data models (all apps) |
| 3 | Django admin registration |
| 4 | REST API (DRF) | 
| 5 | JWT authentication |
| 6 | Role-based permissions (Manager, Waiter, Chef, Receptionist) |
| 7 | Branch isolation (all queries filtered by employee branch) |
| 8 | Reservation CRUD + Check-In + Cancel |
| 9 | Available tables by date/time |
| 10 | Order workflow (Pending -> Preparing -> Served -> Completed) |
| 11 | Billing + Payments |
| 12 | Kitchen Dashboard |
| 13 | Manager Dashboard |
| 14 | Manager Reports (Daily / Weekly / Monthly / Yearly) |
| 15 | Sales Analytics (Top Items, Peak Hours, Most Reserved Tables) |
| 16 | Reservation Reminder Notifications (model + Celery task) |
| 17 | Celery + Redis (broker, worker, beat) |
| 18 | Audit Logs (automatic tracking of key actions) |
| 19 | Inventory Management (stock tracking, auto-reduction, suppliers) |
| 20 | Low Stock Alerts & Daily Consumption Reports |
| 21 | Supplier Order Management |
| 22 | Frontend (React + Vite + Tailwind CSS) |
| 23 | Login page with JWT auth |
| 24 | Dashboard, Reservations, Orders pages |
| 25 | Kitchen Dashboard, Billing, Reports pages |
| 26 | Admin Panel (inventory, suppliers, audit logs) |

---

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/token/` | Obtain JWT token |
| POST | `/api/token/refresh/` | Refresh JWT token |

### Branches
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/branches/` | Authenticated | List employee's branch |

### Tables
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/tables/` | Authenticated | List branch tables |
| GET | `/api/tables/available/?reservation_time=` | Authenticated | Available tables |

### Reservations
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/reservations/` | Receptionist | List branch reservations |
| POST | `/api/reservations/` | Receptionist | Create reservation |
| POST | `/api/reservations/<pk>/checkin/` | Receptionist | Check-in customer |
| POST | `/api/reservations/<pk>/cancel/` | Receptionist | Cancel reservation |

### Orders
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/orders/` | Authenticated | List branch orders |
| POST | `/api/orders/` | Authenticated | Create order |
| PATCH | `/api/orders/<pk>/status/` | Waiter | Update order status |

### Kitchen
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/kitchen/orders/` | Chef | List pending/preparing orders |
| PATCH | `/api/kitchen/orders/<pk>/status/` | Chef | Update order status (pending→preparing→served) |

### Menu
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/meals/` | Authenticated | List branch meals |
| POST | `/api/meals/` | Authenticated | Create meal |
| GET | `/api/meal-items/` | Authenticated | List meal items |
| POST | `/api/meal-items/` | Authenticated | Create meal item |

### Billing
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/bills/` | Authenticated | List branch bills |
| POST | `/api/payments/` | Authenticated | Create payment |

### Reports
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/reports/daily/` | Manager | Today's stats (revenue, avg order, payment methods) |
| GET | `/api/reports/weekly/` | Manager | This week's stats (Mon–Sun) |
| GET | `/api/reports/monthly/` | Manager | This month's stats |
| GET | `/api/reports/yearly/` | Manager | This year's stats |
| GET | `/api/reports/top-items/?start=&end=&limit=` | Manager | Top selling menu items |
| GET | `/api/reports/peak-hours/?start=&end=` | Manager | Orders grouped by hour |
| GET | `/api/reports/most-reserved-tables/?start=&end=` | Manager | Tables ranked by reservations |

### Dashboard
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/dashboard/` | Authenticated | Branch dashboard (daily/weekly/monthly revenue, top items, peak hours, most reserved tables) |

### Notifications
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/notifications/` | Authenticated | List unsent notifications |

### Audit Logs
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/audit-logs/?action=&resource_type=` | Manager | Tracked actions (CREATE/UPDATE/DELETE) |

### Inventory
| Method | Endpoint | Permissions | Description |
|--------|----------|-------------|-------------|
| GET | `/api/inventory/items/` | Authenticated | List stock items (`?low_stock=true` to filter) |
| POST | `/api/inventory/items/` | Authenticated | Create inventory item |
| GET | `/api/inventory/items/<pk>/` | Authenticated | Item detail |
| PUT/PATCH | `/api/inventory/items/<pk>/` | Authenticated | Update inventory item |
| DELETE | `/api/inventory/items/<pk>/` | Authenticated | Delete inventory item |
| GET | `/api/inventory/items/low-stock/` | Authenticated | Low stock alerts (items below threshold) |
| GET | `/api/inventory/recipes/` | Authenticated | List menu item recipes |
| POST | `/api/inventory/recipes/` | Authenticated | Link menu item to ingredient |
| DELETE | `/api/inventory/recipes/<pk>/` | Authenticated | Remove recipe link |
| GET | `/api/inventory/transactions/` | Authenticated | Stock movement log (filterable) |
| POST | `/api/inventory/transactions/create/` | Authenticated | Manual stock adjustment |
| GET/POST | `/api/inventory/suppliers/` | Authenticated | List/create suppliers |
| GET/PUT/DELETE | `/api/inventory/suppliers/<pk>/` | Authenticated | Supplier detail/update/delete |
| GET/POST | `/api/inventory/supplier-orders/` | Authenticated | List/create supplier orders |
| GET | `/api/inventory/supplier-orders/<pk>/` | Authenticated | Order detail with items |
| POST | `/api/inventory/supplier-orders/<pk>/receive/` | Authenticated | Mark order received (auto-adds stock) |
| GET | `/api/inventory/consumption/daily/?start=&end=` | Authenticated | Daily consumption report |

---

## Branch Isolation

Every query is scoped to `request.user.employee.branch`. Employees only see data from their own branch:

```
Phnom Penh Waiter
       │
       ▼
  Orders from Phnom Penh tables only
  Tables from Phnom Penh branch only
  Reservations from Phnom Penh tables only

Siem Reap / Battambang → Not visible
```

---

## Role-Based Permissions

| Role | Permissions |
|------|-------------|
| **Manager** | Reports, Dashboard, Audit Logs, all admin |
| **Receptionist** | Reservations (create, check-in, cancel) |
| **Waiter** | Orders (create, update status) |
| **Chef** | Kitchen orders (view, update preparing/served) |
| **All roles** | Inventory items, recipes, transactions, suppliers, consumption reports |

---

## Data Model

```
Branch
├── Employee (belongs to Branch)
├── Table (belongs to Branch)
│   └── TableSeat
├── Menu (belongs to Branch)
│   └── MenuSection
│       └── MenuItem

Reservation
├── Customer
├── Table → Branch

Order
├── Table → Branch
├── Waiter (Employee)
├── Meal
│   ├── Seat
│   └── MealItem → MenuItem

Bill
├── Order → Table → Branch
├── BillItem → MenuItem
└── Payment

Notification
├── customer_name
├── message
└── sent (bool)

AuditLog
├── actor (Employee)
├── branch
├── action (CREATE / UPDATE / DELETE)
├── resource_type (Order, Reservation, Payment, Employee)
├── resource_id
├── description
└── details (JSON)

InventoryItem
├── branch
├── name, unit, quantity_on_hand
├── low_stock_threshold
└── MenuItemRecipe ──→ MenuItem (links item to ingredients)

InventoryTransaction
├── inventory_item
├── transaction_type (IN / OUT)
├── quantity
├── reference_type (purchase / consumption / adjustment)
└── created_by (Employee)

Supplier
├── branch
├── name, contact, phone, email
└── SupplierOrder
    ├── supplier
    ├── status (pending / ordered / received / cancelled)
    └── SupplierOrderItem → InventoryItem
```

---

## Running the Project

### Backend (Local / SQLite without Docker)

When `POSTGRES_HOST` is not set (or `USE_SQLITE=true` / `DB_ENGINE=sqlite`), Django automatically uses a local SQLite database (`backend/db.sqlite3`), and `manage.py test` runs against an in-memory SQLite database.

```bash
cd backend

# 1. Create and activate a virtual environment (first time only to create)
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux:        source .venv/bin/activate

# 2. Install Python dependencies (first time only)
pip install -r requirements.txt

# 3. Apply migrations and seed demo data
python manage.py migrate
python manage.py seed_demo

# 4. (Optional) Create a superuser for Django Admin (http://127.0.0.1:8000/admin/)
python manage.py createsuperuser
python manage.py seed_demo --attach-superusers

# 5. (Optional) Run the automated test suite or manual reminders
python manage.py test --verbosity=2
python manage.py send_reminders

# 6. Start the local Django server
python manage.py runserver 127.0.0.1:8000
```

- **Django Admin:** open `http://127.0.0.1:8000/admin/` and log in with your superuser account.
- **Stop & exit:** press `Ctrl + C` to stop `runserver`, then run `deactivate` to leave the virtual environment.
- **Reset local DB:** stop the server, delete `backend/db.sqlite3`, and re-run `python manage.py migrate` and `python manage.py seed_demo`.

### Backend (Docker)

```bash
# Start all services
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Create a superuser
docker-compose exec web python manage.py createsuperuser

# Manually run reminders (if Celery isn't running)
docker-compose exec web python manage.py send_reminders

# Create demo tables, menu, inventory and role users (safe to run again)
docker-compose exec web python manage.py seed_demo

# Fix an existing login that has no Employee profile
# (this is what causes "User has no employee" 500 errors)
docker-compose exec web python manage.py link_employee admin --branch "Angkor Bory" --role manager
```

### Demo accounts created by `seed_demo`

| Username | Role | Password |
|----------|------|----------|
| `demo_manager` | Manager | `demo1234` |
| `demo_waiter` | Waiter | `demo1234` |
| `demo_chef` | Chef | `demo1234` |
| `demo_receptionist` | Receptionist | `demo1234` |

`seed_demo --attach-superusers` also links every superuser without an Employee profile to the seeded branch as manager. Run it if a superuser cannot use the API.

### Health check

`GET /health` and `GET /health/` return:

```json
{"status": "ok", "database": "ok"}
```

No authentication is required, so Docker/uptime monitors can poll it.

### Frontend (React + Vite)

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server (proxies /api to localhost:8000)
npm run dev
```

The frontend runs on `http://localhost:5173` and proxies all `/api/*` requests to the Django backend on `127.0.0.1:8000` (IPv4, to avoid `ECONNREFUSED ::1:8000`).

---

## Ports & Troubleshooting

| Service | Default URL | Change with |
|---------|-------------|-------------|
| React (Vite dev) | http://localhost:5173 | `VITE_PORT` in `frontend/.env` |
| React (preview) | http://localhost:4173 | `VITE_PREVIEW_PORT` in `frontend/.env` |
| Django API | http://localhost:8000 | `DJANGO_PORT` in `.env` |
| PostgreSQL | localhost:5432 | `DB_PORT` in `.env` |
| Redis | localhost:6379 | `REDIS_PORT` in `.env` |
| pgAdmin | http://localhost:5050 | `PGADMIN_PORT` in `.env` |

### `port is already allocated` / `EADDRINUSE`

Another service (often another Docker project) is using the port. Either stop it:

```bash
docker ps
docker stop <container-name>
```

or move this project to a free port:

```bash
# root .env
DJANGO_PORT=8001
DB_PORT=5433
REDIS_PORT=6380
PGADMIN_PORT=5051

# frontend/.env (must match DJANGO_PORT)
VITE_API_PROXY_TARGET=http://127.0.0.1:8001
```

Then restart:

```bash
docker compose up -d
cd frontend && npm run dev
```

### `http://127.0.0.1:5173` does not open

Vite used to bind only to IPv6 `[::1]`. `vite.config.js` now sets `host: true`, so both `localhost` and `127.0.0.1` work. If port 5173 is taken, Vite automatically picks the next free port — check the terminal for the actual URL.

### Check what is using a port (Windows)

```powershell
netstat -ano | findstr :8000
tasklist /FI "PID eq <PID>"
```

---

## Understanding the web logs

These are normal and are not crashes:

| Log line | Meaning |
|----------|---------|
| `401 Unauthorized` | No/expired JWT token. Log in again. |
| `403 Forbidden` | The user's role cannot access that endpoint (e.g. waiter opening manager reports). |
| `404 /health` | Only happens on older builds. `/health` now returns `200`. |
| `500 ... User has no employee` | **Fixed.** An account had no `Employee` row. It now returns a clear `403` instead of `500`, and the account can be linked with `link_employee`. |

If you already had a token before your Employee profile was created, **log out and log in again** — the role and branch are stored inside the JWT, so an old token still says `employee: null`.

---

## Frontend Pages

| Page | Route | Description |
|------|-------|-------------|
| **Login** | `/login` | JWT authentication form |
| **Dashboard** | `/dashboard` | Revenue cards (total/daily/weekly/monthly), top items, peak hours, most reserved tables |
| **Reservations** | `/reservations` | Table of reservations with create, check-in, cancel actions |
| **Orders** | `/orders` | Table of orders with inline status change dropdown |
| **Kitchen Dashboard** | `/kitchen` | Pending/preparing order cards with Start Preparing / Mark Served buttons |
| **Billing** | `/billing` | Bills table with pay modal (cash/card/check) |
| **Reports** | `/reports` | On-demand reports: daily/weekly/monthly/yearly stats, top items, peak hours, most reserved tables |
| **Admin Panel** | `/admin` | Tabbed interface: Inventory items (with low stock indicator), Suppliers, Audit Logs |

### Frontend Project Structure

```
frontend/
├── src/
│   ├── api/axios.js           # Axios instance + JWT interceptor
│   ├── context/AuthContext.jsx # Auth state (login, logout, token refresh)
│   ├── components/
│   │   ├── Layout.jsx          # Sidebar + main content outlet
│   │   ├── Sidebar.jsx         # Navigation sidebar with role info
│   │   └── ProtectedRoute.jsx  # Auth guard (redirects to /login)
│   ├── pages/
│   │   ├── Login.jsx
│   │   ├── Dashboard.jsx
│   │   ├── Reservations.jsx
│   │   ├── Orders.jsx
│   │   ├── KitchenDashboard.jsx
│   │   ├── Billing.jsx
│   │   ├── Reports.jsx
│   │   └── AdminPanel.jsx
│   ├── App.jsx                 # Route definitions
│   ├── main.jsx                # Entry point
│   └── index.css               # Tailwind imports
├── index.html
├── vite.config.js              # Vite + React + Tailwind + proxy
└── package.json
```

## Next Goals

- [ ] Email/SMS integration for reservation reminders
- [ ] Real-time order updates (WebSockets)
- [ ] Table layout management (drag & drop)
- [ ] Multi-language support
- [ ] Mobile app (React Native)
- [ ] Form validation & error handling polish
- [ ] Pagination on list pages
- [ ] Dark mode toggle