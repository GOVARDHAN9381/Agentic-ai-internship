import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from week_4.backend.workflow import (
    export_itinerary_markdown,
    list_trip_history,
    run_guidance_test_suite,
    run_travel_workflow,
)


class TestWeek4TravelPlanner(unittest.TestCase):
    def test_case_1_coimbatore_hill_stations_10k_3days(self):
        plan = run_travel_workflow(
            {
                "start_location": "Coimbatore",
                "preference": "Hill Stations",
                "budget_inr": 10000,
                "duration_days": 3,
                "travelers": 1,
                "interests": ["Nature", "Sightseeing", "Photography"],
            },
            force_demo=True,
            save_outputs=False,
        )
        self.assertEqual(len(plan["itinerary"]), 3)
        self.assertTrue(plan["budget_plan"]["within_budget"])
        self.assertIn("Hill Stations", plan["destination_recommendation"]["primary_destination"]["categories"])
        self.assertEqual(len(plan["agent_trace"]), 4)

    def test_case_2_adventure_trekking_25k_5days(self):
        plan = run_travel_workflow(
            {
                "start_location": "Coimbatore",
                "preference": "Adventure",
                "budget_inr": 25000,
                "duration_days": 5,
                "travelers": 1,
                "interests": ["Adventure", "Trekking", "Nature"],
            },
            force_demo=True,
            save_outputs=False,
        )
        self.assertEqual(len(plan["itinerary"]), 5)
        self.assertTrue(plan["budget_plan"]["within_budget"])

    def test_case_3_low_budget_5k_2days_from_coimbatore(self):
        plan = run_travel_workflow(
            {
                "start_location": "Coimbatore",
                "preference": "Hill Stations",
                "budget_inr": 5000,
                "duration_days": 2,
                "travelers": 1,
                "interests": ["Nature", "Photography"],
            },
            force_demo=True,
            save_outputs=False,
        )
        self.assertEqual(len(plan["itinerary"]), 2)
        self.assertLessEqual(plan["destination_recommendation"]["route_info"]["distance_km"], 200)
        self.assertTrue(plan["budget_plan"]["within_budget"])

    def test_case_4_beaches_and_food_15k_4days(self):
        plan = run_travel_workflow(
            {
                "start_location": "Coimbatore",
                "preference": "Beaches",
                "budget_inr": 15000,
                "duration_days": 4,
                "travelers": 1,
                "interests": ["Beaches", "Food"],
            },
            force_demo=True,
            save_outputs=False,
        )
        self.assertEqual(len(plan["itinerary"]), 4)
        self.assertIn("Beaches", plan["destination_recommendation"]["primary_destination"]["categories"])

    def test_case_5_very_low_budget_expensive_preference_warning(self):
        plan = run_travel_workflow(
            {
                "start_location": "Coimbatore",
                "preference": "Adventure",
                "budget_inr": 2000,
                "duration_days": 5,
                "travelers": 1,
                "interests": ["Adventure", "Trekking"],
                "selected_destination_id": "DEST-RISHIKESH",
            },
            force_demo=True,
            save_outputs=False,
        )
        self.assertFalse(plan["budget_plan"]["within_budget"])
        self.assertIsNotNone(plan["destination_recommendation"]["budget_warning"])
        self.assertGreaterEqual(len(plan["destination_recommendation"]["alternatives"]), 1)

    def test_case_6_regenerate_duration_3_to_5_days_and_edit_activity(self):
        base = {
            "start_location": "Coimbatore",
            "preference": "Hill Stations",
            "budget_inr": 12000,
            "duration_days": 3,
            "travelers": 1,
            "interests": ["Nature", "Sightseeing"],
        }
        plan_3 = run_travel_workflow(base, force_demo=True, save_outputs=False)
        plan_5 = run_travel_workflow({**base, "duration_days": 5}, force_demo=True, save_outputs=False)
        self.assertEqual(len(plan_3["itinerary"]), 3)
        self.assertEqual(len(plan_5["itinerary"]), 5)

        first_act = plan_3["activity_plan"]["selected_activities"][0]["name"]
        plan_edited = run_travel_workflow(
            {**base, "excluded_activities": [first_act]},
            force_demo=True,
            save_outputs=False,
        )
        edited_names = [a["name"] for a in plan_edited["activity_plan"]["selected_activities"]]
        self.assertNotIn(first_act, edited_names)

    def test_markdown_export_and_guidance_suite(self):
        with TemporaryDirectory() as tmp:
            summary = run_guidance_test_suite(output_dir=tmp)
            self.assertTrue(summary["all_passed"])
            self.assertEqual(summary["total_tests"], 6)
            self.assertTrue((Path(tmp) / "test_cases.md").exists())

            plan = run_travel_workflow(
                {
                    "start_location": "Coimbatore",
                    "preference": "Hill Stations",
                    "budget_inr": 10000,
                    "duration_days": 3,
                },
                force_demo=True,
                save_outputs=False,
            )
            md = export_itinerary_markdown(plan)
            self.assertIn("Estimated Budget Breakdown", md)
            self.assertIn("Day-by-Day Itinerary", md)
            self.assertIn("not confirmed live vendor quotes", md)


if __name__ == "__main__":
    unittest.main()
