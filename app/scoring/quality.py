from datetime import datetime


def quality_score(packet: dict) -> float:
    score = 1.0

    if abs(datetime.utcnow().timestamp() - packet.get("timestamp", 0)) > 30:
        score -= 0.3

    required = {"id", "timestamp", "data"}
    if not required.issubset(packet.keys()):
        score -= 0.4

    return max(score, 0.0)
