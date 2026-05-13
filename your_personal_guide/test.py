import os
from pathlib import Path
from dotenv import load_dotenv

# Get current folder
base_dir = Path(__file__).parent

# Load .env from current folder
load_dotenv(base_dir / ".env")

print(os.getenv("GEMNI_API_KEY"))