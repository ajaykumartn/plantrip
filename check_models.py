"""
Check available Gemini models
"""
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY", "")

if not api_key:
    print("ERROR: GOOGLE_API_KEY not found!")
    exit(1)

print(f"API Key: {api_key[:20]}...")
print("\nConfiguring Gemini API...")

genai.configure(api_key=api_key)

print("\nAvailable Models:")
print("=" * 80)

for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"✓ {model.name}")
        print(f"  Display Name: {model.display_name}")
        print(f"  Description: {model.description}")
        print(f"  Supported Methods: {model.supported_generation_methods}")
        print("-" * 80)
