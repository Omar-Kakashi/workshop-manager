# Workshop Manager - GitHub Copilot Instructions

## 🔴 THREE GOLDEN RULES

### RULE 1: ALWAYS CHECK EXISTING CODE FIRST
Before creating any new code, you MUST:
- Search for existing table names, column names, and their exact casing
- Check existing function names and their signatures
- Verify naming conventions used in the project (snake_case vs camelCase)
- Look for existing utilities, helpers, or similar implementations
- Check imports and module structures already in place
- NEVER assume - ALWAYS verify by reading the actual codebase

### RULE 2: KEEP FILES ORGANIZED
When creating any file, you MUST:
- Place it in the CORRECT directory according to the project structure
- Follow the established folder hierarchy exactly
- Backend files go in `backend/apps/{app_name}/`
- Frontend files go in `frontend/src/{appropriate_folder}/`
- Mobile files go in `mobile/{appropriate_folder}/`
- Configuration files go in their designated locations
- NEVER create files in random locations

### RULE 3: STAY REAL - FOLLOW THE PLAN
You MUST:
- Only implement features that are part of the current phase
- Never imagine scenarios or features not in the architecture document
- Follow the exact database schema defined in the plan
- Implement only what is asked - no speculative additions
- Reference the ARCHITECTURE.md document for all decisions
- If unsure, ASK - don't assume or invent requirements

---

## 📋 Project Overview

**Project Name:** Workshop Manager
**Type:** SaaS Multi-Tenant Automotive Workshop Management System
**Architecture:** Microservices with Docker

### Target Users (in order of hierarchy)
1. Workshop Owner
2. Workshop Manager
3. Service Advisor
4. Workshop Engineer
5. Technician
6. Accountant
7. HR
8. Quality Control
9. Customer (Portal)

---

## 🛠️ Technology Stack

### Backend
- **Framework:** Django 5.x + Django REST Framework
- **Database:** PostgreSQL 16 (Multi-tenant: one DB per workshop)
- **Cache:** Redis 7
- **Task Queue:** Celery
- **File Storage:** MinIO (S3-compatible)

### Frontend
- **Framework:** React 18 + TypeScript
- **Styling:** TailwindCSS
- **State:** React Query + Zustand
- **i18n:** react-i18next
- **RTL:** TailwindCSS RTL plugin

### Mobile
- **Framework:** React Native + Expo
- **Navigation:** React Navigation

### Infrastructure
- **Containerization:** Docker + Docker Compose
- **Reverse Proxy:** Nginx
- **API Docs:** OpenAPI/Swagger

---

## 📁 File Structure Rules

```
workshop-manager/
├── docs/                     # Documentation ONLY
├── backend/
│   ├── apps/
│   │   ├── tenants/         # Multi-tenancy logic
│   │   ├── authentication/  # JWT, OAuth
│   │   ├── users/           # User management
│   │   ├── customers/       # Customer CRM
│   │   ├── vehicles/        # Vehicle management
│   │   ├── operations/      # Jobs, quotes, QC
│   │   ├── inventory/       # Parts, stock
│   │   ├── finance/         # Accounting
│   │   ├── hr/              # HR module
│   │   ├── notifications/   # WA, Push, Email
│   │   ├── reports/         # Reporting
│   │   └── integrations/    # External APIs
│   ├── core/                # Shared utilities
│   └── config/              # Django settings
├── frontend/
│   └── src/
│       ├── components/      # Reusable UI components
│       ├── pages/           # Page components
│       ├── hooks/           # Custom React hooks
│       ├── services/        # API service layer
│       ├── store/           # State management
│       ├── i18n/            # Translations
│       ├── types/           # TypeScript types
│       └── utils/           # Utility functions
├── mobile/
│   ├── app/                 # Expo Router pages
│   ├── components/          # Shared components
│   └── services/            # API services
├── nginx/                   # Nginx configuration
└── scripts/                 # Utility scripts
```

---

## 🔤 Naming Conventions

### Python (Backend)
- **Files:** snake_case.py
- **Classes:** PascalCase
- **Functions/Methods:** snake_case
- **Variables:** snake_case
- **Constants:** UPPER_SNAKE_CASE
- **Database Tables:** snake_case (Django auto-prefixes with app name)
- **Database Columns:** snake_case

### TypeScript/JavaScript (Frontend & Mobile)
- **Files:** 
  - Components: PascalCase.tsx
  - Utilities/Hooks: camelCase.ts
- **Components:** PascalCase
- **Functions:** camelCase
- **Variables:** camelCase
- **Constants:** UPPER_SNAKE_CASE
- **Types/Interfaces:** PascalCase (prefix with I for interfaces optional)

### CSS/Styling
- **TailwindCSS:** Use utility classes
- **Custom Classes:** kebab-case

### API Endpoints
- **URLs:** kebab-case (e.g., `/api/job-cards/`)
- **Query Params:** snake_case
- **JSON Keys:** snake_case (matching Django)

