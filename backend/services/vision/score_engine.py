def calculate_overall_score(metrics):
    """
    metrics: dict containing scores for:
    hook, visual, lighting, composition, movement, subtitle
    """
    weights = {
        "hook": 0.25,
        "visual": 0.20,
        "lighting": 0.15,
        "composition": 0.15,
        "movement": 0.15,
        "subtitle": 0.10
    }
    
    overall = sum(metrics.get(k, 0) * weights[k] for k in weights)
    
    return {
        "scores": metrics,
        "overall": round(overall, 2)
    }