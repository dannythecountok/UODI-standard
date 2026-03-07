# Changelog — UODI Standard

All notable changes to the UODI specification are documented here.

Patent Pending — U.S. Patent App. No. 63/993,355  
© 2026 Daniel Eduardo Placanica. All Rights Reserved.

---

## [v1.2.1] — March 2026 — Administrative update

### Changed
- USPTO Provisional Patent Application No. **63/993,355** confirmed (filed February 28, 2026).
- Safe Creative registration **2602284718909** confirmed (February 2026).
- Zenodo DOI **10.5281/zenodo.18817254** assigned.
- Public contact updated to **daniel@o4db.org**.
- Website published at **o4db.org/uodi**.
- Physical address removed from public-facing files.
- 10 canonical test vectors added to README (including 5 international examples with verified CHK4s).
- SDK examples added: Python, Go, Node.js, Java, Rust — all zero-dependency, all verified.

---

## [v1.2] — February 2026 — Core Prefix P120 — **Current**

### Added
- **Core Prefix Versioning**: First block encodes block-layout version (`P120`).
  Parsers detect layout before reading content. Future breaking changes increment prefix.
- **CANT block** at position 10 (width 5): `[UNIT][NNNN]` — quantity/volume encoding.
  Units: `P` (passengers), `K` (kg), `T` (tons), `L` (litres), `G` (kilolitres),
  `U` (pallets), `C` (TEU), `*` (wildcard).
- **`::SHAR` extension**: `SHAR-YES` / `SHAR-NO` — shared vs. exclusive vehicle.
- **`::RETN` extension**: `RETN-NO` / `RETN-YES` / `RETN-SCH` — return trip encoding.
- **`::ENRG` extension**: Energy commodity codes (`CRUD`, `GNGL`, `HYDR`, `FUEL`, `BATT`).
- **`M000` clarification**: WAIT=M000 means immediate dispatch with zero tolerance.
- All 7 canonical examples validated with live CRC-16-CCITT computation.

### Changed
- **ORIG/DEST padding**: Underscore `_` replaces hyphen `-` as geohash padding character.
  Hyphen is reserved exclusively as block delimiter — eliminates parsing ambiguity.
- Working Group model removed. Author is sole certification and standard authority.
- Block count: 14 → 15 (CANT insertion at position 10, shifting ORIG–CHK4 to 11–15).

### Deprecated
- `P100` prefix (14-block layout). Parsers must still support P100 for legacy strings.

---

## [v1.1] — February 2026 — Core Prefix P100

### Added
- **ORIG/DEST fixed width**: Both blocks standardized to exactly 16 characters.
- **CRC canonical definition**: Blocks 1–14 concatenated without hyphens = 87 chars.
  Implementations must assert this length before computing CHK4.
- **OWNR algorithm**: SHA-256 → Base32 truncation to 8 uppercase characters.
- **DATE format**: Standardized to `DDMMYY` (century assumed 20xx).
- **RAIL**: Added as TYPE value for rail infrastructure.
- **ANIM/SPEC formalization**: `MODE=ANIM` requires `::SPEC-[CODE]` extension.
- **ORBT tail**: `TYPE=ORBT` requires `::TRAJ-[TLE1]-[TLE2]`. ORIG/DEST must be incognito.
- **CLAS vs PRIO semantics**: Formally separated as independent signals.

---

## [v1.0] — February 2026 — Core Prefix P100 — *Initial*

### Established
- 14-block positional encoding architecture.
- Modes: `PASS`, `CARG`, `VALO`, `ANIM`.
- Infrastructure types: `ROAD`, `AIRS`, `SEAS`, `UNDE`.
- Physical handling: `FRIG`, `HAZM`, `ARMD`, `LIVE`.
- Service classes: `EXEC`, `NORM`, `ECON`, `CRIT`.
- Priority levels: `URGE`, `NORM`, `LOWP`.
- Autonomy levels: `FULL`, `REMO`, `HUMA`.
- Fuel types: `ELEC`, `HYDR`, `COMB`.
- OWNR block (8-char DID hash or anonymous wildcard).
- ORIG/DEST geospatial blocks with Z-axis encoding.
- CHK4 integrity block (CRC-16-CCITT).
- `::TEMP` and `::MASS` tail extensions.
- Geometric Precision Framework (GPF): exact / reduced / vague / incognito modes.
- Two-Phase Privacy Protocol: anonymous Phase 1, cryptographic Phase 2.
