# Workshop Tiers & Organizational Structures

## 📋 Overview

This document defines the workshop size tiers and their corresponding organizational structures, features, and workflows. Based on ATcon's "Evolution of Traditional Service Departments" adapted for independent Gulf workshops.

---

## 🏢 Workshop Tier Definitions

### Tier Classification Criteria

| Tier | Technicians | Bays | Advisors | Annual Jobs | Description |
|------|-------------|------|----------|-------------|-------------|
| **Micro** | 1-2 | 1-2 | 0 (Owner) | < 1,000 | Owner-operator, home garage, mobile |
| **Small** | 3-5 | 2-4 | 1 | 1,000-3,000 | Family workshop, single location |
| **Medium** | 6-10 | 4-8 | 2-3 | 3,000-7,000 | Established independent workshop |
| **Large** | 11-20 | 8-15 | 3-5 | 7,000-15,000 | Multi-service center |
| **Enterprise** | 20+ | 15+ | 5+ | 15,000+ | Multi-location or mega workshop |

### Auto-Classification Logic

```python
def calculate_workshop_tier(technician_count, bay_count, advisor_count):
    """
    Automatically determine workshop tier based on resources.
    Primary factor: technician count (most reliable indicator)
    Secondary: bay count and advisor count for edge cases
    """
    if technician_count <= 2:
        return 'micro'
    elif technician_count <= 5:
        return 'small'
    elif technician_count <= 10:
        return 'medium'
    elif technician_count <= 20:
        return 'large'
    else:
        return 'enterprise'
```

---

## 🏗️ Organizational Structures by Tier

### Tier 1: MICRO (1-2 Technicians)

**ATcon Reference:** Pre-Level 1 (Owner-Operator)

```
┌─────────────────────────────────────┐
│           OWNER/TECHNICIAN          │
│  (Does everything: sales, service,  │
│   reception, QC, invoicing)         │
└─────────────────────────────────────┘
```

**Characteristics:**
- Owner IS the technician
- No formal service advisor role
- Direct customer interaction
- No dispatch system needed
- Maximum personal attention
- Highest customer satisfaction potential
- No role-based permissions (owner has all access)

**App Workflow:**
1. Owner receives customer directly
2. Owner inspects vehicle
3. Owner quotes verbally or via app
4. Owner performs work
5. Owner delivers vehicle
6. Owner collects payment

**Features Enabled:**
- ✅ Basic job tracking
- ✅ Customer database
- ✅ Vehicle history
- ✅ Simple invoicing
- ✅ Basic reporting
- ❌ Role-based access (single user)
- ❌ Technician assignment
- ❌ Bay assignment
- ❌ Quality control workflow
- ❌ Production objectives
- ❌ Gantt scheduling

**Database Simplifications:**
- `job_card.assigned_technician_id` = always owner
- `job_card.advisor_id` = always owner
- `job_card.reception_by` = always owner
- Skip bay assignment workflow
- Skip QC workflow (owner self-checks)

---

### Tier 2: SMALL (3-5 Technicians)

**ATcon Reference:** Level 1-2 Hybrid

```
┌─────────────────────────────────────┐
│          SERVICE MANAGER            │
│    (Owner or dedicated manager)     │
└───────────────┬─────────────────────┘
                │
    ┌───────────┴───────────┐
    │    SERVICE ADVISOR    │
    │ (May be owner/manager)│
    └───────────┬───────────┘
                │
    ┌───────────┼───────────┐
    │           │           │
┌───┴───┐   ┌───┴───┐   ┌───┴───┐
│ TECH 1│   │ TECH 2│   │ TECH 3│   (+ 1-2 more)
└───────┘   └───────┘   └───────┘
```

**Dispatch Flow (Level 1 - Direct):**
```
SERVICE MANAGER/ADVISOR
         │
         ▼
    ┌─────────┐
    │  TECH   │◄──── Work assigned directly
    └─────────┘      by manager/advisor
```

