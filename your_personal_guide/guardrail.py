import os
import json
from dotenv import load_dotenv
from pathlib import Path
from metta_engine import MeTTaEngine, VerificationResult
from intent_parser import TravelIntent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate




class TripPlan:

    def __init__(
        self,
        intent: TravelIntent,
        verification: VerificationResult,
        itinerary: list       
    ):
        self.intent = intent
        self.verification = verification
        self.itinerary = itinerary

    def __repr__(self):

        lines = [
            f"\n🗺️  TRIP PLAN — {self.intent.destination.upper()} "
            f"({self.intent.days} days)",
            "=" * 55,
            str(self.verification),   # shows all MeTTa checks
            "\n📅 Your-Personal-Assistant-GENERATED ITINERARY:"
        ]

        for day in self.itinerary:
            # Each day has: day_number, title, activities, tip
            lines.append(f"\n  ── Day {day.get('day', '?')} — {day.get('title', '')} ──")
            for act in day.get('activities', []):
                lines.append(f"    • {act}")

            # Gemini adds a local tip for each day
            tip = day.get('local_tip', '')
            if tip:
                lines.append(f" 💡 Tip: {tip}")

        return "\n".join(lines)


class Guardrail:

    def __init__(self, engine: MeTTaEngine):
        self.engine = engine

        base_dir = Path(__file__).parent
        load_dotenv(base_dir / ".env")
        GEMINI_API_KEY = os.getenv("GEMNI_API_KEY")

        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0.7,           # creative but not chaotic
            google_api_key=GEMINI_API_KEY
        )

        
        self.planner_prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                """You are YourGuide — a personal AI travel planner.
                You have already verified this trip is safe and within budget.
                Now generate a rich, detailed, personalized day-by-day itinerary.

                IMPORTANT RULES you must follow:
                - Dietary: {dietary} — only suggest {dietary}-friendly food options
                - Max travel hours per day: {max_travel_hours} hours
                - Travel style: {travel_style}
                - Budget level: {hotel_preference} (don't suggest luxury if mid-range)
                - Interests: {interests}

                You must respond with ONLY a valid JSON array. No explanation, no markdown.
                Each element in the array is one day with this exact structure:
                {{
                "day": 1,
                "title": "short catchy day title",
                "activities": [
                    "Activity name — brief description (Xh)",
                    "Activity name — brief description (Xh)",
                    "Activity name — brief description (Xh)"
                ],
                "local_tip": "one insider tip for this day"
                }}

                Generate exactly {days} day objects. Be specific, creative, and practical."""
            ),
            (
                "human",
                "Generate a {days}-day itinerary for {destination}. "
                "The traveler is interested in: {interests}. "
                "Summary of their request: {summary}"
            )
        ])

       
        self.planner_chain = self.planner_prompt | self.llm

        print("✅ Guardrail Activated. AI Planner connected.")


    
    def intercept(self, intent: TravelIntent):

        print(f"\n🛡️  GUARDRAIL intercepting: {intent.summary}")
        print("─" * 50)

        
        result = self.engine.verify(
            user=intent.user,
            destination=intent.destination,
            days=intent.days
        )

        
        if not result.approved:
            print(f"\n BLOCKED by MeTTa — {result.message}")
            print("  AI Planner was NOT called.")
            return None

        
        print("\n✅ MeTTa approved — calling AI Planner...")
        itinerary = self._generate_itinerary_with_ai(intent)

        return TripPlan(
            intent=intent,
            verification=result,
            itinerary=itinerary
        )


   
    def _get_user_profile(self, user: str) -> dict:

        metta = self.engine.metta  

        # Helper: run a match query and get first result as string
        def query_single(pattern: str, default: str) -> str:
            try:
                res = metta.run(f"!(match &self {pattern} $x)")
                if res and res[0]:
                    return str(res[0][0])
            except:
                pass
            return default

        return {
            "dietary":          query_single(f"(dietary {user}", "halal"),
            "max_travel_hours": query_single(f"(max-travel-hour {user}", "4"),
            "travel_style":     query_single(f"(travel-style {user}", "cultural"),
            "hotel_preference": query_single(f"(hotel-preference {user}", "mid-range"),
        }


    
    def _generate_itinerary_with_ai(self, intent: TravelIntent) -> list:

        # Get user profile from AtomSpace
        profile = self._get_user_profile(intent.user)

        print(f"  🤖 Your AI generating {intent.days}-day plan for {intent.destination}...")

        try:
            # Call Gemini with full context
            response = self.planner_chain.invoke({
                "destination":      intent.destination,
                "days":             intent.days,
                "interests":        ", ".join(intent.interests),
                "summary":          intent.summary,
                "dietary":          profile["dietary"],
                "max_travel_hours": profile["max_travel_hours"],
                "travel_style":     profile["travel_style"],
                "hotel_preference": profile["hotel_preference"],
            })

            # response.content is the raw string from Gemini
            raw = response.content.strip()

            if raw.startswith("```"):
                # Remove opening ```json or ``` line
                raw = raw.split("\n", 1)[1]
            if raw.endswith("```"):
                # Remove closing ```
                raw = raw.rsplit("```", 1)[0]

            # Parse the cleaned JSON string into Python list
            itinerary = json.loads(raw.strip())

            print(f" ✅ AI generated {len(itinerary)}-day itinerary.")
            return itinerary

        except json.JSONDecodeError as e:
            # If Gemini returned invalid JSON, fall back gracefully
            print(f"  ⚠️  JSON parse error: {e}")
            print("  Falling back to basic itinerary.")
            return self._fallback_itinerary(intent)

        except Exception as e:
            # Any other error (API timeout, etc.)
            print(f"  ⚠️  AI Planner error: {e}")
            print("  Falling back to basic itinerary.")
            return self._fallback_itinerary(intent)


    
    def _fallback_itinerary(self, intent: TravelIntent) -> list:

        return [
            {
                "day": i + 1,
                "title": f"Day {i + 1} in {intent.destination.title()}",
                "activities": [
                    f"Explore {intent.destination.title()} — morning",
                    f"Local {intent.interests[0] if intent.interests else 'cultural'} experience",
                    "Evening walk and local dinner"
                ],
                "local_tip": "Ask locals for the best hidden spots!"
            }
            for i in range(intent.days)
        ]



if __name__ == "__main__":

    from metta_engine import MeTTaEngine
    from intent_parser import TravelIntent

    engine = MeTTaEngine()
    guardrail = Guardrail(engine)

    print("\n" + "=" * 55)
    print("TEST 1: Istanbul — MeTTa approves → AI plans")
    print("=" * 55)

    intent_pass = TravelIntent(
        user="user_elias",
        destination="istanbul",
        days=3,
        interests=["cultural", "food", "religious"],
        sub_actions=["check-visa","check-altitude","check-dietary","check-budget"],
        summary="3-day cultural and food trip to Istanbul."
    )
    plan = guardrail.intercept(intent_pass)
    if plan:
        print(plan)

    print("\n" + "=" * 55)
    print("TEST 2: Cusco — MeTTa blocks → AI never called")
    print("=" * 55)

    intent_fail = TravelIntent(
        user="user_elias",
        destination="cusco",
        days=5,
        interests=["adventure"],
        sub_actions=["check-visa","check-altitude","check-dietary","check-budget"],
        summary="5-day adventure trip to Cusco."
    )
    plan = guardrail.intercept(intent_fail)
    if plan is None:
        print("✅ Correctly blocked — AI Planner was NOT called.")