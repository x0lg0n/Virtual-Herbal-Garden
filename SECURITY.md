# Security Policy

## Supported Versions

The following version of the project currently receives security updates:

| Version | Supported          |
|---------|--------------------|
| main    | ✅                 |

## Reporting a Vulnerability

If you discover a security vulnerability in this project, please do **not** open a
public issue. Instead, report it privately by emailing the maintainers.

**ℹ️  This is a CPU-only academic/research project — run it in a trusted,
 offline environment.** It does not contain authentication, so do not expose the
 backend directly to the public internet.

### Reporting flow

1. Email the project maintainers with a description of the vulnerability, affected
   component, and reproduction steps.
2. Include severity assessment and any suggested remediation if known.
3. Maintainers will acknowledge within **48 hours** and coordinate a fix.
4. Once fixed, a security advisory will be published.

## Security Considerations

- Never run the FastAPI server with `--host 0.0.0.0` on public networks.
- The `/detect` endpoint accepts arbitrary uploads — a reverse proxy with upload
  limits / content-type checks is recommended in any production deployment.
- Uploaded files are written to temporary files; ensure your temp directory is
  not world-writable.