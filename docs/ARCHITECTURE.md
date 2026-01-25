# Workshop Manager - Architecture & Construction Plan

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              LOAD BALANCER (Nginx)                         │
└─────────────────────────────────────────────────────────────────────────────┘
                │                    │                    │
                ▼                    ▼                    ▼
┌──────────────────────┐ ┌──────────────────────┐ ┌──────────────────────────┐
│   FRONTEND (React)   │ │  MOBILE (React Native)│ │   CUSTOMER PORTAL        │
│   - Admin Dashboard  │ │  - Technician App     │ │   - Booking              │
│   - All Roles UI     │ │  - Manager App        │ │   - Job Tracking         │
│   Port: 3000         │ │  - Customer App       │ │   - Payments             │
└──────────────────────┘ └──────────────────────┘ └──────────────────────────┘
                │                    │                    │
                └────────────────────┼────────────────────┘
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         API GATEWAY (Django REST)                          │
│                              Port: 8000                                     │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
        ┌────────────────────────────┼────────────────────────────┐
        ▼                            ▼                            ▼
┌───────────────┐          ┌─────────────────┐          ┌─────────────────┐
│  AUTH SERVICE │          │  CORE SERVICES  │          │ EXTERNAL APIS   │
│  - JWT Tokens │          │  - Tenants      │          │ - Stripe        │
│  - OAuth2     │          │  - Workshop Ops │          │ - Twilio/WA     │
│  - Permissions│          │  - Inventory    │          │ - VIN Decoder   │
└───────────────┘          │  - Accounting   │          │ - Push (FCM)    │
                           │  - HR           │          └─────────────────┘
                           │  - CRM          │
                           │  - Reports      │
                           └─────────────────┘
                                     │
        ┌────────────────────────────┼────────────────────────────┐
        ▼                            ▼                            ▼
┌───────────────┐          ┌─────────────────┐          ┌─────────────────┐
│  MASTER DB    │          │  TENANT DBs     │          │  REDIS          │
│  PostgreSQL   │          │  PostgreSQL     │          │  - Caching      │
│  - Tenants    │          │  - Workshop A   │          │  - Sessions     │
│  - Plans      │          │  - Workshop B   │          │  - Celery Broker│
│  - Billing    │          │  - Workshop N   │          └─────────────────┘
└───────────────┘          └─────────────────┘
                                     │
                                     ▼
                           ┌─────────────────┐
                           │  CELERY WORKERS │
                           │  - Backups      │
                           │  - Notifications│
                           │  - Reports Gen  │
                           │  - Scheduled    │
                           └─────────────────┘
                                     │
                                     ▼
                           ┌─────────────────┐
                           │  FILE STORAGE   │
                           │  MinIO (S3)     │
                           │  - Documents    │
                           │  - Photos       │
                           │  - Backups      │
                           └─────────────────┘
```

---

## 📦 Tech Stack Confirmed

| Layer | Technology |
|-------|------------|
| **Backend** | Django 5.x + Django REST Framework |
| **Frontend** | React 18 + TypeScript + TailwindCSS |
| **Mobile** | React Native + Expo |
| **Database** | PostgreSQL 16 (multi-tenant, one DB per workshop) |
| **Cache/Queue** | Redis 7 |
| **Task Queue** | Celery |
| **File Storage** | MinIO (S3-compatible, local) → AWS S3 later |
| **Containerization** | Docker + Docker Compose |
| **API Docs** | OpenAPI/Swagger |
| **Auth** | JWT + OAuth2 (Google) |
| **i18n** | django-modeltranslation + react-i18next |
| **RTL** | TailwindCSS RTL plugin |

---

## 🗄️ Database Architecture (Multi-Tenant)

```
MASTER DATABASE (workshop_master)
├── tenants              # Workshop registrations
├── subscription_plans   # Basic, Premium, Ultimate
├── tenant_billing       # Stripe subscriptions
├── feature_flags        # Per-plan features
└── system_config        # Global settings

