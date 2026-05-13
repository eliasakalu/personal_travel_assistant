# ============================================================
#  agent.py — The Director (Final Wiring)
#  This file is the ENTRY POINT for the whole system.
# ============================================================
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent / ".env")

# Atomspace is loaded inside metta engine
from metta_engine import MeTTaEngine

# intent parser for output
from intent_parser import IntentParser

# guardrail before ai 
from guardrail import Guardrail


class YourGuideAgent:

    def __init__(self):

        print("\n" + "=" * 55)
        print("  YourGuide — Personal Travel Guardian")
        print("  Starting system components...")
        print("=" * 55)

        # Start meTTa engine
        self.engine = MeTTaEngine()

        # Start the LangChain intent parser
        self.parser = IntentParser()

        # Use the guardrail with the engine
        self.guardrail = Guardrail(self.engine)

        print("\n✅ YourGuide is ready. Ask me to plan a trip!\n")


    def run(self, query: str):

        print("\n" + "─" * 55)
        print(f"📝 Query: \"{query}\"")
        print("─" * 55)

        
        try:
            intent = self.parser.parse(query)
        except Exception as e:
            print(f"❌ Parser error: {e}")
            print("  Could not understand the request.")
            return None

        
        plan = self.guardrail.intercept(intent)

        if plan:
            print(plan)
            return plan
        else:
            print(
                f"\nSuggestion: Try a different destination "
                f"that fits your profile, or adjust your "
                f"constraints in atomspace.metta"
            )
            return None


def main():

    agent = YourGuideAgent()

    # Sample queries to get started
    print("💡 Try asking:")
    print("   • Plan me 5 days in Istanbul for culture and food")
    print("   • I want to visit Nairobi for 7 days, adventure trip")
    print("   • Take me to Cusco for hiking")
    print("   • 3 days in Tbilisi, I love history and food\n")

    while True:
        try:
            query = input("🌍 Where do you want to go? → ").strip()

            if query.lower() in ["quit", "exit", "q"]:
                print("\n👋 Have a nice travel, Elias!")
                break

            if not query:
                continue

            agent.run(query)

        except KeyboardInterrupt:
            print("\n\n You closed it bye")
            break


if __name__ == "__main__":
    main()