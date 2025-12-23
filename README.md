# InsightBridge v2.5

InsightBridge is a secure data ingestion API built with FastAPI. It validates incoming packets through multiple security layers including JWT authentication, HMAC signature verification, nonce-based replay protection, protocol versioning, and quality/trust scoring.

## Features

- **Fail-Close Security**: Multiple validation layers ensure only valid, secure data is accepted
- **JWT Authentication**: Validates JSON Web Tokens with proper issuer and audience claims
- **HMAC Signature Verification**: Ensures data integrity using HMAC-SHA256
- **Replay Protection**: Uses nonce caching to prevent replay attacks
- **Protocol Versioning**: Enforces supported protocol versions
- **Quality Scoring**: Evaluates data quality based on timeliness and completeness
- **Trust and Suspicion Scoring**: Calculates trust index and suspicion levels
- **Encrypted Data Storage**: Stores accepted data encrypted in SQLite database
- **Heartbeat Endpoint**: Provides system status and last operation timestamps

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd insightbridge
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set environment variable (optional):
```bash
export INSIGHTBRIDGE_SECRET="your-custom-secret"
```

## Usage

### Starting the Server

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The API will be available at `http://127.0.0.1:8000`

### API Endpoints

#### POST /ingest
Ingests data packets with security validation.

**Headers:**
- `x-signature`: HMAC-SHA256 signature of the request body

**Request Body:** JSON object with the following structure:
```json
{
  "protocol": "2.5",
  "token": "jwt-token-here",
  "nonce": "unique-nonce-string",
  "id": "packet-id",
  "timestamp": 1640995200.0,
  "data": {
    "key": "value"
  }
}
```

**Response (Accepted):**
```json
{
  "status": "accepted",
  "quality": 1.0,
  "trust": 1.0,
  "suspicion": 0.0,
  "mode": "normal"
}
```

**Response (Rejected):**
```json
{
  "status": "rejected",
  "reason": "reason-string"
}
```

#### GET /heartbeat
Returns system status.

**Response:**
```json
{
  "mode": "normal",
  "last_accept": "packet-id",
  "last_reject": "packet-id",
  "ts": 1640995200.0
}
```

## Testing

Run the test script to verify functionality:

```bash
python test_api.py
```

This will send a test request to the `/ingest` endpoint and print the response.

## Demo Requests

Sample request files are provided in the `demo_requests/` directory:

- `accept.json`: A valid request that should be accepted
- `reject_expired.json`: A request with an expired JWT (should be rejected)
- `reject_replay.json`: A replay of the accept request (should be rejected on second attempt)

## Security Configuration

Key security parameters can be adjusted in `app/config.py`:

- `SECRET`: HMAC secret (defaults to 'shared-secret' or `INSIGHTBRIDGE_SECRET` env var)
- `PROTOCOL_ACCEPTED`: Set of accepted protocol versions
- `JWT_ISSUER` and `JWT_AUDIENCE`: JWT validation parameters
- `TOKEN_GRACE`: Grace period for token expiration
- `NONCE_TTL_SECONDS`: Nonce expiration time
- `QUALITY_THRESHOLD_DEGRADED`: Quality score threshold for degraded mode
- `SUSPICION_THRESHOLD_REJECT`: Suspicion score threshold for rejection

## Data Storage

Accepted data is stored encrypted in `data/once.db` SQLite database.

- Table: `dataset`
- Columns: `id` (PRIMARY KEY), `encrypted_data`, `timestamp`

Nonces are cached in `data/nonce.db` to prevent replays.

## Logging

All decisions are logged to `logs/insightbridge.log` with structured JSON format:

```json
{"decision": "ACCEPT", "quality": 1.0, "trust": 1.0, "suspicion": 0.0, "mode": "normal"}
{"decision": "REJECT", "reason": "invalid_signature"}
```

## Architecture

```
app/
├── main.py              # FastAPI application and /ingest endpoint
├── config.py            # Configuration constants
├── data_store.py        # Encrypted data storage
├── enforcement.py       # Main validation logic
├── runtime/
│   └── heartbeat.py     # Heartbeat endpoint
├── security/
│   ├── signature.py     # HMAC verification
│   ├── jwt.py           # JWT validation
│   └── nonce_cache.py   # Replay protection
├── protocol/
│   └── versioning.py    # Protocol version enforcement
└── scoring/
    ├── quality.py       # Quality scoring
    └── trust.py         # Trust and suspicion calculation
```

## Development

To run tests or linting:

```bash
# Install dev dependencies if any
pip install pytest black flake8

# Run tests
pytest

# Format code
black .

# Lint
flake8
```

## License

[Add license information here]
