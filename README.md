# YourGuide – Personal Travel Guardian

**YourGuide** is a travel planning assistant that protects you from bad trip suggestions.  
You tell it where you want to go. It checks your personal rules (budget, diet, altitude, visa) before generating a real itinerary. If a destination is too high, too expensive, or doesn't have your food preferences – it says **no** and tells you why.

Built with:
- **Flask** – web interface
- **LangChain + LLM(for now Groq)** – understands natural language and builds itineraries  
- **MeTTa (Hyperon)** – stores your rules and runs the safety checks

---

## What it looks like

1. You register with your travel limits (budget, daily spend, passport country, diet, max altitude, etc.)
2. You type: *"Plan 5 days in Istanbul for culture and food"*
3. YourGuide automatically checks:
   - Do I need a visa?
   - Is the destination too high for my altitude limit?
   - Can I find halal/vegan food there?
   - Will I stay within my total budget?
4. If **all checks pass** → AI creates a detailed day-by-day itinerary.
5. If **any check fails** → you see a clear block message. No fake itinerary is made.

---

## Project structure (the real one)
your_personal_guide/
├── app.py # Flask web server
├── agent.py # Command-line version (optional)
├── templates/
│ ├── index.html # Login / register page
│ └── home.html # Main trip planner UI
├── intent_parser.py # Converts your sentence into structured data
├── guardrail.py # The security guard – calls MeTTa + AI planner
├── metta_engine.py # Runs MeTTa queries from Python
├── metta_engine.metta # MeTTa rule code (visa, altitude, diet, budget checks)
├── atomspace.py # Loads the atomspace.metta file
├── atomspace.metta # All facts: user limits + destination data
└── users.json # Saved user accounts (passwords + profiles)


---

## Setup instructions (step by step)

### 1. Install Python 3.9+ and create a virtual environment

Open a terminal in the folder containing `your_personal_guide/`.

```bash
python -m venv myenv

pip install -r requirements.txt

python app.py```
 
 ## ** makesure to add Groq_API_Key in .env