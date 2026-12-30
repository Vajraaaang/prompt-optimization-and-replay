# Security and Privacy Scope

## Threat Model of the Reference Implementation

The `prompt_replay` Python package implements a mathematical sampling and verification specification for exact offline adaptive replay. Its operator interface (`purchase`, `seal`, `open_session`) demonstrates the statistical isolation contract inside a trusted Python process:

- **What is enforced by the API:** Isolated client callbacks receive only `(label, text)` and cannot inspect `Archive.cap`, remaining virtual credits `z`, consumed slot indices, or private coins through the returned callable.
- **What is NOT enforced by the API:** This library is **not** a hardened security sandbox. In a hostile multi-tenant or adversarial environment, an operator must enforce process/network isolation, input size and rate limits, timing-channel mitigation, and untrusted-output sanitization (language model completions stored in response banks should always be treated as untrusted data).

## Data Privacy and Clean-Room Release Policy

This public research repository contains **no**:
- API keys, credentials, or authentication material;
- raw third-party benchmark datasets or model weights;
- protected or unmasked confirmatory experimental outcomes;
- private operational logs, account balances, or local filesystem paths.

If you discover a security bug in the reference code or an unintended disclosure of sensitive information, please report it directly to the repository owner rather than opening a public issue containing sensitive details.