TENANT DATABASE (workshop_{tenant_id})
├── CORE
│   ├── users, roles, permissions
│   ├── customers
│   ├── vehicles
│   └── audit_logs
├── OPERATIONS
│   ├── job_cards
│   ├── quotes, quote_items
│   ├── inspections
│   ├── job_assignments
│   ├── job_timeline (Gantt)
│   └── quality_checks
├── INVENTORY
│   ├── parts, categories
│   ├── warehouses (Ultimate)
│   ├── stock_movements
│   ├── suppliers
│   └── purchase_orders
├── FINANCE
│   ├── invoices, payments
│   ├── chart_of_accounts
│   ├── journal_entries
│   ├── tax_rates
│   └── financial_reports
├── HR
│   ├── employees
│   ├── attendance
│   ├── payroll
│   ├── leave_requests
│   └── contracts
├── CRM
│   ├── contacts
│   ├── follow_ups
│   ├── appointments
│   └── notes
└── CONFIG
    ├── workshop_settings
    ├── branding (white-label)
    ├── pricing_rules
    └── notification_templates
```

---

## 👥 User Roles & Permissions Matrix

| Module | Owner | Manager | Advisor | Engineer | Tech | Account | HR | QC | Customer |
|--------|:-----:|:-------:|:-------:|:--------:|:----:|:-------:|:--:|:--:|:--------:|
| Dashboard | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Customers | ✅ | ✅ | ✅ | 👁️ | ❌ | 👁️ | ❌ | ❌ | 👁️* |
| Vehicles | ✅ | ✅ | ✅ | ✅ | 👁️ | ❌ | ❌ | ✅ | 👁️* |
| Job Cards | ✅ | ✅ | ✅ | ✅ | ✅* | ❌ | ❌ | ✅ | 👁️* |
| Quotes | ✅ | ✅ | ✅ | 👁️ | ❌ | 👁️ | ❌ | ❌ | ✅* |
| Inventory | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Invoices | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ | ❌ | ✅* |
| Accounting | ✅ | 👁️ | ❌ | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ |
| HR | ✅ | 👁️ | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ❌ |
| Reports | ✅ | ✅ | 👁️ | 👁️ | ❌ | ✅ | 👁️ | 👁️ | ❌ |
| Settings | ✅ | ✅* | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |

*Limited scope (own data only)

---

## 🚀 Construction Phases

### **PHASE 1: Foundation (Weeks 1-3)**
```
├── Docker environment setup
├── Django project structure
├── Multi-tenant database routing
├── Master database models (tenants, plans)
├── Authentication (JWT + Google OAuth)
├── Base API structure
├── React project setup with routing
└── Basic UI components library
```

### **PHASE 2: Core Operations (Weeks 4-7)**
```
├── Customer management (CRUD)
├── Vehicle management + history
├── VIN decoder integration
├── Job card workflow
├── Pre-inspection checklist
├── Quote creation + approval flow
├── Job assignment to technicians
├── Basic Gantt timeline view
└── Quality control checklist
```

### **PHASE 3: Inventory & Parts (Weeks 8-9)**
```
├── Parts catalog
├── Stock management
├── Parts issuance to jobs
├── Cost & selling price tracking
├── Low stock alerts
└── Supplier management
```

### **PHASE 4: Finance (Weeks 10-12)**
```
├── Invoice generation
├── Stripe payment integration
├── Chart of accounts
├── Journal entries
├── VAT/Tax handling (ME focus)
├── P&L, Balance Sheet
├── Payment tracking
└── Financial reports
```

### **PHASE 5: HR Module (Weeks 13-14)**
```
├── Employee management
├── Attendance tracking
├── Leave management
├── Payroll processing
├── Contracts & documents
└── Performance metrics
```

### **PHASE 6: Notifications & CRM (Weeks 15-16)**
```
├── Twilio WhatsApp integration
├── Push notifications (FCM)
├── Email notifications
├── CRM basic (contacts, follow-ups)
├── Appointment booking
└── Customer reminders
```

### **PHASE 7: Mobile App (Weeks 17-19)**
```
├── React Native setup
├── Technician app (job list, time tracking)
├── Manager app (approvals, overview)
├── Customer app (booking, tracking, payments)
└── Push notification handling
```

### **PHASE 8: Customer Portal (Weeks 20-21)**
```
├── Self-service booking
├── Quote approval online
├── Job status tracking
├── Service history
├── Online payment
└── Document downloads
```

### **PHASE 9: Advanced Features (Weeks 22-24)**
```
├── Full Arabic RTL support
├── White-label branding
├── Advanced reports & analytics
├── Automated backups
├── Audit trail UI
├── GDPR tools (export/delete)
├── Multi-warehouse (Ultimate)
└── Advanced CRM features
```

### **PHASE 10: SaaS & Launch (Weeks 25-26)**
```
├── Subscription management
├── Self-service tenant onboarding
├── Feature flags per plan
├── Customer support portal
├── Documentation
└── Production deployment prep
```

---

## 📁 Project Structure

```
workshop-manager/
├── docker-compose.yml
├── docker-compose.dev.yml
├── .env.example
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── manage.py
│   ├── config/
│   │   ├── settings/
│   │   │   ├── base.py
│   │   │   ├── development.py
│   │   │   └── production.py
│   │   ├── urls.py
│   │   └── celery.py
│   ├── apps/
│   │   ├── tenants/          # Multi-tenancy
│   │   ├── authentication/   # JWT, OAuth
│   │   ├── users/            # Roles, permissions
│   │   ├── customers/        # CRM basics
│   │   ├── vehicles/         # Vehicle management
│   │   ├── operations/       # Jobs, quotes, QC
│   │   ├── inventory/        # Parts, stock
│   │   ├── finance/          # Accounting, invoices
│   │   ├── hr/               # HR module
│   │   ├── notifications/    # WA, Push, Email
│   │   ├── reports/          # Report generation
│   │   └── integrations/     # Stripe, Twilio, VIN
│   └── core/
│       ├── middleware/
│       ├── permissions/
│       ├── utils/
│       └── audit/
│
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── store/
│   │   ├── i18n/
│   │   └── utils/
│   └── public/
│
├── mobile/
│   ├── package.json
│   ├── app/
│   ├── components/
│   └── services/
│
├── nginx/
│   └── nginx.conf
│
└── scripts/
    ├── backup.sh
    └── init-tenant.sh
