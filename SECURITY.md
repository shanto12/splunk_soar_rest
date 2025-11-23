# Security Policy

## Supported Versions

We release patches for security vulnerabilities for the following versions:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, please report them via email to the repository maintainers. You should receive a response within 48 hours.

Please include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

## Security Best Practices

### Credentials Management
- **Never commit `.env` files** - These contain sensitive credentials
- Use environment variables for all sensitive data
- Rotate tokens regularly
- Use read-only tokens when possible

### API Token Security
- Store SOAR automation tokens securely
- Use separate tokens for different environments (dev/staging/prod)
- Enable read-only mode for diagnostic operations
- Implement token rotation policies

### SSL/TLS
- Always use HTTPS for production SOAR instances
- Only disable SSL verification (`SOAR_VERIFY_SSL=false`) in development/testing
- Use valid SSL certificates in production

### Rate Limiting
- Configure appropriate rate limits to avoid overwhelming SOAR instance
- Use exponential backoff for retries
- Monitor API usage patterns

### Web GUI Security
- Run web server behind reverse proxy in production
- Implement authentication for web interface
- Use HTTPS for web server
- Sanitize all user inputs
- Implement CORS policies appropriately

### Dependencies
- Regularly update dependencies: `pip install --upgrade -r requirements.txt`
- Monitor for security advisories
- Use virtual environments to isolate dependencies

## Known Security Considerations

### Read-Only Mode
The library includes a read-only mode (`read_only=True`) that prevents all write operations. This is recommended for:
- Diagnostic operations
- Reporting and analysis
- Testing and development
- Untrusted environments

### AI API Keys
When using AI diagnostics features:
- Store AI API keys securely (use environment variables)
- Monitor AI API usage and costs
- Implement rate limiting for AI calls
- Review AI-generated content before acting on it

## Disclosure Policy

When we receive a security bug report, we will:
1. Confirm the problem and determine affected versions
2. Audit code to find similar problems
3. Prepare fixes for all supported versions
4. Release patches as soon as possible

## Comments on This Policy

If you have suggestions on how this process could be improved, please submit a pull request.
