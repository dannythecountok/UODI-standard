"""
UODI Standard v1.2 — Reference Validator
=========================================
Patent Pending — U.S. Patent App. No. 63/993,355
Copyright (C) 2026 Daniel Eduardo Placanica. All rights reserved.

Usage:
    python uodi_validator.py
    python uodi_validator.py "P120-PASS-ROAD-..."
"""

import sys
import hashlib
import base64


# ── CRC-16-CCITT ─────────────────────────────────────────────

def crc16_ccitt(data: bytes) -> int:
    """CRC-16-CCITT, poly 0x1021, init 0xFFFF, no reflection (XModem)."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = (crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1
        crc &= 0xFFFF
    return crc


def compute_chk4(blocks_14: list) -> str:
    """Compute CHK4 from the first 14 blocks."""
    canonical = "".join(blocks_14).encode("ascii")
    if len(canonical) != 87:
        raise ValueError(f"Canonical MUST be 87 chars, got {len(canonical)}")
    return format(crc16_ccitt(canonical), "04X")


# ── OWNR ─────────────────────────────────────────────────────

def ownr_from_did(did_string: str) -> str:
    """Compute 8-char OWNR block from a DID string."""
    digest = hashlib.sha256(did_string.encode("utf-8")).digest()
    return base64.b32encode(digest).decode()[:8].upper()


# ── BLOCK WIDTHS ─────────────────────────────────────────────

BLOCK_WIDTHS = {
    "PVER": 4, "MODE": 4, "TYPE": 4, "PROP": 4,
    "CLAS": 4, "PRIO": 4, "AUTO": 4, "FUEL": 4,
    "OWNR": 8, "CANT": 5, "ORIG": 16, "DEST": 16,
    "DATE": 6, "WAIT": 4, "CHK4": 4,
}

BLOCK_NAMES = list(BLOCK_WIDTHS.keys())

VALID_VALUES = {
    "PVER": {"P120", "P100"},
    "MODE": {"PASS", "CARG", "VALO", "ANIM"},
    "TYPE": {"ROAD", "AIRS", "SEAS", "RAIL", "ORBT", "UNDE"},
    "PROP": {"FRIG", "HAZM", "ARMD", "LIVE", "****"},
    "CLAS": {"EXEC", "NORM", "ECON", "CRIT", "****"},
    "PRIO": {"URGE", "NORM", "LOWP", "****"},
    "AUTO": {"FULL", "REMO", "HUMA", "****"},
    "FUEL": {"ELEC", "HYDR", "COMB", "****"},
}


# ── VALIDATOR ────────────────────────────────────────────────

def validate_uodi(uodi: str, verbose: bool = True) -> bool:
    """
    Validate a UODI string. Returns True if valid.
    Prints detailed diagnostics if verbose=True.
    """
    errors = []
    warnings = []

    # Strip tail extensions
    core_part = uodi.split("::")[0]
    extensions = uodi.split("::")[1:] if "::" in uodi else []

    # Split on hyphen — safe because ORIG/DEST use underscore
    parts = core_part.split("-")

    if len(parts) != 15:
        errors.append(f"Expected 15 blocks, got {len(parts)}")
        _report(uodi, errors, warnings, verbose)
        return False

    named = dict(zip(BLOCK_NAMES, parts))

    # Width check
    for name, value in named.items():
        expected = BLOCK_WIDTHS[name]
        if len(value) != expected:
            errors.append(
                f"{name}: width {len(value)}, expected {expected} — value: '{value}'"
            )

    # Value check (fixed-set blocks)
    for name, valid_set in VALID_VALUES.items():
        if named[name] not in valid_set:
            errors.append(
                f"{name}: invalid value '{named[name]}' — "
                f"permitted: {sorted(valid_set)}"
            )

    # PVER → block count consistency
    if named["PVER"] == "P100" and len(parts) == 15:
        warnings.append("P100 prefix with 15 blocks — should be P120")
    if named["PVER"] == "P120" and len(parts) != 15:
        errors.append("P120 prefix requires exactly 15 blocks")

    # ORIG/DEST padding check
    for field in ("ORIG", "DEST"):
        val = named[field]
        if val != "????????????????" and "-" in val:
            errors.append(
                f"{field}: contains hyphen '-' — padding must use '_'"
            )

    # CHK4 verification (only if no width errors)
    if not errors:
        try:
            computed = compute_chk4(parts[:14])
            if computed != named["CHK4"]:
                errors.append(
                    f"CHK4 mismatch — computed: {computed}, found: {named['CHK4']}"
                )
        except ValueError as e:
            errors.append(str(e))

    # Extension warnings
    if named["MODE"] == "ANIM":
        has_spec = any(e.startswith("SPEC-") for e in extensions)
        if not has_spec:
            warnings.append("MODE=ANIM requires ::SPEC-[CODE] extension")

    if named["TYPE"] == "ORBT":
        has_traj = any(e.startswith("TRAJ-") for e in extensions)
        if not has_traj:
            warnings.append("TYPE=ORBT requires ::TRAJ-[TLE1]-[TLE2] extension")
        if named["DEST"] != "????????????????":
            warnings.append("TYPE=ORBT: DEST should be '????????????????'")

    _report(uodi, errors, warnings, verbose, named, extensions)
    return len(errors) == 0


def _report(uodi, errors, warnings, verbose, named=None, extensions=None):
    if not verbose:
        return
    print(f"\n{'='*60}")
    print(f"UODI: {uodi[:80]}{'...' if len(uodi) > 80 else ''}")
    print(f"{'='*60}")
    if named:
        for name in BLOCK_NAMES:
            print(f"  {name:4s} [{BLOCK_WIDTHS[name]:2d}] = {named[name]}")
    if extensions:
        print(f"\n  Extensions: {extensions}")
    if errors:
        print(f"\n  ❌ ERRORS ({len(errors)}):")
        for e in errors:
            print(f"     • {e}")
    if warnings:
        print(f"\n  ⚠️  WARNINGS ({len(warnings)}):")
        for w in warnings:
            print(f"     • {w}")
    if not errors:
        print(f"\n  ✅ VALID")
    print()


# ── CLI ──────────────────────────────────────────────────────

if __name__ == "__main__":
    if len(sys.argv) > 1:
        result = validate_uodi(sys.argv[1])
        sys.exit(0 if result else 1)
    else:
        # Run all canonical examples
        print("UODI Standard v1.2 — Reference Validator")
        print("Patent Pending — U.S. Patent App. No. 63/993,355")
        print("Copyright (C) 2026 Daniel Eduardo Placanica\n")

        examples = [
            ("Minimum VCI — 3 pax, Morón→Barracas",
             "P120-PASS-ROAD-****-****-****-****-****-********-P0003-"
             "6GF3V7______0000-6GF9M2______0000-270226-M015-F6DA"),

            ("Cold-chain drone, 12 kg, −20°C, exact 3D",
             "P120-VALO-AIRS-FRIG-CRIT-URGE-REMO-****-XOM6LP4Z-K0012-"
             "AR69Y7PGXQWT+120-AR69Y7PVMNBQ+080-270226-M000-FFEB::TEMP-NEG20"),

            ("Anonymous vague cargo, 50 t, incognito dest",
             "P120-CARG-ROAD-****-NORM-NORM-FULL-ELEC-********-T0050-"
             "AR69Y7______0000-????????????????-270226-H006-E121"),

            ("Executive flight, 4 pax, return",
             "P120-PASS-AIRS-****-EXEC-NORM-HUMA-****-XOM6LP4Z-P0004-"
             "AR69Y7PG____0000-????????????????-270226-H002-F7BA::SHAR-NO::RETN-YES"),

            ("Live cattle, 450 kg",
             "P120-ANIM-ROAD-LIVE-NORM-NORM-HUMA-****-********-K0450-"
             "AR69Y7______0000-????????????????-270226-H006-B185::SPEC-BOVI"),

            ("LNG tanker maritime, 5,000 kL",
             "P120-CARG-SEAS-HAZM-NORM-NORM-****-****-********-G5000-"
             "AR69Y7PG____0000-????????????????-270226-D003-8CCA::ENRG-GNGL"),

            ("Rideshare, 1 pax, urgent",
             "P120-PASS-ROAD-****-ECON-URGE-****-****-********-P0001-"
             "6GF3V7______0000-????????????????-270226-M010-844F::SHAR-YES"),
        ]

        passed = 0
        for label, uodi in examples:
            print(f"► {label}")
            result = validate_uodi(uodi)
            if result:
                passed += 1

        print(f"Results: {passed}/{len(examples)} passed")

        # OWNR demo
        print("\nOWNR demo:")
        print(f"  ownr_from_did('did:uodi:danielplacanica') = "
              f"{ownr_from_did('did:uodi:danielplacanica')}")
