import requests
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY") or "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"

try:
    response = requests.get("https://openrouter.ai/api/v1/models")
    response.raise_for_status()
    data = response.json()
    
    print("Searching for Gemini models...")
    found = False
    for model in data["data"]:
        if "gemini" in model["id"].lower():
            print(f"Found: {model['id']} - {model['name']}")
            found = True
            
    if not found:
        print("No Gemini models found in the list.")
        
except Exception as e:
    print(f"Error: {e}")
