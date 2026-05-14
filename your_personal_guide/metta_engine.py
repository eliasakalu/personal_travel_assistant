from hyperon import MeTTa
from pathlib import Path
from atomspace import load_atomspace


class VerificationResult:

    def __init__(self, approved: bool, checks: dict, message: str):
        self.approved = approved
        self.checks = checks
        self.message = message

    def __repr__(self):
        status = "APPROVED" if self.approved else "DENIED"
        lines = [f"\n{status} — {self.message}"]
        for check, passed in self.checks.items():
            icon = "  pass" if passed else "  fail"
            lines.append(f"{icon} {check}")
        return "\n".join(lines)


class MeTTaEngine:

    def __init__(self):
        # Load facts from atomspace.metta
        self.metta = load_atomspace()

        # Load verification rules from metta_engine.metta
        rules_file = Path(__file__).parent / "metta_engine.metta"
        self.metta.run(rules_file.read_text())

        print("MeTTa rules loaded.")


    def _run_check(self, query: str) -> bool:
        # Runs a MeTTa query and returns True/False
        result = self.metta.run(query)
        if result and result[0]:
            return str(result[0][0]) == "True"
        return False


    def verify(self, user: str, destination: str, days: int) -> VerificationResult:

        print(f"\nVerifying: {user} -> {destination} for {days} days")
        print("-" * 45)

        visa_ok     = self._run_check(f"!(check-visa {user} {destination})")
        altitude_ok = self._run_check(f"!(check-altitude {user} {destination})")
        dietary_ok  = self._run_check(f"!(check-dietary {user} {destination})")
        budget_ok   = self._run_check(f"!(check-budget {user} {destination} {days})")

        print(f"  Visa:     {'pass' if visa_ok     else 'fail'}")
        print(f"  Altitude: {'pass' if altitude_ok else 'fail'}")
        print(f"  Dietary:  {'pass' if dietary_ok  else 'fail'}")
        print(f"  Budget:   {'pass' if budget_ok   else 'fail'}")

        checks = {
            "Visa":     visa_ok,
            "Altitude": altitude_ok,
            "Dietary":  dietary_ok,
            "Budget":   budget_ok
        }

        all_passed = all(checks.values())

        if all_passed:
            message = f"All constraints satisfied for {destination}."
        else:
            failed = [name for name, passed in checks.items() if not passed]
            message = f"Blocked by: {', '.join(failed)}"

        return VerificationResult(approved=all_passed, checks=checks, message=message)


if __name__ == "__main__":

    engine = MeTTaEngine()

    print("\n" + "=" * 45)
    print("TEST 1: Istanbul — should pass all")
    print("=" * 45)
    print(engine.verify("user_elias", "istanbul", 5))

    print("\n" + "=" * 45)
    print("TEST 2: Cusco — should fail altitude")
    print("=" * 45)
    print(engine.verify("user_elias", "cusco", 5))

    print("\n" + "=" * 45)
    print("TEST 3: Istanbul 30 days — should fail budget")
    print("=" * 45)
    print(engine.verify("user_elias", "istanbul", 30))
