# guardrail.py — intercepts travel requests, verifies via MeTTa, then calls AI planner.
import os
import json
from dotenv import load_dotenv
from pathlib import Path
from metta_engine import MeTTaEngine, VerificationResult
from intent_parser import TravelIntent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate


class TripPlan:

    def __init__(self, intent: TravelIntent, verification: VerificationResult, itinerary: list):
        self.intent = intent
        self.verification = verification
        self.itinerary = itinerary

    def __repr__(self):
        lines = [
            f"\nTRIP PLAN — {self.intent.destination.upper()} ({self.intent.days} days)",
            "=" * 55,
            str(self.verification),
            "\nAI-GENERATED ITINERARY:",
        ]
        for day in self.itinerary:
            lines.append(f"\n  Day {day.get('day', '?')} — {day.get('title', '')}")
            for act in day.get("activities", []):
                lines.append(f"    - {act}")
            tip = day.get("local_tip", "")
            if tip:
                lines.append(f"  Tip: {tip}")
        return "\n".join(lines)


class Guardrail:

    def __init__(self, engine: MeTTaEngine):
        self.engine = engine

        load_dotenv(Path(__file__).parent / ".env")

        
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0.9,
            api_key=os.getenv("GROQ")
        )

        self.planner_prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                """You are YourGuide — a personal AI travel planner.
                The trip has already been verified as safe and within budget.
                Generate a rich, detailed, personalized day-by-day itinerary.

                Constraints to follow:
                - Dietary: {dietary} — only suggest {dietary}-friendly food options
                - Max travel hours per day: {max_travel_hours}
                - Travel style: {travel_style}
                - Hotel tier: {hotel_preference}
                - Interests: {interests}

                Respond with ONLY a valid JSON array. No explanation, no markdown fences.
                Each element represents one day with this exact structure:
                {{
                "day": 1,
                "title": "short catchy day title cool",
                "activities": [
                    "Activity — brief description (Xh)",
                    "Activity — brief description (Xh)",
                    "Activity — brief description (Xh)"
                ],
                "link_for_book": "link for booking site for ticket ethiopian airline or any other"
}}

                Generate exactly {days} day objects. Be specific, creative, and practical."""
            ),
            (
                "human",
                "Generate a {days}-day itinerary for {destination}. "
                "Traveler interests: {interests}. Request summary: {summary}"
            )
        ])

        self.planner_chain = self.planner_prompt | self.llm
        print("Guardrail activated. AI planner connected.")

    def intercept(self, intent: TravelIntent):
        print(f"\nGUARDRAIL — {intent.summary}")
        print("-" * 50)

        result = self.engine.verify(
            user=intent.user,
            destination=intent.destination,
            days=intent.days
        )

        if not result.approved:
            print(f"\nBLOCKED — {result.message}")
            print("AI planner was not called.")
            return None

        print("\nMeTTa approved — calling AI planner...")
        itinerary = self._generate_itinerary(intent)

        return TripPlan(intent=intent, verification=result, itinerary=itinerary)

    def _get_user_profile(self, user: str) -> dict:
        metta = self.engine.metta

        def query_single(predicate: str, default: str) -> str:
            try:
                res = metta.run(f"!(match &self ({predicate} {user} $x) $x)")
                if res and res[0]:
                    return str(res[0][0])
            except Exception:
                pass
            return default

        return {
            "dietary":          query_single("dietary",          "halal"),
            "max_travel_hours": query_single("max-travel-hour",  "4"),
            "travel_style":     query_single("travel-style",     "cultural"),
            "hotel_preference": query_single("hotel-preference", "mid-range"),
        }

    def _generate_itinerary(self, intent: TravelIntent) -> list:
        profile = self._get_user_profile(intent.user)
        print(f"  Generating {intent.days}-day plan for {intent.destination}...")

        try:
            response = self.planner_chain.invoke({
                "destination":      intent.destination,
                "days":             intent.days,
                "interests":        ", ".join(intent.interests) if intent.interests else "cultural",
                "summary":          intent.summary,
                "dietary":          profile["dietary"],
                "max_travel_hours": profile["max_travel_hours"],
                "travel_style":     profile["travel_style"],
                "hotel_preference": profile["hotel_preference"],
            })

            raw = response.content.strip()
            if "```" in raw:
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]

            itinerary = json.loads(raw.strip())
            print(f"  {len(itinerary)}-day itinerary generated.")
            return itinerary

        except json.JSONDecodeError as e:
            print(f" JSON parse error: {e} — using fallback.")
            return self._fallback_itinerary(intent)

        except Exception as e:
            print(f" AI planner error: {e} — using fallback.")
            return self._fallback_itinerary(intent)

    def _fallback_itinerary(self, intent: TravelIntent) -> list:
        return [
            {
                "day": i + 1,
                "title": f"Day {i + 1} in {intent.destination.title()}",
                "activities": [
                    f"Explore {intent.destination.title()} — morning",
                    f"Local {intent.interests[0] if intent.interests else 'cultural'} experience",
                    "Evening walk and local dinner",
                ],
                "local_tip": "Ask locals for the best hidden spots!",
            }
            for i in range(intent.days)
        ]


if __name__ == "__main__":
    engine = MeTTaEngine()
    guardrail = Guardrail(engine)

    print("\n" + "=" * 55)
    print("TEST 1: Istanbul — should pass")
    print("=" * 55)
    intent_pass = TravelIntent(
        user="user_elias",
        destination="istanbul",
        days=3,
        interests=["cultural", "food", "religious"],
        sub_actions=["check-visa", "check-altitude", "check-dietary", "check-budget"],
        summary="3-day cultural and food trip to Istanbul."
    )
    plan = guardrail.intercept(intent_pass)
    if plan:
        print(plan)

    print("\n" + "=" * 55)
    print("TEST 2: Cusco — should be blocked")
    print("=" * 55)
    intent_fail = TravelIntent(
        user="user_elias",
        destination="cusco",
        days=5,
        interests=["adventure"],
        sub_actions=["check-visa", "check-altitude", "check-dietary", "check-budget"],
        summary="5-day adventure trip to Cusco."
    )
    plan = guardrail.intercept(intent_fail)
    if plan is None:
        print("Correctly blocked.")
        
