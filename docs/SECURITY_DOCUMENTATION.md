# Security Documentation

## Implemented
- Password hashing: bcrypt (passlib)
- JWT access + refresh tokens (HS256), SECRET_KEY from env (ephemeral if unset — warning logged)
- Role-based authorization (farmer/expert/admin); admin endpoints require role=admin
- File upload validation: extension + PIL magic check, <=10 MB, <=20M pixels
- Rate limiting: login 5/min, forgot-password 3/min (slowapi, IP-based)
- CORS configurable via CORS_ORIGINS
- SQL injection prevention via SQLAlchemy ORM / parameterized queries
- Audit-log ready (`audit_logs` table defined; wiring in progress)

## To complete before production
- Rotate SECRET_KEY; never commit .env
- Restrict CORS_ORIGINS to known frontend domains
- Add CSRF protection for state-changing browser endpoints
- Add XSS output encoding / CSP headers
- Add HTTPS/TLS termination at the edge
- Add real audit-log writes and security monitoring
- Store secrets in a vault/env, not source
