import jwt
from datetime import datetime
from app.config import JWT_ISSUER, JWT_AUDIENCE, SECRET


class JWTError(Exception):
    pass


def validate_jwt(token: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            SECRET,
            algorithms=["HS256"],
            issuer=JWT_ISSUER,
            audience=JWT_AUDIENCE
        )

        if payload.get("exp") < datetime.utcnow().timestamp():
            raise JWTError("expired")

        return payload

    except Exception:
        raise JWTError("invalid_or_expired")