```

---

## ✅ Decisions Summary

| Aspect | Decision |
|--------|----------|
| Multi-tenant | ✅ One PostgreSQL DB per tenant |
| Payments | ✅ Stripe (expandable later) |
| Accounting | ✅ Built-in full module |
| Storage | ✅ MinIO (local) → S3 (AWS later) |
| WhatsApp | ✅ Twilio |
| VIN | ✅ NHTSA (free) + CarMD option |
| Notifications | ✅ Push (FCM) + WhatsApp + Email |
| HR | ✅ Full (payroll, leave, contracts) |
| CRM | ✅ Basic first, expand later |
| i18n | ✅ English primary + Arabic RTL |
| Auth | ✅ Email/Password + Google OAuth |

---

## 🏢 Workshop Departments & Flow

### Vehicle Journey (3 Departments)
1. **Receipt** - Customer info, vehicle info, customer request intake
2. **Workshop** - Pre-inspection, quote, approval, job allocation, time calculation, Gantt workflow, work execution
3. **Quality Control** - Post-work vehicle inspection and sign-off

### Customer Journey (3 Departments)
1. **Information Intake** - Customer registration and data collection
2. **Quote Approval** - Review and approve service quotes
3. **Invoice Payment** - Pay for completed services

---

## 🛠️ Workshop Service Types

- Mechanical Work
- Electrical Work
- AC/Climate Control
- Body Work
- Paint
- Upholstery
- Fiber & Carbon Fiber

---

## 💰 Pricing Models

1. **Price per Job** - Fixed price for specific services
2. **Price per Hour** - Hourly labor rates
3. **Parts Markup** - Cost + markup percentage
