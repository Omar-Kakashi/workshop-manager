# KPI Reference (Independent Workshop Adaptation)

## 📋 Overview

This document defines all KPI metrics used in the Workshop Manager system. Metrics are adapted from Toyota's Service Operations KPI definitions and ATcon's production management concepts, but tailored for independent workshops in the Gulf region.

---

## 🧭 KPI Categories

1. **Market & Potential**
2. **Capacity & Resources**
3. **Customer Traffic**
4. **Productivity & Efficiency**
5. **Revenue & Sales**
6. **Customer Experience**
7. **Quality Control**
8. **Production Management (Large & Enterprise)**

---

## 1) Market & Potential KPIs

### Units in Operations (UIO)

**Definition:** Estimated number of vehicles operating in the workshop's market.

**Formula:**

$$
UIO = \sum_{y=0}^{n} (\text{New Vehicles Sold}_y \times \text{Remaining Rate}_y)
$$

**Remaining Rate Table (Toyota Reference):**

| Vehicle Age (years) | Remaining Rate |
|---------------------|----------------|
| 0 | 50% |
| 1 | 95% |
| 2 | 90% |
| 3 | 85% |
| 4 | 80% |
| 5 | 75% |
| 6 | 70% |
| 7 | 60% |
| 8 | 50% |
| 9 | 40% |
| 10 | 25% |
| 11 | 10% |
| 12 | 7.5% |
| 13 | 5% |
| 14 | 2.5% |

**Adaptation for independent workshops:**
- Use local registration data if available
- Use customer database estimates when official data is unavailable

---

### Service Market Share

**Definition:** Customer-paid units serviced relative to total market demand.

**Formula:**

$$
Service\ Market\ Share = \frac{\text{Customer-Paid Units Serviced}}{UIO \times \text{Annual Avg Service Visits}} \times 100
$$

---

### Body & Paint Market Share

**Definition:** Body & paint units serviced relative to collision repair demand.

**Formula:**

$$
B\&P\ Market\ Share = \frac{\text{Customer-Paid B\&P Units Serviced}}{UIO \times \text{Collision Repair Rate}} \times 100
$$

---

## 2) Capacity & Resource KPIs

### Service Stalls

**Definition:** Number of general service stalls.

### Body & Paint Stalls

**Definition:** Number of body & paint stalls.

### Total Service Personnel

**Definition:** Total personnel involved in service operations.

**Breakdown:**
- Productive (Technicians, Advisors, Washers)
- Non-productive (Management, Admin, Drivers, Apprentices)

---

## 3) Customer Traffic KPIs

### Total Units Serviced (TUS)

**Definition:** Total vehicles serviced in a period.

**Breakdown:**
- CPUS: Customer-Paid Units Serviced
- WUS: Warranty Units Serviced (low in independent workshops)
- IUS: Internal Units Serviced
- FIS: Free Inspection Units Serviced

---

### Units Serviced per Day

**Formula:**

$$
Units\ Per\ Day = \frac{Total\ Units\ Serviced}{Number\ of\ Working\ Days}
$$

---

## 4) Productivity & Efficiency KPIs

### Overall Technician Productivity

**Definition:** Labor hours sold vs available hours.

**Formula:**

$$
Productivity\ \% = \frac{Labor\ Hours\ Sold}{Available\ Hours} \times 100
$$

---

### Technician Efficiency

**Definition:** Labor hours sold vs clocked hours.

**Formula:**

$$
Efficiency\ \% = \frac{Labor\ Hours\ Sold}{Clock\ Hours} \times 100
$$

---

### Technician Utilization

**Definition:** Clock hours vs available hours.

**Formula:**

$$
Utilization\ \% = \frac{Clock\ Hours}{Available\ Hours} \times 100
$$

---

### Units Serviced per Technician per Day

**Formula:**

$$
TUS/Tech/Day = \frac{Total\ Units\ Serviced}{Technicians \times Working\ Days}
$$

---

### Units Serviced per Stall per Day

**Formula:**

$$
TUS/Stall/Day = \frac{Total\ Units\ Serviced}{Service\ Stalls \times Working\ Days}
$$

---

## 5) Revenue & Sales KPIs

### Total Service Sales

