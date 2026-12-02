Markdown
# Frekans Kriptolojisi (Prototype)

A Python prototype modeling capsule-based data framing, time-sliced key derivation,
integrity sealing (HMAC-SHA256) with chained packet hashes, anomaly/drift detection,
automated state/frequency renewal, suspicious-source isolation, and JSON audit reporting.

> Note: This is an experimental defensive/state-simulation prototype and not a
> drop-in replacement for standardized cryptographic primitives in production systems.

## Features
- **Encapsulation & Chained Integrity:** Packs payloads with context metadata, time slices, and chained HMAC signatures.
- **Drift & Threat Response:** Detects out-of-range matrix values or unauthorized sources, repairs target indices, shifts operating frequency/seed, isolates suspicious sources, and records encrypted alert entries.
- **State Persistence & JSON Reporting:** Exports engine state and execution logs to JSON.

## Run & Test
```bash
python frekans_kriptolojisi.py
python -m unittest frekans_kriptolojisi.py