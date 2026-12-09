# Security policy

This is an educational portfolio, not a production service. Do not deploy with real customer data or credentials. Report vulnerabilities privately using GitHub private vulnerability reporting if enabled; otherwise contact the owner privately. Do not include secrets in public issues.

## Controls
- No embedded credentials; use environment variables or a managed vault.
- Authenticate and authorize tenant identity before calling retrieval.
- Use least privilege, short-lived credentials and explicit egress policies.
- Review dependency and workflow changes before merging.
- Never run untrusted pull request code with privileged tokens.

## Limitations
Account MFA, branch protection, secret scanning and signed commits require owner configuration; this document does not assert they are enabled.