**Characteristics:**
- Single point of dispatch (manager or advisor)
- Manager knows all technician capabilities
- Manager knows all job statuses
- Fair work distribution is natural
- High visibility, unforgiving environment
- Technician FRH production is managed
- Poor performers cannot hide

**Key Metrics (from ATcon):**
- Weighted Cost of Sale within $0.50-$1.00 of mathematical average
- Direct technician supervision
- Manager sees 100% of work flow

**Features Enabled:**
- ✅ All Micro features
- ✅ Role-based access (limited)
- ✅ Technician assignment
- ✅ Basic bay tracking
- ✅ Simple QC checklist
- ✅ Technician productivity tracking
- ✅ Customer wait time tracking
- ❌ Dispatcher role
- ❌ Production objectives
- ❌ Advanced Gantt
- ❌ Group structures

**Recommended Roles:**
1. Owner/Manager (full access)
2. Service Advisor (customers, quotes, assignments)
3. Technician (assigned jobs, time tracking)

---

### Tier 3: MEDIUM (6-10 Technicians)

**ATcon Reference:** Level 2-4

```
┌─────────────────────────────────────┐
│          SERVICE MANAGER            │
└───────────────┬─────────────────────┘
                │
    ┌───────────┼───────────┐
    │           │           │
┌───┴────┐  ┌───┴────┐  ┌───┴────┐
│ADVISOR │  │ADVISOR │  │ADVISOR │ (Optional 3rd)
│   1    │  │   2    │  │   3    │
└───┬────┘  └───┬────┘  └───┬────┘
    │           │           │
    └─────┬─────┴─────┬─────┘
          │           │
     ┌────┴────┐ ┌────┴────┐
     │  TECHS  │ │  TECHS  │  (6-10 total)
     │  1-4    │ │  5-8    │
     └─────────┘ └─────────┘
```

**Dispatch Flow (Level 3 - Two-Step):**
```
SERVICE ADVISOR ──────► SERVICE MANAGER
                              │
                              ▼
                         TECHNICIANS
```

**Characteristics:**
- Multiple advisors create complexity
- Manager may help with A.M. rush (cross-transacting risk)
- Advisors cannot see full production capacity
- "Call me this afternoon" syndrome begins
- Promise time commitments become difficult
- Technicians may play both ends against middle
- Cost of Sale increases to $1.00+ above mathematical average

**Critical Issues to Address in App:**
1. **Visibility Problem:** Advisors can't see who's free
   - **Solution:** Real-time bay/tech availability dashboard
   
2. **Commitment Problem:** Advisors won't promise times
   - **Solution:** Capacity-based promise time calculator
   
3. **Fairness Problem:** Work distribution becomes uneven
   - **Solution:** Production objective tracking per technician
   
4. **Quality Problem:** Pressure to "get it out"
   - **Solution:** Mandatory QC workflow

**Features Enabled:**
- ✅ All Small features
- ✅ Multiple advisor support
- ✅ Two-step dispatch (advisor → manager → tech)
- ✅ Gantt dashboard (basic)
- ✅ Bay assignment workflow
- ✅ QC with multiple rounds
- ✅ Production objectives (optional)
- ✅ Technician efficiency tracking
- ✅ Quick CS survey
- ❌ Dispatcher role (manager handles)
- ❌ Shop foreman role
- ❌ Group/Team structures

**Recommended Roles:**
1. Owner/General Manager
2. Service Manager
3. Service Advisor (2-3)
4. Senior Technician
5. Technician
6. Apprentice
7. Cashier (optional)

---

### Tier 4: LARGE (11-20 Technicians)

**ATcon Reference:** Level 5-6 OR Advanced Production (Level 7)

