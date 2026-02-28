# UODI Standard v1.2 — Complete Technical Specification
## Universal Omnimodal Demand Identifier

**Patent Pending — U.S. Patent App. No. 63/993,355**  
**Copyright © 2026 Daniel Eduardo Placanica. All rights reserved.**  
Safe Creative: `2602284718909-6XLBXF`

---

## 1. Abstract

The **Universal Omnimodal Demand Identifier (UODI)** is a high-density,
position-sensitive alphanumeric protocol designed to encode and transmit
transport demand across heterogeneous infrastructures without pre-integrated
middleware. It acts as a Universal Indexing Layer for Machine-to-Machine (M2M)
discovery in any logistics ecosystem.

A UODI string encodes a demand intent: it expresses *what*, *how many*,
*from where*, *to where*, and *when* — without revealing exact identity or
destination until a bilateral cryptographic handshake is completed.

UODI is transport-protocol-agnostic and may be adopted independently of
any specific commerce protocol.

---

## 2. Version Prefix Convention

The first block encodes the Core structure version, not the document version.
Parsers detect block layout before reading content.

| Prefix | Blocks | Introduced | Notes |
|:-------|:------:|:----------:|-------|
| `P100` | 14 | v1.0 / v1.1 | Without CANT block. Deprecated. |
| `P120` | 15 | v1.2 | Adds CANT at position 10. **Current.** |

Any parser reading `P120` MUST expect exactly 15 blocks. Future breaking
changes MUST increment the prefix (e.g., `P200`). A `P200` implementation
MUST cite UODI P120 as its Core Ancestral standard.

---

## 3. Technical Philosophy: Triple-Layer Stack

1. **Index Layer (UODI Core):** 15-block immutable string for routing and discovery.
2. **Payload Layer:** Associated JSON/XML with commercial terms and cargo specifics.
3. **Trust Layer (DID):** Decentralized Identity verification linked to OWNR block.

---

## 4. Core Syntax (P120) — The Protected Core

```
P120-[MODE]-[TYPE]-[PROP]-[CLAS]-[PRIO]-[AUTO]-[FUEL]-[OWNR]-[CANT]-[ORIG]-[DEST]-[DATE]-[WAIT]-[CHK4]
```

### 4.1 Block Definition Matrix

| Pos | Block | Width | Permitted Values | Description |
|:---:|-------|:-----:|-----------------|-------------|
| 1 | **PVER** | 4 | `P120` | Core version prefix |
| 2 | **MODE** | 4 | `PASS` `CARG` `VALO` `ANIM` | Legal framework |
| 3 | **TYPE** | 4 | `ROAD` `AIRS` `SEAS` `RAIL` `ORBT` `UNDE` | Infrastructure |
| 4 | **PROP** | 4 | `FRIG` `HAZM` `ARMD` `LIVE` `****` | Physical handling |
| 5 | **CLAS** | 4 | `EXEC` `NORM` `ECON` `CRIT` `****` | Service quality |
| 6 | **PRIO** | 4 | `URGE` `NORM` `LOWP` `****` | Dispatch urgency |
| 7 | **AUTO** | 4 | `FULL` `REMO` `HUMA` `****` | Autonomy level |
| 8 | **FUEL** | 4 | `ELEC` `HYDR` `COMB` `****` | Energy/ESG |
| 9 | **OWNR** | 8 | `[OWNR8]` `********` | Owner DID hash |
| 10 | **CANT** | 5 | `[UNIT][NNNN]` | Quantity/volume |
| 11 | **ORIG** | 16 | `[GH12][SIGN][ZZZ]` | Origin (GPF) |
| 12 | **DEST** | 16 | `[GH12][SIGN][ZZZ]` `????????????????` | Destination (GPF) |
| 13 | **DATE** | 6 | `DDMMYY` | Target date UTC |
| 14 | **WAIT** | 4 | `M[XXX]` `H[XXX]` `D[XXX]` | Max wait SLA |
| 15 | **CHK4** | 4 | `[CRC16HEX]` | CRC-16-CCITT checksum |

**Canonical length (blocks 1–14, no delimiters): 87 characters.**
`4+4+4+4+4+4+4+4+8+5+16+16+6+4 = 87`

### 4.2 CLAS vs PRIO Semantics

Independent signals. **CLAS** = which vehicle (quality). **PRIO** = when dispatched (urgency).
Conflict resolution belongs to the matching engine, not the protocol.

### 4.3 OWNR Block — DID Hash Truncation

8-character uppercase Base32 truncation of SHA-256 of the issuer's DID string.
Anonymous operation: exactly 8 asterisks (`********`).

