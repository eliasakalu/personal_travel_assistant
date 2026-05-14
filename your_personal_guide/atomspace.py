from hyperon import MeTTa
from pathlib import Path


def load_atomspace() -> MeTTa:
    metta = MeTTa()

    base_dir = Path(__file__).parent
    metta_file = base_dir / "atomspace.metta"

    metta_code = metta_file.read_text()
    metta.run(metta_code)

    print("Atomspace loaded.")
    return metta


if __name__ == "__main__":
    metta = load_atomspace()

    print("\n--- Budget ---")
    print(metta.run("!(match &self (budget user_elias $x) $x)"))

    print("\n--- Diet ---")
    print(metta.run("!(match &self (dietary user_elias $x) $x)"))

    print("\n--- Visa required for ET ---")
    print(metta.run("!(match &self (requires-visa ET $dest) $dest)"))

    print("\n--- Altitude of Mexico ---")
    print(metta.run("!(match &self (dest-altitude mexico $x) $x)"))

    print("\n--- Halal in Istanbul ---")
    print(metta.run("!(match &self (halal-available istanbul $x) $x)"))

    print("\n--- Languages ---")
    print(metta.run("!(match &self (speaks user_elias $x) $x)"))
