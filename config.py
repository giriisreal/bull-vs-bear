import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

MODELS = ["gemini-3.5-flash", "gemini-3-flash-preview", "gemini-3.8-flash"]
SEC_USER_AGENT = "Giri iamgirikrishna@gmail.com"