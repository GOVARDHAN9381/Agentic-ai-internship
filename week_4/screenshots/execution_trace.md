# AI Travel Planning Multi-Agent System — Execution Trace

![Travel Planner Architecture](travel_planner_workflow.svg)

## Example Pipeline Trace (Coimbatore → Hill Stations, ₹10,000, 3 Days)

```
========================================================================================
[USER INPUT]
Start Location : Coimbatore
Preference     : Hill Stations
Budget         : ₹10,000
Duration       : 3 Days | Travelers: 1
Interests      : Nature, Sightseeing, Photography
========================================================================================
                                         |
                                         v
[AGENT 1: DESTINATION RECOMMENDATION AGENT]
-> Evaluated 9 catalog destinations for preference, interest overlap, transit & budget
-> Selected: Ooty & Coonoor (Nilgiris), Tamil Nadu
-> Distance: 86 km (~3.0 hrs) | Verified Transport: TNSTC Bus (₹360 roundtrip)
-> Seasonal Weather: 14°C - 23°C (Cool misty mornings with clear afternoon viewpoints)
                                         |
                                         v
[AGENT 2: ACTIVITY PLANNING AGENT]
-> Curated activities matched to Nature, Sightseeing, Photography:
   1. Government Botanical Garden (Nature, Est. ₹100)
   2. Doddabetta Peak Viewpoint (Photography, Est. ₹50)
   3. Ooty Lake Boating & Walk (Sightseeing, Est. ₹350)
   4. Sim's Park & Dolphin's Nose, Coonoor (Nature, Est. ₹150)
   5. Nilgiri Mountain Toy Train Joyride (Sightseeing, Est. ₹250)
   6. Tea Factory & Chocolate Museum (Food/Local, Est. ₹120)
                                         |
                                         v
[AGENT 3: BUDGET PLANNING AGENT]
-> Stay Tier: Budget Homestay / Hostel (2 nights @ ₹1,100 = ₹2,200)
-> Intercity Transport: ₹360 | Meals: ₹1,650 | Activities: ₹1,020 | Local Transit: ₹1,500
-> Contingency (~8%): ₹538
-> Total Estimated Cost: ₹7,268 (Target: ₹10,000 -> Remaining Buffer: ₹2,732)
                                         |
                                         v
[AGENT 4: ITINERARY PLANNING AGENT]
-> Day 1: Depart Coimbatore -> Ooty, check-in, Botanical Garden & Ooty Lake evening
-> Day 2: Doddabetta sunrise photography, Tea Factory, Coonoor Sim's Park & Toy Train
-> Day 3: Souvenir shopping, farewell lunch, return transit to Coimbatore
========================================================================================
```
