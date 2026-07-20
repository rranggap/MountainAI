from google import genai
from google.genai import types

def fetch_live_trends(api_key):
    client = genai.Client(api_key=api_key)
    
    prompt = (
        "Lakukan riset online terkini mengenai tren konten TikTok bertema pendakian gunung dan alam bebas di Indonesia. "
        "Kamu WAJIB menuliskan seluruh laporan hasil riset ini dalam Bahasa Indonesia yang mudah dipahami kreator pemula. "
        "Berikan ringkasan berupa:\n"
        "- Jenis musik atau backsound (sound TikTok) yang sedang viral dipakai video alam di Indonesia.\n"
        "- Gunung atau destinasi alam lokal yang lagi ramai atau viral dikunjungi netizen.\n"
        "- Tren format atau gaya video (misal: transisi pakaian daki, tebak-tebakan logistik, tren tektok) yang mendominasi FYP."
    )
    
    # Mengaktifkan Google Search Grounding untuk pencarian real-time internet gratis
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[types.Tool(google_search=types.GoogleSearch())]
        )
    )
    return response.text
