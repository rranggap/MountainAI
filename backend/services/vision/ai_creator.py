import random

def generate_content_package(video_analysis):
    """
    video_analysis: dict containing video context (e.g., 'sunrise', 'Gunung Sindoro')
    """
    topic = video_analysis.get("topic", "konten menarik")
    
    titles = [f"Keindahan {topic} yang bikin takjub", f"Rahasia {topic} terungkap", f"POV: Menikmati {topic}"] + [f"Eksplorasi {topic} #{i}" for i in range(7)]
    hooks = [f"Kamu harus lihat {topic} ini!", f"Jangan skip {topic} ini!", f"Ternyata {topic} itu...", f"Rahasia di balik {topic}", f"Siapa sangka {topic} seindah ini?"]
    captions = [f"Menikmati momen {topic}. #nature", f"Definisi {topic} sesungguhnya.", f"Siapa yang suka {topic}?", f"Petualangan {topic} hari ini.", f"Simpan video {topic} ini!"]
    hashtags = [f"#{topic.replace(' ', '')}", "#fyp", "#viral", "#nature", "#travel", "#mountain", "#adventure", "#explore", "#indonesia", "#view"] + [f"#tag{i}" for i in range(10)]
    
    return {
        "titles": titles,
        "hooks": hooks,
        "captions": captions,
        "hashtags": hashtags,
        "schedule": "Besok, 08:00 WIB",
        "thumbnail_status": "Generated"
    }