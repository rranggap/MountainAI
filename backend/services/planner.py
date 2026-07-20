from google import genai
from google.genai import types
import os
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def generate_full_package(api_key, gunung, fokus, gaya):
    client = genai.Client(api_key=api_key)
    
    # Membaca file template prompt statis dari folder prompts/
    prompt_path = os.path.join(config.BASE_DIR, "prompts", "planner.txt")
    if os.path.exists(prompt_path):
        with open(prompt_path, "r", encoding="utf-8") as f:
            base_prompt = f.read()
    else:
        base_prompt = "Buatkan paket konten TikTok lengkap tentang [GUNUNG] dengan fokus pada [FOKUS] bergaya [GAYA]."

    # Menyusun prompt dinamis
    final_prompt = base_prompt.replace("[GUNUNG]", gunung).replace("[FOKUS]", fokus).replace("[GAYA]", gaya)
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=final_prompt,
        config=types.GenerateContentConfig(temperature=0.7)
    )
    return response.text
