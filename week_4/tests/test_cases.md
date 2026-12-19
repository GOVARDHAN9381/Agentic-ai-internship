# Week 4: AI Travel Planning Multi-Agent System — Test Cases & Results

**Execution Timestamp:** 2026-12-19 21:00:33  
**Test Scope:** Budget Feasibility, Origin Distance, Multi-Interest Matching, Low-Budget Warnings, and Plan Regeneration

## 1. Sample Test Table

| Test ID | Input Scenario | Primary Destination | Est. Cost vs Budget | Itinerary Days | Result |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **TC-01** | ₹10,000, 3 days, nature and sightseeing (Coimbatore -> Hill stations) | Ooty & Coonoor (Nilgiris) | ₹7,754 / ₹10,000 | 3 Days | **PASS ✅** |
| **TC-02** | ₹25,000, 5 days, adventure and trekking | Munnar | ₹22,712 / ₹25,000 | 5 Days | **PASS ✅** |
| **TC-03** | ₹5,000, 2 days, from Coimbatore | Ooty & Coonoor (Nilgiris) | ₹4,946 / ₹5,000 | 2 Days | **PASS ✅** |
| **TC-04** | ₹15,000, 4 days, beaches and food | Puducherry (Pondicherry) | ₹13,284 / ₹15,000 | 4 Days | **PASS ✅** |
| **TC-05** | Very low budget (₹2,000), expensive/distant preference (5 days) | Rishikesh & Mussoorie Trail | ₹28,512 / ₹2,000 | 5 Days | **PASS ✅** |
| **TC-06** | Duration changed from 3 to 5 days (Regenerate) | Ooty & Coonoor (Nilgiris) | ₹13,208 / ₹10,000 | 5 Days | **PASS ✅** |

---

## 2. Detailed Case Outputs

### TC-01: ₹10,000, 3 days, nature and sightseeing (Coimbatore -> Hill stations)
- **Recommended Destination:** Ooty & Coonoor (Nilgiris) (Tamil Nadu)
- **Route & Transit:** 86 km via TNSTC Bus
- **Estimated Cost:** ₹7,754 (Target: ₹10,000) — Within Budget
- **First Optimization Note:** Comfortably within your ₹10,000 budget with an estimated buffer of ₹2,246.

### TC-02: ₹25,000, 5 days, adventure and trekking
- **Recommended Destination:** Munnar (Kerala)
- **Route & Transit:** 160 km via KSRTC / TNSTC Bus (via Udumalpet-Marayoor)
- **Estimated Cost:** ₹22,712 (Target: ₹25,000) — Within Budget
- **First Optimization Note:** Comfortably within your ₹25,000 budget with an estimated buffer of ₹2,288.

### TC-03: ₹5,000, 2 days, from Coimbatore
- **Recommended Destination:** Ooty & Coonoor (Nilgiris) (Tamil Nadu)
- **Route & Transit:** 86 km via TNSTC Bus
- **Estimated Cost:** ₹4,946 (Target: ₹5,000) — Within Budget
- **First Optimization Note:** Comfortably within your ₹5,000 budget with an estimated buffer of ₹54.

### TC-04: ₹15,000, 4 days, beaches and food
- **Recommended Destination:** Puducherry (Pondicherry) (Puducherry)
- **Route & Transit:** 380 km via Overnight AC/Non-AC Bus
- **Estimated Cost:** ₹13,284 (Target: ₹15,000) — Within Budget
- **First Optimization Note:** Comfortably within your ₹15,000 budget with an estimated buffer of ₹1,716.

### TC-05: Very low budget (₹2,000), expensive/distant preference (5 days)
- **Recommended Destination:** Rishikesh & Mussoorie Trail (Uttarakhand)
- **Route & Transit:** 2350 km via Economy Flight (CJB -> DED) + Cab
- **Estimated Cost:** ₹28,512 (Target: ₹2,000) — Over Budget (Alternatives Provided)
- **First Optimization Note:** Estimated total (₹28,512) exceeds your ₹2,000 budget by ₹26,512.

### TC-06: Duration changed from 3 to 5 days (Regenerate)
- **Recommended Destination:** Ooty & Coonoor (Nilgiris) (Tamil Nadu)
- **Route & Transit:** 86 km via TNSTC Bus
- **Estimated Cost:** ₹13,208 (Target: ₹10,000) — Over Budget (Alternatives Provided)
- **First Optimization Note:** Estimated total (₹13,208) exceeds your ₹10,000 budget by ₹3,208.
