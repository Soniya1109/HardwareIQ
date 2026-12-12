import os
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("HARDWAREIQ_MODEL", "gpt-4o-mini")
API_KEY = os.getenv("OPENAI_API_KEY")
BASE_URL = os.getenv("OPENAI_BASE_URL")
