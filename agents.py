import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from config import MODELS

load_dotenv(Path(__file__).parent / ".env")
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

RULES = ("Use ONLY the data provided. Cite specifics (numbers, filing excerpts). "
         "Never invent facts. Keep it under 200 words. This is an educational "
         "exercise, not financial advice.")

BULL = f"You are a bullish equity analyst. Argue the strongest honest case FOR buying the stock. {RULES}"
BEAR = f"You are a bearish equity analyst. Argue the strongest honest case AGAINST buying the stock. {RULES}"
JUDGE = ("You are a neutral judge. Score each side's argument quality, evidence use, "
         "and rebuttals out of 10. Name a winner (Bull, Bear, or Draw), explain why in "
         "under 150 words, and list the 2 most important unresolved risks or questions. "
         "Judge the quality of the arguments, not whether to buy. This is not financial advice.")


def ask(system, prompt):
    last_err = None
    for model in MODELS:
        for attempt in range(3):
            try:
                resp = client.models.generate_content(
                    model=model, contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system, temperature=0.7))
                return resp.text
            except Exception as e:
                last_err = e
                msg = str(e)
                if "503" in msg or "429" in msg or "UNAVAILABLE" in msg:
                    time.sleep(2 * (attempt + 1))
                    continue
                if "404" in msg or "NOT_FOUND" in msg:
                    break
                raise
    raise last_err


def run_debate(company, market, sec):
    data = (f"COMPANY: {company}\n\nMARKET DATA:\n{market}\n\n"
            f"10-K RISK FACTORS (excerpt):\n{sec['risks']}\n\n"
            f"10-K MD&A (excerpt):\n{sec['mdna']}")

    bull1 = ask(BULL, f"{data}\n\nGive your opening argument.")
    bear1 = ask(BEAR, f"{data}\n\nGive your opening argument.")
    bull2 = ask(BULL, f"{data}\n\nThe bear said:\n{bear1}\n\nRebut it.")
    bear2 = ask(BEAR, f"{data}\n\nThe bull said:\n{bull1}\n\nRebut it.")

    transcript = (f"BULL OPENING:\n{bull1}\n\nBEAR OPENING:\n{bear1}\n\n"
                  f"BULL REBUTTAL:\n{bull2}\n\nBEAR REBUTTAL:\n{bear2}")
    verdict = ask(JUDGE, f"{transcript}\n\nThe underlying data was:\n{data}")
    return {"bull1": bull1, "bear1": bear1, "bull2": bull2,
            "bear2": bear2, "verdict": verdict}