from app.security.signature import verify_signature
from app.security.jwt import validate_jwt, JWTError
from app.security.nonce_cache import check_and_store
from app.protocol.versioning import enforce_version, ProtocolError
from app.scoring.quality import quality_score
from app.scoring.trust import trust_index, suspicion_score
from app.config import QUALITY_THRESHOLD_DEGRADED, SUSPICION_THRESHOLD_REJECT


class Reject(Exception):
    pass


def process(packet: dict, raw: bytes, signature: str, secret: bytes):
    enforce_version(packet.get("protocol"))

    validate_jwt(packet.get("token"))

    if not verify_signature(raw, signature, secret):
        raise Reject("invalid_signature")

    if not check_and_store(packet.get("nonce")):
        raise Reject("replay_detected")

    q = quality_score(packet)
    t = trust_index(q)
    s = suspicion_score(q)

    if s >= SUSPICION_THRESHOLD_REJECT:
        raise Reject("high_suspicion")

    mode = "normal" if q >= QUALITY_THRESHOLD_DEGRADED else "degraded"

    return {
        "quality": q,
        "trust": t,
        "suspicion": s,
        "mode": mode
    }
