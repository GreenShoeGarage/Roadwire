# Security Policy

ROADWIRE processes vehicle-network and diagnostic data locally in the browser. Vehicle captures, VINs, DBC files, topology information, and exported `.roadwire` packages can be sensitive.

## Reporting a vulnerability

Do not publish a vulnerability report that contains private vehicle captures, VINs, credentials, or other sensitive data. Use a private security-reporting channel for the repository when available.

## Safety boundary

ROADWIRE is designed around passive observation and legitimate diagnostics. The normal application does not provide an arbitrary physical CAN-frame transmission path. Contributions that alter this boundary require explicit architectural and safety review.

Imported captures, DBC files, gateway messages, and other external data must be treated as untrusted input.