```python
import hashlib, base64

def ownr_from_did(did_string: str) -> str:
    digest = hashlib.sha256(did_string.encode('utf-8')).digest()
    return base64.b32encode(digest).decode()[:8].upper()
    # "did:uodi:danielplacanica" → "XOM6LP4Z"
```

### 4.4 CANT Block — Quantity / Volume

Format: `[UNIT][NNNN]` — 1-letter unit + 4-digit zero-padded value. Width: 5.

| Unit | Meaning | Range | Example |
|:----:|---------|-------|---------|
| `P` | Passengers | 1–9999 | `P0003` = 3 pax |
| `K` | Kilograms | 1–9999 | `K0500` = 500 kg |
| `T` | Metric tons | 1–9999 | `T0050` = 50 t |
| `L` | Litres | 1–9999 | `L0800` = 800 L |
| `G` | Kilolitres (×1,000) | 1–9999 | `G5000` = 5,000,000 L |
| `U` | Units / pallets | 1–9999 | `U0012` = 12 pallets |
| `C` | Containers (TEU) | 1–9999 | `C0004` = 4 TEU |
| `*` | No preference | `*0000` | Wildcard |

---

## 5. Geometric Precision Framework (GPF)

ORIG and DEST are always exactly **16 characters**: `[GEOHASH_12][SIGN][ZZZ]`

| Component | Width | Description |
|-----------|:-----:|-------------|
| GEOHASH | 12 | Geohash (lowercase), right-padded with `_` to 12 positions |
| SIGN | 1 | `+` above ground, `-` below surface, `0` ground level |
| ZZZ | 3 | Altitude/depth in metres, zero-padded (000–999) |

> **CRITICAL:** Padding character is `_` (underscore). Hyphen `-` is reserved as
> block delimiter and MUST NOT appear inside ORIG or DEST.

### 5.1 Precision Modes

| Mode | Example | Precision | Use Case |
|------|---------|-----------|----------|
| **Exact** | `AR69Y7PGXQWT+120` | ~3.7 cm | Robotic docking, drone pad |
| **Reduced** | `AR69Y7PG____0000` | ~610 m | City block |
| **Vague** | `AR69Y7______0000` | ~±20 km | Region, pre-handshake |
| **Incognito** | `????????????????` | None | Locked until handshake |

### 5.2 Z-Axis Examples

```
AR69Y7PGXQWT+120  →  120 m above ground  (drone delivery pad)
AR69Y7PGXQWT-015  →  15 m below surface  (tunnel / mining)
AR69Y7PGXQWT0000  →  Ground level
AR69Y7______0000  →  Vague region (~20 km), ground level
????????????????  →  Full incognito until cryptographic handshake
```

---

## 6. Integrity Check (CHK4)

**Algorithm:** CRC-16-CCITT, polynomial `0x1021`, initial `0xFFFF`, no reflection (XModem).  
**Input:** blocks 1–14 concatenated without hyphens = exactly 87 ASCII characters.  
**Output:** 4-character uppercase hexadecimal.

Implementations MUST assert 87-character length before computing. Any deviation
indicates a block width error.

```python
def crc16_ccitt(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = (crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1
        crc &= 0xFFFF
    return crc

def compute_chk4(blocks_14: list) -> str:
    canonical = "".join(blocks_14).encode('ascii')
    assert len(canonical) == 87, f"Expected 87 chars, got {len(canonical)}"
    return format(crc16_ccitt(canonical), '04X')

def validate_uodi(uodi: str) -> bool:
    parts = uodi.split('-')   # safe: ORIG/DEST use _ not -
    assert len(parts) == 15
    return compute_chk4(parts[:14]) == parts[14]
```

---

## 7. Extensibility: Tail Extensions

Core is immutable. Domain data appended via `::` delimiter. Extensions do not affect CHK4.

```
[UODI-CORE]::[EXT_ID]-[DATA]::[EXT_ID]-[DATA]
```

### 7.1 Standard Extensions

| Extension | Format | Description | Required for |
|-----------|--------|-------------|-------------|
| `TEMP` | `TEMP-NEG20` | Temperature in °C | `PROP=FRIG` |
| `MASS` | `MASS-00750` | Payload mass kg, 5-digit | Optional |
| `SPEC` | `SPEC-BOVI` | Species code | `MODE=ANIM` (mandatory) |
| `ENRG` | `ENRG-GNGL` | Energy commodity | Energy cargo |
| `SHAR` | `SHAR-YES` / `SHAR-NO` | Shared vs exclusive vehicle | Optional |
| `RETN` | `RETN-NO` / `RETN-YES` / `RETN-SCH` | Return trip | Optional |
| `TRAJ` | `TRAJ-[TLE1]-[TLE2]` | Orbital trajectory (TLE) | `TYPE=ORBT` (mandatory) |
| `CERT` | `CERT-PLVR` | Placanica Verified seal | Licensed only |