**Option A: Traditional Structure (Level 5-6)**
```
┌─────────────────────────────────────────────────┐
│                 SERVICE MANAGER                  │
└───────────────────────┬─────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
   ┌────┴────┐     ┌────┴────┐     ┌────┴────┐
   │ ADVISOR │     │DISPATCH │     │ FOREMAN │
   │  TEAM   │     │         │     │         │
   └────┬────┘     └────┬────┘     └────┬────┘
        │               │               │
        │               ▼               │
        │         TECHNICIANS ◄─────────┘
        │          (11-20)
        │               ▲
        └───────────────┘
                Customer/Sales
```

**Option B: Advanced Production - LATERAL SUPPORT GROUPS**
```
┌─────────────────────────────────────────────────┐
│                 SERVICE MANAGER                  │
└───────────────────────┬─────────────────────────┘
                        │
    ┌───────────────────┼───────────────────┐
    │                   │                   │
┌───┴────┐         ┌────┴────┐         ┌────┴────┐
│ GROUP  │         │  GROUP  │         │  GROUP  │
│   A    │         │    B    │         │    C    │
└───┬────┘         └────┬────┘         └────┬────┘
    │                   │                   │
┌───┴────┐         ┌────┴────┐         ┌────┴────┐
│ADVISOR │         │ ADVISOR │         │ ADVISOR │
│  +     │         │    +    │         │    +    │
│GROUP   │         │ GROUP   │         │ GROUP   │
│LEADER  │         │ LEADER  │         │ LEADER  │
└───┬────┘         └────┬────┘         └────┬────┘
    │                   │                   │
┌───┴────┐         ┌────┴────┐         ┌────┴────┐
│  LEAD  │         │  LEAD   │         │  LEAD   │
│  TECH  │         │  TECH   │         │  TECH   │
│ +3-4   │         │  +3-4   │         │  +3-4   │
│ TECHS  │         │  TECHS  │         │  TECHS  │
└────────┘         └─────────┘         └─────────┘
```

**Lateral Support Group Details:**
- Group Leader is a productive technician who also dispatches
- Maximum 5 technicians per group
- Group Leader receives override based on group FRHs
- Individual pay (not team pay)
- Production objectives per technician

**Group Leader Override Calculation:**
```
Lost Hours = Management Hours × Production Objective %
Lost Pay = Lost Hours × Pay Rate
Override per FRH = Lost Pay ÷ (Group FRHs - Leader FRHs)
```

**Example:**
- Group Leader manages 1 hour/day × 5 days = 5 hours
- At 125% productivity objective = 6.3 lost hours
- At $22/hour = $138.60 lost pay
- Group FRHs (excluding leader) = 179.5
- Override = $0.77 per FRH flagged by group

**Features Enabled:**
- ✅ All Medium features
- ✅ Dispatcher role (if traditional)
- ✅ Foreman role (if traditional)
- ✅ Group structures (if APS)
- ✅ Group leader override tracking
- ✅ Production objectives (required)
- ✅ Full Gantt with drag-drop
- ✅ Technician labor utilization %
- ✅ Weighted Cost of Sale tracking
- ✅ 3-Day Call-in alerts

**Recommended Roles (Lateral Groups):**
1. Owner/General Manager
2. Service Manager
3. Group Leader (productive tech, 1 per group)
4. Lead Technician (backup leader)
5. Service Advisor (1 per group)
6. Technician
7. Apprentice
8. Parts Coordinator
9. Cashier

---

### Tier 5: ENTERPRISE (20+ Technicians)

**ATcon Reference:** Level 7 - Super Groups

