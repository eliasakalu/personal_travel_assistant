from hyperon import MeTTa
from pathlib import Path


def load_atomspace() -> MeTTa:
    metta = MeTTa()

    base_dir = Path("/home/elias/Documents/school_project/Langchain/your_personal_guide")
    metta_file = base_dir / "atomspace.metta"

    metta_code = metta_file.read_text()
    metta.run(metta_code)

    print("Atomspace is Added!")
    return metta


if __name__ == "__main__":
    metta = load_atomspace()

    print("\n--- What is Elias budget? ---")
    result = metta.run("!(match &self (budget user_elias $x) $x)")
    print("Budget:", result)

    print("\n--- What are Elias's dietary needs? ---")
    result = metta.run("!(match &self (dietary user_elias $x) $x)")
    print("Diet:", result)

    print("\n--- Which destinations need a visa for ET passport? ---")
    result = metta.run("!(match &self (requires-visa ET $dest) $dest)")
    print("Visa required for:", result)

    print("\n--- What's the altitude of Cusco? ---")
    result = metta.run("!(match &self (dest-altitude mexico $x) $x)")
    print("Cusco altitude:", result)

    print("\n--- Is halal food available in Istanbul? ---")
    result = metta.run("!(match &self (halal-available istanbul $x) $x)")
    print("Halal in Istanbul:", result)

    print("\n--- All languages Elias speaks ---")
    result = metta.run("!(match &self (speaks user_elias $x) $x)")
    print("Languages:", result)