**Definition:** Total labor + parts + sublet revenue.

### General Service Sales

**Definition:** Revenue from mechanical and routine maintenance.

### Body & Paint Sales

**Definition:** Revenue from body repair and paint.

### Accessories Sales

**Definition:** Revenue from accessory fitment.

### Parts Sales

**Definition:** Parts revenue in-house, retail, or wholesale.

---

### Service Sales per Stall per Day

**Formula:**

$$
Sales/Stall/Day = \frac{Total\ Service\ Sales}{Service\ Stalls \times Working\ Days}
$$

---

### Service Sales per Technician per Day

**Formula:**

$$
Sales/Tech/Day = \frac{Total\ Service\ Sales}{Technicians \times Working\ Days}
$$

---

## 6) Customer Experience KPIs

### Customer Wait Time

**Definition:** Time from arrival to advisor attention.

### Express Maintenance Cycle Time

**Definition:** Reception to delivery time for express jobs (target 60 minutes).

### Quick CS Survey Score

**Definition:** Average score of 5 questions.

**Questions:**
1. Satisfied with service advisor?
2. All requests completed?
3. Wait time acceptable?
4. Delivered at promised time?
5. Clear job explanation?

**Formula:**

$$
Quick\ CS\ Score = \frac{Q1 + Q2 + Q3 + Q4 + Q5}{5}
$$

---

## 7) Quality Control KPIs

### QC Pass Rate

**Definition:** Percentage of jobs passing QC on first attempt.

**Formula:**

$$
QC\ Pass\ Rate = \frac{Jobs\ Passed\ First\ Round}{Total\ QC\ Jobs} \times 100
$$

### Rework Rate

**Definition:** Percentage of jobs returned due to QC failure.

**Formula:**

$$
Rework\ Rate = \frac{QC\ Failed\ Jobs}{Total\ QC\ Jobs} \times 100
$$

---

## 8) Production Management (Large & Enterprise)

### Production Objectives

**Definition:** Target FRH per technician.

**Formula:**

$$
Objective\ Achievement\ \% = \frac{Actual\ FRH}{Target\ FRH} \times 100
$$

### Cost of Sale (COS)

**Definition:** Cost of labor to produce a flat-rate hour.

**Formula:**

$$
COS\ \% = 100\% - GP\ \%
$$

### Weighted Cost of Sale

**Definition:** Total payroll cost divided by total FRHs.

**Formula:**

$$
Weighted\ COS = \frac{Total\ Payroll\ Cost}{Total\ FRHs}
$$

### Group Leader Override Rate

**Definition:** Compensation for group leaders who lose production time due to management duties.

**Formula:**

$$
Override\ Rate = \frac{Lost\ Pay}{Group\ FRHs\ (excluding\ leader)}
$$

Where:

$$
Lost\ Pay = (Management\ Hours \times Production\ Objective) \times Pay\ Rate
$$

---

## 🧩 KPI Visibility by Workshop Tier

| KPI | Micro | Small | Medium | Large | Enterprise |
|-----|-------|-------|--------|-------|------------|
| Units Serviced | ✅ | ✅ | ✅ | ✅ | ✅ |
| Revenue | ✅ | ✅ | ✅ | ✅ | ✅ |
| TUS/Tech/Day | ❌ | ✅ | ✅ | ✅ | ✅ |
| TUS/Stall/Day | ❌ | ❌ | ✅ | ✅ | ✅ |
| Productivity % | ❌ | ✅ | ✅ | ✅ | ✅ |
| Efficiency % | ❌ | ❌ | ✅ | ✅ | ✅ |
| Utilization % | ❌ | ❌ | ❌ | ✅ | ✅ |
| Quick CS Score | ❌ | ❌ | ✅ | ✅ | ✅ |
| QC Pass Rate | ❌ | Optional | ✅ | ✅ | ✅ |
| Production Objective % | ❌ | ❌ | Optional | ✅ | ✅ |
| Cost of Sale | ❌ | ❌ | ❌ | ✅ | ✅ |

---

## 🔗 References

- Toyota Service Operations KPI Definitions (2006)
- ATcon Evolution of Traditional Service Departments (2008)
- Nissan Service Operations Manual (05_Service_Operation.txt)
