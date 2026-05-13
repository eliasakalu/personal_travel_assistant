# function that take user data run through metta rules and return 
from hyperon import MeTTa
from pathlib import Path

from atomspace import load_atomspace

# Stores final verification result
class VerificationResult:

    def __init__(
        self,
        approved: bool,
        checks: dict,
        message: str
    ):

        self.approved = approved
        self.checks = checks
        self.message = message


    # Controls how object prints
    def __repr__(self):

        status = (
            "✅ APPROVED" if self.approved else "❌ DENIED"
        )

        lines = [
            f"\n{status} — {self.message}"
        ]

        for check, passed in self.checks.items():

            icon = (
                "  ✅" if passed else "  ❌"
            )

            lines.append(f"{icon} {check}")

        return "\n".join(lines)




# MeTTaEngine
class MeTTaEngine:
    def __init__(self):

        # Load atomspace facts
        self.metta = load_atomspace()

        # Load MeTTa rules
        base_dir = Path("/home/elias/Documents/school_project/Langchain/your_personal_guide")

        rules_file = base_dir / "metta_engine.metta"

        rules_code = rules_file.read_text()

        self.metta.run(rules_code)

        print("✅ MeTTa rules loaded.")


    def _run_check(self, metta_query: str) -> bool:

        result = self.metta.run(metta_query)
        if result and result[0]:

            value = str(result[0][0])

            return value == "True"

        return False


    def verify(
        self,
        user: str,
        destination: str,
        days: int
    ) -> VerificationResult:

        print(
            f"\n Verifying: {user} → {destination} for {days} days"
        )

        print("─" * 45)


        # visa checker
        visa_ok = self._run_check(
            f"!(check-visa {user} {destination})"
        )

        print(
            f"  Visa check:     {'✅' if visa_ok else '❌'}"
        )


        # altitude checker
        altitude_ok = self._run_check(
            f"!(check-altitude {user} {destination})"
        )

        print(
            f"  Altitude check: {'✅' if altitude_ok else '❌'}"
        )


        # dietary check
        dietary_ok = self._run_check(
            f"!(check-dietary {user} {destination})"
        )

        print(
            f"  Dietary check:  {'✅' if dietary_ok else '❌'}"
        )


        # budget checker
        budget_ok = self._run_check(
            f"!(check-budget {user} {destination} {days})"
        )

        print(
            f"  Budget check:   {'✅' if budget_ok else '❌'}"
        )


        # all checks
        checks = {
            "Visa": visa_ok,
            "Altitude": altitude_ok,
            "Dietary": dietary_ok,
            "Budget": budget_ok
        }

        all_passed = all(checks.values())

        if all_passed:

            message = (
                f"All constraints satisfied for {destination}."
            )

        else:

            failed = [
                name
                for name, passed in checks.items()
                if not passed
            ]

            message = (
                f"BLOCKED by: {', '.join(failed)}"
            )

        return VerificationResult(
            approved=all_passed,
            checks=checks,
            message=message
        )



if __name__ == "__main__":

    engine = MeTTaEngine()


    print("\n" + "=" * 50)
    print("TEST 1: Istanbul")
    print("=" * 50)

    result = engine.verify(
        "user_elias",
        "istanbul",
        5
    )

    print(result)


    print("\n" + "=" * 50)
    print("TEST 2: Mexico")
    print("=" * 50)

    result = engine.verify(
        "user_elias",
        "mexico",
        5
    )

    print(result)


    print("\n" + "=" * 50)
    print("TEST 3: Long Trip")
    print("=" * 50)

    result = engine.verify(
        "user_elias",
        "istanbul",
        30
    )

    print(result)