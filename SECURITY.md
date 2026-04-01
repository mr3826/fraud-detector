# Security Policy

## Reporting a Vulnerability

**Please do not open a public issue** for a security vulnerability. Instead, please email our security team at **your-email@example.com** with:

1. Description of the vulnerability
2. Steps to reproduce (if applicable)
3. Potential impact
4. Any suggested fix

We will acknowledge receipt within 48 hours and work with you to patch the issue.

## Supported Versions

| Version | Supported          | Notes |
| ------- | ------------------ | ----- |
| 1.0.x   | ✅ Full Support    | Latest stable |
| < 1.0   | ❌ Not Supported   | Please upgrade |

## Security Updates

Security patches will be released as:
- Critical issues: ASAP with version bump (e.g., 1.0.1)
- Major issues: Within 1 week
- Minor issues: Bundled with next regular release

## Best Practices

When using Fraud Detector:

1. **Validate Inputs**: Always validate user data before passing to detector
2. **Secure Storage**: If caching results, use secure storage
3. **Access Control**: Limit access to analysis results
4. **Audit Logging**: Log all flagged users for compliance
5. **Regular Updates**: Keep library up-to-date
6. **Rate Limiting**: Implement rate limiting on analysis endpoints
7. **HTTPS Only**: Use HTTPS when exposing analysis via APIs

## Dependencies

Fraud Detector has **zero runtime dependencies**, which significantly improves security posture:

- No external API calls
- No network requests
- No file system access (except configuration)
- No database dependencies

## Data Privacy

- Analysis is performed locally
- No data is sent to external servers
- No telemetry collection
- No third-party integrations

## Compliance

Fraud Detector helps with:
- **GDPR**: Transparency in fraud detection decisions
- **CCPA**: Data analysis within user's jurisdiction
- **SOC 2**: Audit logging capabilities
- **PCI-DSS**: Local analysis for payment fraud

Ensure your implementation meets regulatory requirements for your jurisdiction.
