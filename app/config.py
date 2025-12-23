from datetime import timedelta
import os

APP_NAME = "InsightBridge"
PROTOCOL_ACCEPTED = {"2.0", "2.1", "2.2", "2.3", "2.4", "2.5"}
JWT_ISSUER = "insight-sender"
JWT_AUDIENCE = "insightbridge"
TOKEN_GRACE = timedelta(minutes=2)
NONCE_TTL_SECONDS = 300
QUALITY_THRESHOLD_DEGRADED = 0.6
SUSPICION_THRESHOLD_REJECT = 0.8
SECRET = os.environ.get('INSIGHTBRIDGE_SECRET', 'shared-secret').encode()