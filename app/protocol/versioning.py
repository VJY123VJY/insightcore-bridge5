from app.config import PROTOCOL_ACCEPTED


class ProtocolError(Exception): pass




def enforce_version(v: str):
    if v not in PROTOCOL_ACCEPTED:
        raise ProtocolError(f"unsupported_version:{v}")