**Structure: SUPER GROUP (Lateral Configuration)**
```
┌──────────────────────────────────────────────────────────────┐
│                      SERVICE MANAGER                          │
└───────────────────────────────┬──────────────────────────────┘
                                │
         ┌──────────────────────┼──────────────────────┐
         │                      │                      │
    ┌────┴─────┐           ┌────┴─────┐          ┌─────┴────┐
    │ SUPER    │           │  SUPER   │          │  SUPER   │
    │ GROUP A  │           │ GROUP B  │          │ GROUP C  │
    │ (8-12)   │           │  (8-12)  │          │  (8-12)  │
    └────┬─────┘           └────┬─────┘          └────┬─────┘
         │                      │                      │
    ┌────┴─────┐           ┌────┴─────┐          ┌─────┴────┐
    │SENIOR ASM│           │SENIOR ASM│          │SENIOR ASM│
    │    +     │           │    +     │          │    +     │
    │JUNIOR ASM│           │JUNIOR ASM│          │JUNIOR ASM│
    └────┬─────┘           └────┬─────┘          └────┬─────┘
         │                      │                      │
    ┌────┴─────┐           ┌────┴─────┐          ┌─────┴────┐
    │PRODUCTION│           │PRODUCTION│          │PRODUCTION│
    │   UNIT   │           │   UNIT   │          │   UNIT   │
    │  LEADER  │           │  LEADER  │          │  LEADER  │
    └────┬─────┘           └────┬─────┘          └────┬─────┘
         │                      │                      │
    ┌────┴─────┐           ┌────┴─────┐          ┌─────┴────┐
    │LEAD TECH │           │LEAD TECH │          │LEAD TECH │
    │    +     │           │    +     │          │    +     │
    │ 6-10     │           │  6-10    │          │  6-10    │
    │ TECHS    │           │  TECHS   │          │  TECHS   │
    └──────────┘           └──────────┘          └──────────┘
```

**Super Group Responsibilities:**

| Role | Responsibility |
|------|---------------|
| Senior ASM | Sales leadership, customer escalations |
| Junior ASM | Day-to-day customer handling, admin |
| Production Unit Leader | Dispatch, quality control, production mgmt |
| Lead Technician | Technical assistance, fills in for PUL |

**Super Group Configurations:**

1. **Simple Super Group:**
   - 2 ASMs share dispatch
   - No Production Unit Leader
   - 8 technicians max

2. **Lateral Super Group:**
   - 2 ASMs (sales/customer)
   - Production Unit Leader (dispatch/QC)
   - Lead Technician (backup)
   - 8-12 technicians
   - Individual pay

3. **Team Super Group:**
   - Same as Lateral but technicians share production
   - Team pay plan
   - More than one tech can work on same vehicle

**Features Enabled:**
- ✅ All Large features
- ✅ Super Group structures
- ✅ Dual ASM per group
- ✅ Production Unit Leader role
- ✅ Multi-location support
- ✅ Cross-group subletting tracking
- ✅ Group budgeting
- ✅ Team pay calculations
- ✅ Advanced analytics

**Team Pay Calculation (for Team Config):**
```
Daily Team Productivity % = Team FRHs ÷ Team Clock Hours
Individual FRH Paid = Tech Clock Hours × Team Productivity %
Individual Pay = Individual FRH Paid × Tech Pay Rate
```

**Example:**
| Technician | Clock Hours | Productivity % | FRH Paid |
|------------|-------------|----------------|----------|
| Red Smith | 8.0 | 127.6% | 10.2 |
| John Boy | 8.0 | 127.6% | 10.2 |
| Bob Jones | 8.0 | 127.6% | 10.2 |
| Gary Brown | 7.0 | 127.6% | 8.9 |
| Mike Johnson | 6.0 | 127.6% | 7.7 |
| **Total** | **37.0** | | **47.2** |

---

## 📊 Feature Matrix by Tier

### Core Features

| Feature | Micro | Small | Medium | Large | Enterprise |
|---------|-------|-------|--------|-------|------------|
| Customer Management | ✅ | ✅ | ✅ | ✅ | ✅ |
| Vehicle Management | ✅ | ✅ | ✅ | ✅ | ✅ |
| 5-View Damage Marker | ✅ | ✅ | ✅ | ✅ | ✅ |
| Job Cards | ✅ | ✅ | ✅ | ✅ | ✅ |
| Basic Quotes | ✅ | ✅ | ✅ | ✅ | ✅ |
| Invoicing | ✅ | ✅ | ✅ | ✅ | ✅ |
| Print Templates | ✅ | ✅ | ✅ | ✅ | ✅ |

