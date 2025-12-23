from fastapi import FastAPI, Header, Request
from app.enforcement import process, Reject
from app.runtime.heartbeat import heartbeat, state
from app.data_store import store_data
from app.config import SECRET
import json, logging
app = FastAPI(title="InsightBridge v2.5")
logging.basicConfig(filename="logs/insightbridge.log", level=logging.INFO)

@app.get("/")
async def root():
    return {"message": "InsightBridge API"}

@app.post("/ingest")
async def ingest(req: Request, x_signature: str = Header(None)):

    raw = await req.body()

    # ✅ 1. Empty body check (fail-close)
    if not raw:
        logging.warning(json.dumps({"decision": "REJECT", "reason": "empty_body"}))
        return {"status": "rejected", "reason": "empty_body"}

    # ✅ 2. JSON validation (fail-close)
    try:
        packet = json.loads(raw)
    except json.JSONDecodeError:
        logging.warning(json.dumps({"decision": "REJECT", "reason": "invalid_json"}))
        return {"status": "rejected", "reason": "invalid_json"}

    # ✅ 3. Signature header check
    if not x_signature:
        logging.warning(json.dumps({"decision": "REJECT", "reason": "missing_signature"}))
        return {"status": "rejected", "reason": "missing_signature"}

    try:
        result = process(packet, raw, x_signature, SECRET)
        store_data(packet.get("id"), packet.get("data"))
        state["last_accept"] = packet.get("id")
        logging.info(json.dumps({"decision": "ACCEPT", **result}))
        return {"status": "accepted", **result}

    except Reject as r:
        state["last_reject"] = packet.get("id")
        logging.warning(json.dumps({"decision": "REJECT", "reason": str(r)}))
        return {"status": "rejected", "reason": str(r)}
