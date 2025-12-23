import time


state = {"mode": "normal", "last_accept": None, "last_reject": None}


def heartbeat():
    return {**state, "ts": time.time()}