### Operational Features

| Feature | Micro | Small | Medium | Large | Enterprise |
|---------|-------|-------|--------|-------|------------|
| Role-Based Access | ❌ | ✅ | ✅ | ✅ | ✅ |
| Technician Assignment | ❌ | ✅ | ✅ | ✅ | ✅ |
| Bay Management | ❌ | Basic | ✅ | ✅ | ✅ |
| Pre-Inspection | Optional | ✅ | ✅ | ✅ | ✅ |
| 36-Point Check | ✅ | ✅ | ✅ | ✅ | ✅ |
| 360-Point Check | ❌ | ❌ | ✅ | ✅ | ✅ |
| Quality Control | ❌ | Simple | ✅ | ✅ | ✅ |
| Appointments | Basic | ✅ | ✅ | ✅ | ✅ |
| Notifications | Basic | ✅ | ✅ | ✅ | ✅ |

### Scheduling Features

| Feature | Micro | Small | Medium | Large | Enterprise |
|---------|-------|-------|--------|-------|------------|
| Simple Job List | ✅ | ✅ | ✅ | ✅ | ✅ |
| Kanban Board | ❌ | ✅ | ✅ | ✅ | ✅ |
| Gantt - Bay View | ❌ | ❌ | ✅ | ✅ | ✅ |
| Gantt - Tech View | ❌ | ❌ | ✅ | ✅ | ✅ |
| Drag-Drop Assignment | ❌ | ❌ | ✅ | ✅ | ✅ |
| Capacity Calculator | ❌ | ❌ | ✅ | ✅ | ✅ |
| Promise Time AI | ❌ | ❌ | ✅ | ✅ | ✅ |

### Production Management

| Feature | Micro | Small | Medium | Large | Enterprise |
|---------|-------|-------|--------|-------|------------|
| Time Tracking | Basic | ✅ | ✅ | ✅ | ✅ |
| Clock In/Out | ❌ | ❌ | ✅ | ✅ | ✅ |
| Production Objectives | ❌ | ❌ | Optional | ✅ | ✅ |
| 3-Day Call-in Alert | ❌ | ❌ | ❌ | ✅ | ✅ |
| Group Management | ❌ | ❌ | ❌ | ✅ | ✅ |
| Super Groups | ❌ | ❌ | ❌ | ❌ | ✅ |
| Team Pay Plans | ❌ | ❌ | ❌ | Optional | ✅ |
| Group Leader Override | ❌ | ❌ | ❌ | ✅ | ✅ |

### Analytics & KPIs

| KPI | Micro | Small | Medium | Large | Enterprise |
|-----|-------|-------|--------|-------|------------|
| Total Units Serviced | ✅ | ✅ | ✅ | ✅ | ✅ |
| Daily Revenue | ✅ | ✅ | ✅ | ✅ | ✅ |
| Jobs by Status | ✅ | ✅ | ✅ | ✅ | ✅ |
| Customer Retention | ❌ | ✅ | ✅ | ✅ | ✅ |
| TUS/Technician/Day | ❌ | ✅ | ✅ | ✅ | ✅ |
| TUS/Stall/Day | ❌ | ❌ | ✅ | ✅ | ✅ |
| Productivity % | ❌ | Basic | ✅ | ✅ | ✅ |
| Efficiency % | ❌ | ❌ | ✅ | ✅ | ✅ |
| Labor Utilization % | ❌ | ❌ | ❌ | ✅ | ✅ |
| Cost of Sale | ❌ | ❌ | ❌ | ✅ | ✅ |
| Weighted COS | ❌ | ❌ | ❌ | ✅ | ✅ |
| Quick CS Survey | ❌ | ❌ | ✅ | ✅ | ✅ |
| Group Performance | ❌ | ❌ | ❌ | ✅ | ✅ |

