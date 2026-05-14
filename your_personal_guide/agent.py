# agent.py — entry point for YourGuide.
import os
from dotenv import load_dotenv
from pathlib import Path
from metta_engine import MeTTaEngine
from intent_parser import IntentParser
from guardrail import Guardrail


class YourGuideAgent:

    def __init__(self):
        print("\n" + "=" * 55)
        print("  YourGuide — Personal Travel Guardian")
        print("  Starting system components...")
        print("=" * 55)

        self.engine = MeTTaEngine()
        self.parser = IntentParser()
        self.guardrail = Guardrail(self.engine)

        print("\n=>YourGuide is ready. Ask me to plan a trip!\n")

    def run(self, query: str):
        print("\n" + "─" * 55)
        print(f"📝 Query: \"{query}\"")
        print("─" * 55)

        try:
            intent = self.parser.parse(query)
        except Exception as e:
            print(f"❌ Parser error: {e}")
            return None

        plan = self.guardrail.intercept(intent)

        if plan:
            print(plan)
        else:
            print(
                "\nSuggestion: Try a different destination or adjust "
                "your constraints in atomspace.metta"
            )

        return plan


def main():
    agent = YourGuideAgent()

    print("-> Example queries:")
    print("   • Plan me 5 days in Istanbul for culture and food")
    print("   • I want to visit Nairobi for 7 days, adventure trip")
    print("   • Take me to Cusco for hiking")
    print("   • 3 days in Tbilisi, I love history and food\n")

    while True:
        try:
            query = input(" Where do you want to go? → ").strip()
            if query.lower() in ("quit", "exit", "q"):
                print("\n Have a great trip, Elias!")
                break
            if query:
                agent.run(query)
        except KeyboardInterrupt:
            print("\n\nBye!")
            break


if __name__ == "__main__":
    main()