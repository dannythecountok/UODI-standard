"""
UODI v1.2 — Python Example
Universal Omnimodal Demand Identifier
Patent Pending U.S. 63/993,355

Demonstrates: builder, parser, and CRC-16-CCITT validator.
Spec: https://github.com/dannythecountok/UODI-standard
"""

import hashlib
import base64
from dataclasses import dataclass
from typing import Optional


# ---------------------------------------------------------------------------
# CRC-16-CCITT (XModem variant)
# ---------------------------------------------------------------------------

def crc16_ccitt(data: bytes) -> int:
    """Compute CRC-16-CCITT over data. Polynomial 0x1021, init 0xFFFF."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = (crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1
        crc &= 0xFFFF
    return crc


def compute_chk4(canonical_87: str) -> str:
    """Return 4-char uppercase hex CRC-16-CCITT over the 87-char canonical payload."""
    assert len(canonical_87) == 87, f"Canonical payload must be 87 chars, got {len(canonical_87)}"
    return format(crc16_ccitt(canonical_87.encode("ascii")), "04X")


# ---------------------------------------------------------------------------
# OWNR identity hash
# ---------------------------------------------------------------------------

def ownr_from_did(did: str) -> str:
    """Encode a DID as an 8-char Base32-truncated SHA-256 hash."""
    return base64.b32encode(
        hashlib.sha256(did.encode()).digest()
    ).decode()[:8].upper()


OWNR_ANONYMOUS = "********"


# ---------------------------------------------------------------------------
# UODI dataclass
# ---------------------------------------------------------------------------

@dataclass
class UODI:
    # Block 2-9: transport semantics
    mode: str       # PASS | CARG | VALO | ANIM
    type: str       # ROAD | AIRS | SEAS | RAIL | ORBT | UNDE
    prop: str       # FRIG | HAZM | ARMD | LIVE | ****
    clas: str       # EXEC | NORM | ECON | CRIT | ****
    prio: str       # URGE | NORM | LOWP | ****
    auto: str       # FULL | REMO | HUMA | ****
    fuel: str       # ELEC | HYDR | COMB | ****
    ownr: str       # 8-char hash or ********
    # Block 10: quantity
    cant: str       # [UNIT][NNNN] e.g. P0003, K0012
    # Blocks 11-12: geospatial (16 chars each, GPF encoded)
    orig: str       # [GEOHASH_12][SIGN][ZZZ] or ????????????????
    dest: str       # [GEOHASH_12][SIGN][ZZZ] or ????????????????
    # Block 13-14: scheduling
    date: str       # DDMMYY
    wait: str       # M/H/D[XXX] e.g. M015, H006, D003
    # Tail extensions (optional, not part of CHK4)
    extensions: Optional[str] = None   # e.g. "TEMP-NEG20"

    PVER = "P120"

    def _canonical(self) -> str:
        """Build the 87-char canonical payload (blocks 1-14, no delimiters)."""
        parts = [
            self.PVER,   # 4
            self.mode,   # 4
            self.type,   # 4
            self.prop,   # 4
            self.clas,   # 4
            self.prio,   # 4
            self.auto,   # 4
            self.fuel,   # 4
            self.ownr,   # 8
            self.cant,   # 5
            self.orig,   # 16
            self.dest,   # 16
            self.date,   # 6
            self.wait,   # 4
        ]
        canonical = "".join(parts)
        assert len(canonical) == 87, f"Canonical length error: {len(canonical)}"
        return canonical

    def chk4(self) -> str:
        return compute_chk4(self._canonical())

    def encode(self) -> str:
        """Encode to wire format string."""
        blocks = [
            self.PVER, self.mode, self.type, self.prop,
            self.clas, self.prio, self.auto, self.fuel,
            self.ownr, self.cant, self.orig, self.dest,
            self.date, self.wait, self.chk4(),
        ]
        core = "-".join(blocks)
        if self.extensions:
            return f"{core}::{self.extensions}"
        return core

    @classmethod
    def decode(cls, uodi_str: str) -> "UODI":
        """Parse and validate a UODI wire format string."""
        # Split tail extensions
        extensions = None
        if "::" in uodi_str:
            core_str, ext_raw = uodi_str.split("::", 1)
            extensions = ext_raw
        else:
            core_str = uodi_str

        parts = core_str.split("-")
        if len(parts) != 15:
            raise ValueError(f"Expected 15 blocks, got {len(parts)}")

        pver = parts[0]
        if pver != "P120":
            raise ValueError(f"Unsupported version prefix: {pver}")

        canonical = "".join(parts[:14])
        if len(canonical) != 87:
            raise ValueError(f"Canonical length must be 87, got {len(canonical)}")

        expected_chk4 = compute_chk4(canonical)
        if parts[14] != expected_chk4:
            raise ValueError(
                f"CRC mismatch: expected {expected_chk4}, got {parts[14]}"
            )

        return cls(
            mode=parts[1],
            type=parts[2],
            prop=parts[3],
            clas=parts[4],
            prio=parts[5],
            auto=parts[6],
            fuel=parts[7],
            ownr=parts[8],
            cant=parts[9],
            orig=parts[10],
            dest=parts[11],
            date=parts[12],
            wait=parts[13],
            extensions=extensions,
        )

    def is_anonymous(self) -> bool:
        return self.ownr == OWNR_ANONYMOUS

    def is_destination_disclosed(self) -> bool:
        return self.dest != "????????????????"

    def __str__(self) -> str:
        return self.encode()


# ---------------------------------------------------------------------------
# Validation helper
# ---------------------------------------------------------------------------

def validate(uodi_str: str) -> bool:
    """Return True if the UODI string is structurally valid and CRC passes."""
    try:
        UODI.decode(uodi_str)
        return True
    except (ValueError, AssertionError):
        return False


# ---------------------------------------------------------------------------
# Examples
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    print("=" * 60)
    print("UODI v1.2 — Python SDK Example")
    print("=" * 60)

    # Example 1: 3 passengers, road, anonymous, 15-min SLA
    demand = UODI(
        mode="PASS",
        type="ROAD",
        prop="****",
        clas="****",
        prio="****",
        auto="****",
        fuel="****",
        ownr=OWNR_ANONYMOUS,
        cant="P0003",
        orig="6GF3V7______0000",
        dest="6GF9M2______0000",
        date="270226",
        wait="M015",
    )
    wire = demand.encode()
    print(f"\n[1] 3 passengers, road, anonymous")
    print(f"    Wire : {wire}")
    print(f"    Valid: {validate(wire)}")

    # Example 2: Cold-chain drone, 12 kg, exact 3D coordinates
    did = "did:example:drone-operator-001"
    demand2 = UODI(
        mode="VALO",
        type="AIRS",
        prop="FRIG",
        clas="CRIT",
        prio="URGE",
        auto="REMO",
        fuel="****",
        ownr=ownr_from_did(did),
        cant="K0012",
        orig="AR69Y7PGXQWT+120",
        dest="AR69Y7PVMNBQ+080",
        date="270226",
        wait="M000",
        extensions="TEMP-NEG20",
    )
    wire2 = demand2.encode()
    print(f"\n[2] Cold-chain drone, 12 kg, temp −20°C")
    print(f"    Wire : {wire2}")
    print(f"    Valid: {validate(wire2)}")

    # Example 3: LNG tanker, anonymous destination (Phase 1)
    demand3 = UODI(
        mode="CARG",
        type="SEAS",
        prop="HAZM",
        clas="NORM",
        prio="NORM",
        auto="****",
        fuel="****",
        ownr=OWNR_ANONYMOUS,
        cant="G5000",
        orig="AR69Y7PG____0000",
        dest="????????????????",
        date="270226",
        wait="D003",
        extensions="ENRG-GNGL",
    )
    wire3 = demand3.encode()
    print(f"\n[3] LNG tanker, 5000 kL, destination locked (Phase 1)")
    print(f"    Wire         : {wire3}")
    print(f"    Valid        : {validate(wire3)}")
    print(f"    Anonymous    : {demand3.is_anonymous()}")
    print(f"    Dest locked  : {not demand3.is_destination_disclosed()}")

    # Parse round-trip
    print(f"\n[Round-trip parse of example 1]")
    parsed = UODI.decode(wire)
    print(f"    mode={parsed.mode}, type={parsed.type}, cant={parsed.cant}, wait={parsed.wait}")
    print(f"    CHK4={parsed.chk4()}")

    # Tamper detection
    print(f"\n[Tamper detection]")
    tampered = wire[:-4] + "0000"
    print(f"    Tampered wire valid: {validate(tampered)}")
