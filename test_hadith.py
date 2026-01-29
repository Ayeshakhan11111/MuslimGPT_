import os
import requests
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())
HADITH_KEY = os.getenv("HADITH_API_KEY")

def search_hadith(query):
    url = f"https://hadithapi.com/api/hadiths?apiKey={HADITH_KEY}&hadithEnglish={query}"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        if data.get('status') == 200:
            # Get the list of hadiths
            hadiths = data.get('hadiths', {}).get('data', [])
            
            if hadiths:
                first = hadiths[0]
                print("✅ SUCCESS! Hadith found:")
                print(f"Book: {first.get('bookName', 'Unknown Book')}")
                print(f"Text: {first.get('hadithEnglish', 'No English text available')[:200]}...")
            else:
                print("❌ No matching hadiths found for that word.")
        else:
            print(f"❌ API Error: {data.get('message')}")
            
    except Exception as e:
        print(f"❌ Something went wrong: {e}")

search_hadith("intention")