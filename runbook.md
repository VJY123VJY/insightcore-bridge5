# InsightBridge Runbook

This runbook provides operational procedures for deploying, monitoring, and troubleshooting InsightBridge.

## Deployment

### Local Development

1. Ensure Python 3.12+ is installed
2. Clone repository and navigate to directory
3. Create virtual environment: `python -m venv venv`
4. Activate: `source venv/bin/activate` (Windows: `venv\Scripts\activate`)
5. Install dependencies: `pip install -r requirements.txt`
6. Run: `uvicorn app.main:app --host 127.0.0.1 --port 8000`

### Docker Deployment

1. Build image: `docker build -t insightbridge .`
2. Run container: `docker run -p 8000:8000 -v $(pwd)/data:/app/data -v $(pwd)/logs:/app/logs insightbridge`

### Docker Compose

1. `docker-compose up -d`
2. Access at http://localhost:8000

## Monitoring

### Health Checks

- **Heartbeat Endpoint**: GET `/heartbeat`
  - Returns system status and timestamps
  - Check `last_accept` and `last_reject` for activity
  - Monitor `mode` for system state

### Logs

- Application logs: `logs/insightbridge.log`
- Structured JSON format for easy parsing
- Monitor for REJECT decisions and reasons

### Key Metrics

- Acceptance rate: Ratio of ACCEPT to total requests
- Rejection reasons: Most common failure modes
- Data storage: Monitor database size in `data/once.db`
- Nonce cache: Monitor `data/nonce.db` size

## Troubleshooting

### Common Issues

#### 1. Import Errors on Startup

**Symptoms:** Application fails to start with import errors

**Cause:** Missing dependencies or Python path issues

**Solution:**
```bash
pip install -r requirements.txt
# Ensure you're in the correct directory
cd /path/to/insightbridge
```

#### 2. Database Errors

**Symptoms:** Errors related to SQLite databases

**Cause:** Permission issues or corrupted databases

**Solution:**
```bash
# Check permissions
ls -la data/
# Recreate databases if corrupted
rm data/*.db
# Restart application to recreate
```

#### 3. High Rejection Rate

**Symptoms:** Most requests are rejected

**Common Causes:**
- Invalid signatures: Check HMAC calculation
- Expired tokens: Ensure JWT exp is in future
- Replay attempts: Nonces must be unique
- Unsupported protocol: Check `protocol` field

**Debug:**
```bash
# Test with demo requests
python test_api.py
# Check logs for rejection reasons
tail -f logs/insightbridge.log
```

#### 4. Signature Verification Failures

**Symptoms:** `invalid_signature` rejections

**Cause:** Mismatch between calculated and provided signature

**Debug:**
```python
# In Python REPL
import hmac, hashlib, json
payload = json.dumps(packet, separators=(',', ':'))
expected = hmac.new(b'shared-secret', payload.encode(), hashlib.sha256).hexdigest()
print("Expected:", expected)
print("Received:", signature_from_header)
```

#### 5. JWT Validation Errors

**Symptoms:** `invalid_or_expired` rejections

**Cause:** Invalid JWT token

**Debug:**
```python
import jwt
try:
    decoded = jwt.decode(token, 'shared-secret', algorithms=['HS256'], issuer='insight-sender', audience='insightbridge')
    print("Valid token:", decoded)
except Exception as e:
    print("Invalid:", e)
```

### Log Analysis

Parse logs for insights:

```bash
# Count decisions
grep '"decision"' logs/insightbridge.log | jq -r '.decision' | sort | uniq -c

# Find rejection reasons
grep '"decision": "REJECT"' logs/insightbridge.log | jq -r '.reason' | sort | uniq -c

# Recent activity
tail -20 logs/insightbridge.log
```

## Security Considerations

### Secret Management

- Never commit secrets to version control
- Use environment variables in production
- Rotate secrets periodically
- Use strong, random secrets

### Network Security

- Run behind reverse proxy (nginx, traefik)
- Enable HTTPS/TLS
- Implement rate limiting
- Monitor for suspicious patterns

### Data Protection

- Data is encrypted at rest using Fernet
- Implement backup strategy for `data/` directory
- Monitor database file sizes
- Regular security audits

## Scaling

### Performance Tuning

- Database connections: Currently single-threaded SQLite
- For high load: Consider PostgreSQL migration
- Memory usage: Monitor Python process
- Concurrent requests: Uvicorn workers

### Horizontal Scaling

- Stateless design allows multiple instances
- Shared database required for nonce cache
- Load balancer for multiple instances
- Session affinity not required

## Backup and Recovery

### Data Backup

```bash
# Backup databases
cp data/once.db data/once.db.backup
cp data/nonce.db data/nonce.db.backup

# Backup logs
tar -czf logs_backup.tar.gz logs/
```

### Recovery

1. Stop application
2. Restore database files
3. Start application
4. Verify via heartbeat endpoint

## Emergency Procedures

### Service Outage

1. Check application logs for errors
2. Verify database integrity
3. Restart service
4. If persistent, rollback to previous version

### Data Loss

1. Restore from backup
2. Verify data integrity
3. Notify stakeholders
4. Investigate root cause

## Maintenance

### Regular Tasks

- Monitor disk space
- Rotate logs
- Update dependencies
- Security patches
- Database cleanup (expired nonces)

### Updates

1. Backup current state
2. Update code
3. Test with demo requests
4. Deploy to staging
5. Monitor post-deployment
6. Rollback if issues detected
