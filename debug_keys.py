import os
from dotenv import load_dotenv

# 1. Manually check if the file exists in the folder
if os.path.exists(".env"):
    print("✅ Found the .env file in the current folder!")
else:
    print("❌ Cannot find .env file. Are you sure it's in the right folder?")

# 2. Try to load it
load_dotenv()

# 3. Print the result
hadith_key = os.getenv("HADITH_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")

print(f"Hadith Key Loaded: {'YES' if hadith_key else 'NO'}")
print(f"Gemini Key Loaded: {'YES' if gemini_key else 'NO'}")

if hadith_key:
    print(f"Starts with: {hadith_key[:5]}...")