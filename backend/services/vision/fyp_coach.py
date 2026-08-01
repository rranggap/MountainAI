def analyze_fyp_potential(metrics):
    """
    metrics: dict containing scores for:
    hook, visual, lighting, composition, movement, subtitle, pacing
    """
    feedback = []
    
    if metrics.get("hook", 0) < 80:
        feedback.append("Hook perlu dipercepat.")
    if metrics.get("subtitle", 0) < 80:
        feedback.append("Subtitle kurang besar.")
    if metrics.get("pacing", 0) < 70:
        feedback.append("Pembuka terlalu lama.")
    if metrics.get("visual", 0) > 85:
        feedback.append("Visual sangat bagus.")
    if metrics.get("lighting", 0) > 85:
        feedback.append("Audio/Lighting bagus.")
    if metrics.get("composition", 0) < 80:
        feedback.append("Ending kurang kuat.")
        
    score = sum(metrics.values()) / len(metrics) if metrics else 0
    
    return {
        "fyp_score": round(score, 2),
        "feedback": feedback
    }