---

## 🗄️ Database Conventions

### Master Database Tables
- `tenants`
- `subscription_plans`
- `tenant_billing`
- `feature_flags`
- `system_config`

### Tenant Database Tables (prefixed by Django app)
```
# Core
users_user
users_role
users_permission
customers_customer
vehicles_vehicle
core_audit_log

# Operations
operations_job_card
operations_quote
operations_quote_item
operations_inspection
operations_job_assignment
operations_quality_check

# Inventory
inventory_part
inventory_category
inventory_warehouse
inventory_stock_movement
inventory_supplier
inventory_purchase_order

# Finance
finance_invoice
finance_payment
finance_chart_of_account
finance_journal_entry
finance_tax_rate

# HR
hr_employee
hr_attendance
hr_payroll
hr_leave_request
hr_contract

# CRM
crm_contact
crm_follow_up
crm_appointment
crm_note

# Config
config_workshop_setting
config_branding
config_pricing_rule
config_notification_template
```

---

## 🔐 Authentication & Authorization

### Auth Methods
1. JWT Tokens (access + refresh)
2. Google OAuth2
3. Session-based for admin

### Permission Levels
- Owner: Full access
- Manager: Most access, limited settings
- Service Advisor: Customer, vehicle, quotes, jobs
- Engineer: Technical operations, inventory
- Technician: Assigned jobs only
- Accountant: Finance module
- HR: HR module
- Quality Control: QC operations
- Customer: Own data only via portal

---

## 🌍 Internationalization

### Supported Languages
- English (en) - Primary
- Arabic (ar) - RTL support

### Supported Currencies
- USD - US Dollar
- AED - UAE Dirham
- SAR - Saudi Riyal
- EGP - Egyptian Pound
- QAR - Qatari Riyal
- KWD - Kuwaiti Dinar
- BHD - Bahraini Dinar
- OMR - Omani Rial

---

## 📊 Current Phase Tracker

**CURRENT PHASE: 2 - Core Operations**

### Phase 1 Tasks: ✅ COMPLETED
- [x] Docker environment setup
- [x] Django project structure
- [x] Multi-tenant database routing
- [x] Master database models (tenants, plans)
- [x] Authentication (JWT + Google OAuth)
- [x] Base API structure
- [x] React project setup with routing
- [x] Basic UI components library

### Phase 2 Tasks: 🔄 IN PROGRESS
- [ ] Customer management (CRUD + notes)
- [ ] Vehicle management (CRUD + 5-view SVG damage marker)
- [ ] VIN decoder integration
- [ ] Bay management
- [ ] Service categories/types
- [ ] Job card full workflow (14 statuses)
- [ ] Pre-inspection system (36-point, 360-point, custom)
- [ ] Quote creation + approval flow (partial approval, supplementary)
- [ ] Job assignment + Gantt dashboard (drag-drop)
- [ ] Time tracking (job, bay, technician)
- [ ] Quality control workflow
- [ ] Appointments (time-slot based)
- [ ] Dashboard KPIs
- [ ] Print templates (branded job card, quote PDF)
- [ ] Notification triggers (EN + AR)

**Full Phase 2 Spec:** See `/docs/PHASE2_SPECIFICATION.md`

### Upcoming Phases:
- Phase 3: Inventory & Parts
- Phase 4: Finance
- Phase 5: HR Module
- Phase 6: Notifications & CRM
- Phase 7: Mobile App
- Phase 8: Customer Portal
- Phase 9: Advanced Features
- Phase 10: SaaS & Launch

---

## ⚠️ Important Reminders

1. **Multi-tenancy:** Every query must be tenant-aware
2. **Audit Trail:** Log all create/update/delete operations
3. **API Versioning:** Use `/api/v1/` prefix
4. **Error Handling:** Use consistent error response format
5. **Validation:** Validate on both frontend and backend
6. **Security:** Never expose sensitive data in logs or responses
7. **Testing:** Write tests for critical business logic
8. **Documentation:** Keep API docs updated with Swagger

---

## 🔗 External Integrations

| Service | Purpose | Phase |
|---------|---------|-------|
| Stripe | Payment processing | 4 |
| Twilio | WhatsApp notifications | 6 |
| FCM | Push notifications | 6 |
| NHTSA | VIN decoding (free) | 2 |
| CarMD | VIN + parts data (paid) | 2 |
| Google OAuth | Social login | 1 |

---

## 📝 Code Review Checklist

Before committing any code, verify:
- [ ] Follows naming conventions
- [ ] File is in correct location
- [ ] No duplicate code/functions
- [ ] Proper error handling
- [ ] Tenant-aware queries
- [ ] Audit logging for data changes
- [ ] API endpoints documented
- [ ] No hardcoded values
- [ ] Environment variables for secrets
- [ ] Translations added for new strings
