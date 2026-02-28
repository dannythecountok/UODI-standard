# UODI Standard v1.2
## Universal Omnimodal Demand Identifier

[![Version](https://img.shields.io/badge/Version-1.2-blue.svg)]()
[![Core Prefix](https://img.shields.io/badge/Core_Prefix-P120-orange.svg)]()
[![Patent Pending](https://img.shields.io/badge/Patent_Pending-U.S._63%2F993%2C355-red.svg)]()
[![Safe Creative](https://img.shields.io/badge/Safe_Creative-2602284718909--6XLBXF-green.svg)]()
[![License](https://img.shields.io/badge/License-Perpetual_Attribution-yellow.svg)](./LICENSE)

> **Patent Pending — U.S. Patent App. No. 63/993,355**  
> **Copyright © 2026 Daniel Eduardo Placanica. All rights reserved.**  
> Safe Creative: `2602284718909-6XLBXF`

---

## What is UODI?

**UODI** is a position-sensitive alphanumeric encoding standard for expressing transport demand across any infrastructure type — road, air, maritime, rail, subterranean, or orbital — in a single machine-readable string.

A UODI string answers: **what**, **how many**, **from where**, **to where**, and **when** — without revealing the buyer's exact identity or destination until a bilateral cryptographic handshake is completed.

```
P120-PASS-ROAD-****-****-****-****-****-********-P0003-6GF3V7______0000-6GF9M2______0000-270226-M015-F6DA
```
*3 passengers, road transport, Morón to Barracas, Feb 27 2026, max 15 min wait.*

---

## The Problem UODI Solves

Existing transport matching systems have three structural problems:

| Problem | Current Reality | UODI Solution |
|---------|----------------|---------------|
| **No common format** | Every operator uses proprietary APIs | One string any parser reads without prior negotiation |
| **Premature identity exposure** | Buyer reveals identity before receiving offers | Phase 1 is fully anonymous; identity released only after agreement |
| **No embedded integrity** | Modified demand strings are undetectable | CHK4 block: CRC-16-CCITT integrity in every string |

---

## Core Architecture — 15 Blocks, 91 Characters

```
P120-[MODE]-[TYPE]-[PROP]-[CLAS]-[PRIO]-[AUTO]-[FUEL]-[OWNR]-[CANT]-[ORIG]-[DEST]-[DATE]-[WAIT]-[CHK4]
```

| # | Block | Width | Values | Description |
|:-:|-------|:-----:|--------|-------------|
| 1 | **PVER** | 4 | `P120` | Version prefix — determines block layout |
| 2 | **MODE** | 4 | `PASS` `CARG` `VALO` `ANIM` | Legal transport framework |
| 3 | **TYPE** | 4 | `ROAD` `AIRS` `SEAS` `RAIL` `ORBT` `UNDE` | Infrastructure type |
| 4 | **PROP** | 4 | `FRIG` `HAZM` `ARMD` `LIVE` `****` | Physical handling |
| 5 | **CLAS** | 4 | `EXEC` `NORM` `ECON` `CRIT` `****` | Service quality tier |
| 6 | **PRIO** | 4 | `URGE` `NORM` `LOWP` `****` | Dispatch urgency |
| 7 | **AUTO** | 4 | `FULL` `REMO` `HUMA` `****` | Autonomy level |
| 8 | **FUEL** | 4 | `ELEC` `HYDR` `COMB` `****` | Energy / ESG requirement |
| 9 | **OWNR** | 8 | `[OWNR8]` or `********` | Owner DID hash or anonymous |
| 10 | **CANT** | 5 | `[UNIT][NNNN]` | Quantity / volume |
| 11 | **ORIG** | 16 | `[GH12][SIGN][ZZZ]` | Origin geospatial (GPF) |
| 12 | **DEST** | 16 | `[GH12][SIGN][ZZZ]` or `????????????????` | Destination (can be incognito) |
| 13 | **DATE** | 6 | `DDMMYY` | Target date UTC |
| 14 | **WAIT** | 4 | `M/H/D[XXX]` | Maximum wait SLA |
| 15 | **CHK4** | 4 | `[CRC16HEX]` | CRC-16-CCITT integrity check |

**Canonical length (blocks 1–14, no delimiters): 87 characters.**  
`4+4+4+4+4+4+4+4+8+5+16+16+6+4 = 87`

---

## Geometric Precision Framework (GPF)

ORIG and DEST encode 3D coordinates in exactly 16 characters: `[GEOHASH_12][SIGN][ZZZ]`

| Mode | Example | Precision | Use Case |
|------|---------|-----------|----------|
| **Exact** | `AR69Y7PGXQWT+120` | ~3.7 cm | Robotic docking, drone pad |
| **Reduced** | `AR69Y7PG____0000` | ~610 m | City block |
| **Vague** | `AR69Y7______0000` | ~±20 km | Region, pre-handshake |
| **Incognito** | `????????????????` | None | Locked until handshake |

The Z-axis (`[SIGN][ZZZ]`) encodes altitude above ground (`+`), depth below surface (`−`), or ground level (`0`) in metres — enabling drone, underground, and orbital demand in the same field.

---

## Two-Phase Privacy Protocol

```
PHASE 1 — ANONYMOUS DISCOVERY
  Buyer broadcasts UODI with OWNR=******** and DEST=????????????????
  Operators filter on MODE/TYPE/CANT/CLAS/PRIO/ORIG — no identity exposed
  CHK4 commits the demand parameters publicly

PHASE 2 — CRYPTOGRAPHIC HANDSHAKE
  Bilateral agreement reached
  Buyer discloses exact ORIG, DEST, and OWNR
  Operator verifies CHK4 — any tampered parameter fails immediately
  Contract signed
```

---

## Integrity Check (CHK4)

CRC-16-CCITT over the canonical 87-character payload (blocks 1–14, no delimiters):

```python
def crc16_ccitt(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = (crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1
        crc &= 0xFFFF
    return crc

def validate_uodi(uodi: str) -> bool:
    parts = uodi.split('-')   # safe: ORIG/DEST use _ not -
    assert len(parts) == 15
    canonical = "".join(parts[:14]).encode('ascii')
    assert len(canonical) == 87
    computed = format(crc16_ccitt(canonical), '04X')
    return computed == parts[14]
```

---

## Tail Extensions

Core is immutable. Domain data appended via `::` — does not affect CHK4.

```
[UODI-CORE]::[EXT_ID]-[DATA]::[EXT_ID]-[DATA]
```

| Extension | Example | Mandatory for |
|-----------|---------|---------------|
| `TEMP` | `::TEMP-NEG20` | `PROP=FRIG` |
| `SPEC` | `::SPEC-BOVI` | `MODE=ANIM` |
| `ENRG` | `::ENRG-GNGL` | Energy cargo |
| `SHAR` | `::SHAR-YES` / `::SHAR-NO` | Rideshare / charter |
| `RETN` | `::RETN-YES` | Return trips |
| `TRAJ` | `::TRAJ-[TLE1]-[TLE2]` | `TYPE=ORBT` |
| `CERT` | `::CERT-PLVR` | Placanica Verified (licensed) |

---

## Examples

**Cold-chain drone, 12 kg at −20°C, exact 3D coordinates:**
```
P120-VALO-AIRS-FRIG-CRIT-URGE-REMO-****-XOM6LP4Z-K0012-AR69Y7PGXQWT+120-AR69Y7PVMNBQ+080-270226-M000-FFEB::TEMP-NEG20
```

**LNG tanker maritime, 5,000 kL:**
```
P120-CARG-SEAS-HAZM-NORM-NORM-****-****-********-G5000-AR69Y7PG____0000-????????????????-270226-D003-8CCA::ENRG-GNGL
```

**Private executive flight, 4 pax, return:**
```
P120-PASS-AIRS-****-EXEC-NORM-HUMA-****-XOM6LP4Z-P0004-AR69Y7PG____0000-????????????????-270226-H002-F7BA::SHAR-NO::RETN-YES
```

**Live cattle, 450 kg:**
```
P120-ANIM-ROAD-LIVE-NORM-NORM-HUMA-****-********-K0450-AR69Y7______0000-????????????????-270226-H006-B185::SPEC-BOVI
```

More examples and a validator in [`/validator`](./validator/) and [`/examples`](./examples/).

---

## Repository Structure

```
uodi-standard/
├── README.md               ← You are here
├── LICENSE                 ← Perpetual Attribution License
├── LEGAL.md                ← Full IP Notice (Patent, Copyright, Trademark)
├── CHANGELOG.md            ← Version history
├── spec/
│   └── UODI_v1.2.md        ← Complete technical specification
├── validator/
│   └── uodi_validator.py   ← Reference validator (Python)
├── examples/
│   └── examples.py         ← All 7 canonical examples with CRC validation
└── docs/
    └── handshake_protocol.md ← Two-phase privacy protocol deep dive
```

---

## Version History

| Version | Prefix | Blocks | Changes |
|---------|:------:|:------:|---------|
| v1.0 | P100 | 14 | Initial specification |
| v1.1 | P100 | 14 | ORIG/DEST 16-char fixed; CRC canonical; OWNR algorithm; RAIL; ANIM/SPEC; ORBT |
| v1.2 | P120 | 15 | **Current.** Prefix versioning; CANT block (pos 10); `_` padding; `::SHAR`; `::RETN`; `::ENRG`; 7 CRC-validated examples |

---

## Intellectual Property

> **Patent Pending — U.S. Patent App. No. 63/993,355**  
> **Copyright © 2026 Daniel Eduardo Placanica**  
> **Safe Creative: 2602284718909-6XLBXF**

This standard is released under the **Perpetual Attribution License**.  
Free to implement for any purpose, including commercial, provided all implementations include:

> *"Built on UODI Standard v1.2 — Original specification by Daniel Eduardo Placanica (2026). Patent Pending — U.S. Patent App. No. 63/993,355."*

See [`LICENSE`](./LICENSE) and [`LEGAL.md`](./LEGAL.md) for complete terms.

The name **UODI**, the **Placanica Verified** seal (`::CERT-PLVR`), and the U.S. patent rights are reserved exclusively by the Author.

---

## Contact & Licensing

**Daniel Eduardo Placanica**    
daniel@o4db.org  
[@O4DBmodel](https://x.com/O4DBmodel)

*For patent licensing, commercial certification (PLVR seal), or implementation partnerships.*
