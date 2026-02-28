# UODI Two-Phase Privacy Protocol
## Deep Dive — Handshake and Identity Disclosure

**Patent Pending — U.S. Patent App. No. 63/993,355**  
**Copyright © 2026 Daniel Eduardo Placanica. All rights reserved.**

---

## Overview

UODI enables anonymous demand broadcast with deferred identity disclosure through
a two-phase protocol. The buyer commits to exact demand parameters via CHK4 in
Phase 1, then reveals identity only after bilateral agreement in Phase 2.

---

## Phase 1 — Anonymous Discovery

The demand emitter (buyer) broadcasts a UODI string with:
- `OWNR = ********` (anonymous — identity withheld)
- `DEST = ????????????????` (incognito — destination withheld)
- `ORIG` at vague precision (~±20 km) or reduced precision (~610 m)

**What operators can filter on:**
- `MODE` — transport legal framework
- `TYPE` — required infrastructure
- `CLAS` / `PRIO` — quality and urgency
- `CANT` — quantity/volume for capacity matching
- `ORIG` — approximate origin region

**What remains hidden:**
- Exact origin coordinates
- Destination
- Buyer identity (OWNR)

The CHK4 block, computed over the canonical 87-character payload, serves as a
**public cryptographic commitment** to the demand parameters. Any node can
verify the string has not been tampered with — without knowing the buyer's identity.

---

## Phase 2 — Cryptographic Handshake

Upon bilateral agreement between buyer and operator:

1. **Buyer initiates handshake** — sends exact ORIG, DEST, and full OWNR DID
2. **Operator verifies CHK4** — recomputes against disclosed values
   - If CHK4 matches: parameters are confirmed unchanged → contract proceeds
   - If CHK4 fails: parameters were tampered → handshake rejected
3. **Bilateral contract signed** — capacity reserved, transaction proceeds

### CHK4 as Commitment Token

The key insight: CHK4 is computed **before** identity is revealed. This means:

- The buyer cannot change the quantity, date, or origin after Phase 1
- The operator holds proof that the disclosed parameters match the public broadcast
- No external infrastructure (oracle, notary, registry) is needed to verify

This is the UODI tamper-evident commitment mechanism.

---

## Privacy Levels

| Phase | OWNR | ORIG | DEST | CHK4 |
|-------|------|------|------|------|
| Pre-broadcast | Hidden | Hidden | Hidden | Not yet computed |
| Phase 1 (public) | `********` | Vague/Incognito | `????????????????` | ✅ Public |
| Phase 2 (bilateral) | Disclosed | Exact | Exact | ✅ Verified |

---

## Attack Resistance

| Attack | UODI Defense |
|--------|-------------|
| Parameter tampering after broadcast | CHK4 fails on verify |
| Fake identity at handshake | OWNR DID hash must match SHA-256 |
| Price discrimination before offers | OWNR=`********` in Phase 1 |
| Destination snooping before agreement | DEST=`????????????????` in Phase 1 |
| Replay of old UODI strings | DATE+WAIT fields expire the demand |

---

## Two Adoption Paths

**Path A — UODI-native endpoint:**
Operator exposes an API that accepts UODI strings directly. Parser reads
Core blocks (MODE/TYPE/CANT/ORIG) and responds with capacity and availability.

**Path B — Via compatible demand-initiated protocol:**
A demand-initiated commerce layer aggregates across operators using UODI as
the routing index. Operators need not implement UODI natively — the protocol
layer handles translation.

---

## Implementation Notes

- Phase 1 strings are safe to broadcast publicly, store in logs, and index
- CHK4 is deterministic: same inputs always produce same output
- The vague/incognito ORIG in Phase 1 does not affect CHK4 — the buyer commits
  to the vague string, not the exact coordinates
- Exact coordinates are disclosed out-of-band (bilateral channel), not in the
  UODI string itself
- A UODI string is a demand index, not a contract — the contract lives in the
  Payload Layer

---

*Patent Pending — U.S. Patent App. No. 63/993,355*  
*© 2026 Daniel Eduardo Placanica. All Rights Reserved.*
