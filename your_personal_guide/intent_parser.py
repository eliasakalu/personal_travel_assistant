# ============================================================
#  intent_parser_gemini.py — Intent Parser using GEMINI
import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from pathlib import Path

load_dotenv()


class TravelIntent(BaseModel):
    """Structured travel intent extracted from natural language."""

    user: str = Field(
        default="user_elias",
        description="The user making the request. Always 'user_elias'."
    )

    destination: str = Field(
        description=(
            "Destination city in lowercase with hyphens. "
            "Examples: 'istanbul', 'addis-ababa', 'nairobi'. "
            "Always use city name, never country name."
        )
    )

    days: int = Field(
        description="Number of trip days. Default to 5 if not mentioned."
    )

    interests: List[str] = Field(
        description=(
            "Activity interests from: cultural, food, adventure, "
            "relaxing, beach, religious, shopping, nature."
        )
    )

    sub_actions: List[str] = Field(
        description=(
            "Always return exactly: "
            "['check-visa', 'check-altitude', 'check-dietary', 'check-budget']"
        )
    )

    summary: str = Field(
        description="One-sentence summary. Example: '5-day cultural trip to Istanbul.'"
    )


class IntentParser:

    def __init__(self):

        # Get current folder
        base_dir = Path(__file__).parent
        # Load .env from current folder
        load_dotenv(base_dir / ".env")
        GEMINI_API_KEY = os.getenv("GEMNI_API_KEY")
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0,
            google_api_key=GEMINI_API_KEY
        )

        # Force structured output matching TravelIntent shape
        self.structured_llm = self.llm.with_structured_output(TravelIntent)

        # Prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                """You are a travel intent parser for YourGuide app.
Extract structured travel information from user requests.

Rules:
- destination = city name, lowercase, hyphens not spaces
- days = default 5 if not mentioned
- always include all 4 sub_actions
- interests from: cultural, food, adventure, relaxing, beach, religious, shopping, nature
- extract only what is stated, do not invent details"""
            ),
            (
                "human",
                "Extract the travel intent from this request: {query}"
            )
        ])

        # Chain: prompt → structured Gemini response
        self.chain = self.prompt | self.structured_llm

        print("✅ IntentParser (Gemini) ready.")


    def parse(self, query: str) -> TravelIntent:
        """Parse natural language into structured TravelIntent."""

        print(f"\n🧠 Parsing: \"{query}\"")
        print("─" * 45)

        intent = self.chain.invoke({"query": query})

        print(f"  Destination:  {intent.destination}")
        print(f"  Days:         {intent.days}")
        print(f"  Interests:    {intent.interests}")
        print(f"  Sub-actions:  {intent.sub_actions}")
        print(f"  Summary:      {intent.summary}")

        return intent



if __name__ == "__main__":

    parser = IntentParser()

    print("\n" + "=" * 50)
    print("TEST 1: Clear request with days")
    print("=" * 50)
    intent = parser.parse(
        "Plan me 5 days in Istanbul, I want to visit mosques and eat local food"
    )

    print("\n" + "=" * 50)
    print("TEST 2: No days mentioned — should default to 5")
    print("=" * 50)
    intent = parser.parse(
        "I want to go to Nairobi for a safari adventure"
    )

    print("\n" + "=" * 50)
    print("TEST 3: Multi-interest request")
    print("=" * 50)
    intent = parser.parse(
        "Take me to Tbilisi for 7 days, I love history, food and relaxing"
    )