---

## 🔄 Tier Upgrade Paths

### Micro → Small
**Triggers:**
- Hired 3rd technician
- Revenue exceeds threshold
- Can't handle volume alone

**Actions:**
- Enable role-based access
- Create Service Advisor account
- Enable technician assignment
- Prompt for bay setup

### Small → Medium
**Triggers:**
- Hired 6th technician
- Added 2nd advisor
- Quality issues reported

**Actions:**
- Enable full Gantt dashboard
- Enable QC workflow
- Suggest production objectives
- Enable 360-point inspection

### Medium → Large
**Triggers:**
- Hired 11th technician
- Promise time complaints
- Cost of sale increasing

**Actions:**
- Recommend group structure
- Enable dispatcher OR group leader roles
- Enable production objectives (required)
- Enable labor utilization tracking

### Large → Enterprise
**Triggers:**
- Hired 21st technician
- Multiple shifts
- Multiple locations

**Actions:**
- Enable super group structure
- Enable multi-location
- Enable team pay options
- Enable advanced analytics

---

## 📋 Onboarding Questionnaire

When a new workshop signs up:

```
STEP 1: Basic Info
- Workshop name
- Country (determines currency, VAT, weekend)
- City
- Contact information

STEP 2: Size Assessment
- How many technicians do you have? [1-2] [3-5] [6-10] [11-20] [20+]
- How many service bays? [1-2] [3-5] [6-10] [10+]
- Do you have dedicated service advisors? [No, owner handles] [1] [2-3] [4+]
- Do you have a shop foreman/supervisor? [Yes] [No]

STEP 3: Services Offered
- General Mechanical [✓]
- Electrical/Diagnostics [✓]
- AC/Cooling [✓]
- Body Work [✓]
- Paint [✓]
- Tires/Alignment [✓]
- Quick Lube [✓]

STEP 4: Workflow Preferences
- Do you want customer approvals before work? [Always] [Over X amount] [Never]
- Do you want quality checks? [Always] [For major work] [Never]
- Do you offer appointments? [Yes] [Walk-in only]

STEP 5: Integration Needs
- WhatsApp notifications? [Yes] [No]
- Insurance company billing? [Yes] [No]
- Fleet/Corporate accounts? [Yes] [No]
```

**System auto-calculates tier and enables appropriate features.**

---

## 🗄️ Database Schema Additions