### 7.2 SHAR — Shared Service

```
::SHAR-YES   accepts sharing (rideshare, bus, commercial flight)
::SHAR-NO    exclusive vehicle required (private jet, charter)
```

If absent, operator applies its default. Commercial aviation is shared by default.

### 7.3 RETN — Return Trip

```
::RETN-NO    one-way (default if absent)
::RETN-YES   return to ORIG, same conditions
::RETN-SCH   scheduled return — requires second UODI linked via Payload CHAIN-ID
```

### 7.4 ENRG — Energy Commodity

| Code | Description |
|------|-------------|
| `ENRG-CRUD` | Crude oil |
| `ENRG-GNGL` | Liquefied natural gas |
| `ENRG-HYDR` | Liquid hydrogen |
| `ENRG-FUEL` | Refined fuel |
| `ENRG-BATT` | Industrial battery units / BESS |

> Electrical energy as grid-transmitted commodity is outside UODI scope.

### 7.5 Orbital Extension (mandatory for TYPE=ORBT)

```
::TRAJ-[TLE_LINE1]-[TLE_LINE2]
```

For `TYPE=ORBT`, ORIG and DEST MUST be `????????????????`.

### 7.6 ANIM Mandatory Extension

`MODE=ANIM` MUST include `::SPEC-[CODE]`. Implementations receiving ANIM
without SPEC SHOULD treat the UODI as incomplete.

---

## 8. Minimum Viable Demand String

| Block | Required? | Reason |
|-------|-----------|--------|
| PVER | Always | Determines block layout |
| MODE | **Yes** | Defines legal framework |
| TYPE | **Yes** | Defines infrastructure to search |
| PROP–FUEL | No (`****`) | All wildcard-able |
| OWNR | No (`********`) | Anonymous operation permitted |
| CANT | **Yes** | Vehicle capacity matching |
| ORIG | **Yes** | Cannot match without origin |
| DEST | No (`????????????????`) | Can be locked until handshake |
| DATE | **Yes** | Scheduling required |
| WAIT | **Yes** | SLA definition |
| CHK4 | Always | Integrity mandatory |

**Minimum conforming example** — 3 passengers, Morón to Barracas, Feb 27 2026, max 15 min:

```
P120-PASS-ROAD-****-****-****-****-****-********-P0003-6GF3V7______0000-6GF9M2______0000-270226-M015-F6DA
```

---

## 9. Privacy and Handshake Protocol

**Phase 1 — Anonymous Discovery:**
Buyer publishes UODI with `OWNR=********` and `DEST=????????????????`.
Matching systems filter on MODE, TYPE, CLAS, PRIO, CANT, and approximate ORIG
without accessing identity or exact destination.

**Phase 2 — Cryptographic Handshake:**
Upon bilateral agreement, buyer discloses exact ORIG, DEST, and OWNR.
The original CHK4 serves as tamper-evident reference token: it binds the
disclosed identity to the exact demand parameters broadcast in Phase 1.
Any attempt to present modified parameters fails CHK4 validation.

**Two adoption paths:**
- **Direct:** Operator exposes a UODI-native endpoint.
- **Via compatible protocol:** Any demand-initiated system may aggregate
  across operators using UODI as routing index.

---

## 10. Revision History

| Version | Prefix | Blocks | Date | Changes |
|---------|:------:|:------:|------|---------|
| v1.0 | P100 | 14 | Feb 2026 | Initial specification |
| v1.1 | P100 | 14 | Feb 2026 | ORIG/DEST 16-char fixed; CRC canonical; OWNR algorithm; RAIL; ANIM/SPEC; ORBT |
| v1.2 | P120 | 15 | Feb 2026 | **Current.** Prefix versioning; CANT block; `_` padding; `::SHAR`; `::RETN`; `::ENRG`; 7 CRC-validated examples |

---

## 11. License and Intellectual Property

**Patent Pending — U.S. Patent App. No. 63/993,355**  
**Copyright © 2026 Daniel Eduardo Placanica. All rights reserved.**  
**Safe Creative: 2602284718909-6XLBXF**

This specification is released under the **Perpetual Attribution License**.
See [LICENSE](../LICENSE) and [LEGAL.md](../LEGAL.md) for complete terms.

Required attribution for all implementations:
> *"Built on UODI Standard v1.2 — Original specification by Daniel Eduardo Placanica (2026).
> Patent Pending — U.S. Patent App. No. 63/993,355."*
