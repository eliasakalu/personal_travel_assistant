# intent_parser.py — extracts structured travel intent from natural language.
import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import List
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from pathlib import Path


class TravelIntent(BaseModel):
    # Structured travel intent extracted from a natural-language request.
    user: str = Field(
        default="user_elias",
        description="The user making the request. "
    )
    destination: str = Field(
        description=(
            "Destination city in lowercase with hyphens. "
            "Examples: 'istanbul', 'addis-ababa', 'nairobi'. "
            "Always use the city name, never the country name. "
            "If user says a country, pick its main city."
        )
    )
    days: int = Field(
        description="Number of trip days. Default to 5 if not mentioned."
    )
    interests: List[str] = Field(
        description=(
            "Activity interests from: cultural, food, adventure, "
            "relaxing, beach, religious, shopping, nature. "
            "Default to ['cultural'] if none mentioned."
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
        load_dotenv(Path(__file__).parent / ".env")

        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0,
            api_key=os.getenv("GROQ")
        )

        self.structured_llm = self.llm.with_structured_output(TravelIntent)

        self.prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                """You are a travel intent parser for YourGuide.
                Extract structured travel information from user requests.

                Rules:
                - destination: city name, lowercase, hyphens not spaces
                - if user says a country, convert to its main city (USA -> new-york, Turkey -> istanbul)
                - days: default 5 if not mentioned
                - always include all 4 sub_actions
                - interests from: cultural, food, adventure, relaxing, beach, religious, shopping, nature
                - if no interests mentioned, default to ['cultural']
                - extract only what is stated, do not invent details or hallucinate

                 TYPO CORRECTION RULE:
                - If the destination has a spelling mistake, silently correct it to the
                nearest real city name before returning.
                - Examples: 'Istambul' -> 'istanbul', 'Nairobii' -> 'nairobi',
                'Tokio' -> 'tokyo', 'Dubaii' -> 'dubai'
                - Never return a misspelled city. Always return the correct spelling.
 
            """
            ),
            ("human", "Extract the travel intent from: {query}")
        ])

        self.chain = self.prompt | self.structured_llm
        print("IntentParser ready.")

    def parse(self, query: str) -> TravelIntent:
        print(f"\nParsing: \"{query}\"")
        print("-" * 45)

        intent = self.chain.invoke({"query": query})

        print(f"  Destination:  {intent.destination}")
        print(f"  Days:         {intent.days}")
        print(f"  Interests:    {intent.interests}")
        print(f"  Summary:      {intent.summary}")

        return intent


if __name__ == "__main__":
    parser = IntentParser()

    tests = [
        "Plan me 5 days in Istanbul, I want to visit mosques and eat local food",
        "I want to go to Nairobi for a safari adventure",
        "Take me to Tbilisi for 7 days, I love history, food and relaxing",
    ]

    for i, query in enumerate(tests, 1):
        print(f"\n{'='*50}\nTEST {i}\n{'='*50}")
        parser.parse(query)