```python
# tenants_workshop_profile (extends Tenant)
class WorkshopProfile(models.Model):
    tenant = models.OneToOneField('tenants.Tenant', on_delete=models.CASCADE)
    
    # Classification
    workshop_tier = models.CharField(
        max_length=20,
        choices=[
            ('micro', 'Micro (1-2 techs)'),
            ('small', 'Small (3-5 techs)'),
            ('medium', 'Medium (6-10 techs)'),
            ('large', 'Large (11-20 techs)'),
            ('enterprise', 'Enterprise (20+ techs)'),
        ],
        default='small'
    )
    tier_override = models.BooleanField(default=False)  # Manual override
    
    # Counts (for auto-tier calculation)
    technician_count = models.PositiveIntegerField(default=1)
    bay_count = models.PositiveIntegerField(default=1)
    advisor_count = models.PositiveIntegerField(default=0)
    
    # Organizational Structure
    organization_type = models.CharField(
        max_length=20,
        choices=[
            ('simple', 'Simple (Direct dispatch)'),
            ('two_step', 'Two-Step (Advisor → Manager → Tech)'),
            ('lateral_group', 'Lateral Support Groups'),
            ('simple_group', 'Simple Support Groups'),
            ('team', 'Production Teams'),
            ('super_group', 'Super Groups'),
        ],
        default='simple'
    )
    
    # Optional Roles Enabled
    uses_dispatcher = models.BooleanField(default=False)
    uses_foreman = models.BooleanField(default=False)
    uses_group_leaders = models.BooleanField(default=False)
    uses_production_objectives = models.BooleanField(default=False)
    uses_team_pay = models.BooleanField(default=False)
    
    # Feature Toggles
    enable_qc_workflow = models.BooleanField(default=True)
    enable_inspections = models.BooleanField(default=True)
    enable_appointments = models.BooleanField(default=True)
    enable_gantt = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def recalculate_tier(self):
        """Auto-calculate tier based on current counts"""
        if self.tier_override:
            return self.workshop_tier
            
        if self.technician_count <= 2:
            return 'micro'
        elif self.technician_count <= 5:
            return 'small'
        elif self.technician_count <= 10:
            return 'medium'
        elif self.technician_count <= 20:
            return 'large'
        else:
            return 'enterprise'


# operations_production_group
class ProductionGroup(models.Model):
    """For lateral groups, simple groups, and super groups"""
    name = models.CharField(max_length=100)
    group_type = models.CharField(
        max_length=20,
        choices=[
            ('lateral', 'Lateral Support Group'),
            ('simple', 'Simple Support Group'),
            ('team', 'Production Team'),
            ('super_simple', 'Super Group - Simple'),
            ('super_lateral', 'Super Group - Lateral'),
            ('super_team', 'Super Group - Team'),
        ]
    )
    
    # Leadership
    group_leader = models.ForeignKey(
        'users.User', 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='led_groups'
    )
    lead_technician = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='lead_tech_groups'
    )
    production_unit_leader = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='pul_groups'
    )
    
    # For Super Groups
    senior_advisor = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='senior_advisor_groups'
    )
    junior_advisor = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='junior_advisor_groups'
    )
    
    # Physical Assignment
    assigned_bays = models.ManyToManyField('operations.Bay', blank=True)
    
    # Settings
    max_technicians = models.PositiveIntegerField(default=5)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


# operations_group_membership
class GroupMembership(models.Model):
    """Technician membership in a group"""
    group = models.ForeignKey(ProductionGroup, on_delete=models.CASCADE)
    technician = models.ForeignKey('users.User', on_delete=models.CASCADE)
    role = models.CharField(
        max_length=20,
        choices=[
            ('leader', 'Group Leader'),
            ('lead_tech', 'Lead Technician'),
            ('technician', 'Technician'),
            ('apprentice', 'Apprentice'),
        ]
    )
    pay_rate = models.DecimalField(max_digits=10, decimal_places=2)
    override_rate = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    
    joined_at = models.DateTimeField(auto_now_add=True)
    left_at = models.DateTimeField(null=True)
    is_active = models.BooleanField(default=True)


# operations_production_objective
class ProductionObjective(models.Model):
    """Daily/Weekly production targets per technician"""
    technician = models.ForeignKey('users.User', on_delete=models.CASCADE)
    group = models.ForeignKey(ProductionGroup, on_delete=models.SET_NULL, null=True)
    
    period_type = models.CharField(
        max_length=10,
        choices=[('daily', 'Daily'), ('weekly', 'Weekly'), ('monthly', 'Monthly')]
    )
    period_date = models.DateField()
    
    # Targets
    target_frh = models.DecimalField(max_digits=6, decimal_places=2)  # Flat Rate Hours
    target_units = models.PositiveIntegerField(null=True)
    target_revenue = models.DecimalField(max_digits=12, decimal_places=2, null=True)
    
    # Actuals (updated throughout day)
    actual_frh = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    actual_units = models.PositiveIntegerField(default=0)
    actual_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Calculations
    productivity_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True)
    is_met = models.BooleanField(default=False)
    
    # 3-Day Call-in Tracking
    consecutive_misses = models.PositiveIntegerField(default=0)
    call_in_triggered = models.BooleanField(default=False)
    call_in_date = models.DateField(null=True)
    call_in_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['technician', 'period_type', 'period_date']
```

---

## 📝 Implementation Notes

### Tier Detection Service

```python
# core/services/tier_service.py

class TierService:
    @staticmethod
    def detect_and_update_tier(tenant_id):
        """
        Run periodically or on user changes to update tier
        """
        profile = WorkshopProfile.objects.get(tenant_id=tenant_id)
        
        # Count active technicians
        tech_count = User.objects.filter(
            tenant_id=tenant_id,
            role__name='Technician',
            is_active=True
        ).count()
        
        # Count active advisors
        advisor_count = User.objects.filter(
            tenant_id=tenant_id,
            role__name='Service Advisor',
            is_active=True
        ).count()
        
        # Count active bays
        bay_count = Bay.objects.filter(
            tenant_id=tenant_id,
            is_active=True
        ).count()
        
        # Update counts
        profile.technician_count = tech_count
        profile.advisor_count = advisor_count
        profile.bay_count = bay_count
        
        # Recalculate tier if not overridden
        if not profile.tier_override:
            old_tier = profile.workshop_tier
            new_tier = profile.recalculate_tier()
            
            if old_tier != new_tier:
                profile.workshop_tier = new_tier
                # Trigger tier change notification/onboarding
                TierService.handle_tier_change(profile, old_tier, new_tier)
        
        profile.save()
        return profile
    
    @staticmethod
    def handle_tier_change(profile, old_tier, new_tier):
        """
        Handle tier upgrades/downgrades
        """
        tier_order = ['micro', 'small', 'medium', 'large', 'enterprise']
        old_index = tier_order.index(old_tier)
        new_index = tier_order.index(new_tier)
        
        if new_index > old_index:
            # Upgrade - show onboarding for new features
            TierService.send_upgrade_notification(profile, new_tier)
            TierService.enable_tier_features(profile, new_tier)
        else:
            # Downgrade - warn about features that may be disabled
            TierService.send_downgrade_warning(profile, new_tier)
```

### Feature Flag Service

```python
# core/services/feature_service.py

class FeatureService:
    TIER_FEATURES = {
        'micro': {
            'role_based_access': False,
            'technician_assignment': False,
            'bay_management': False,
            'qc_workflow': False,
            'gantt_dashboard': False,
            'production_objectives': False,
            'groups': False,
        },
        'small': {
            'role_based_access': True,
            'technician_assignment': True,
            'bay_management': 'basic',
            'qc_workflow': 'simple',
            'gantt_dashboard': False,
            'production_objectives': False,
            'groups': False,
        },
        'medium': {
            'role_based_access': True,
            'technician_assignment': True,
            'bay_management': True,
            'qc_workflow': True,
            'gantt_dashboard': True,
            'production_objectives': 'optional',
            'groups': False,
        },
        'large': {
            'role_based_access': True,
            'technician_assignment': True,
            'bay_management': True,
            'qc_workflow': True,
            'gantt_dashboard': True,
            'production_objectives': True,
            'groups': True,
        },
        'enterprise': {
            'role_based_access': True,
            'technician_assignment': True,
            'bay_management': True,
            'qc_workflow': True,
            'gantt_dashboard': True,
            'production_objectives': True,
            'groups': True,
            'super_groups': True,
            'multi_location': True,
        },
    }
    
    @staticmethod
    def is_feature_enabled(tenant_id, feature_name):
        """Check if a feature is enabled for this tenant's tier"""
        profile = WorkshopProfile.objects.get(tenant_id=tenant_id)
        tier_features = FeatureService.TIER_FEATURES.get(profile.workshop_tier, {})
        return tier_features.get(feature_name, False)
```

---

## 🔗 References

- ATcon "The Evolution of Traditional Service Departments" (2008)
- Toyota Service Operations KPI Definitions (2006)
- Nissan Service Operations Manual (05_Service_Operation.txt)

