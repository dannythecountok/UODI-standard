"""
UODI Standard v1.2 — Canonical Examples
=========================================
Patent Pending — U.S. Patent App. No. 63/993,355
Copyright (C) 2026 Daniel Eduardo Placanica. All rights reserved.

All CHK4 values computed with CRC-16-CCITT (poly 0x1021, init 0xFFFF).
Run this file to validate all examples.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'validator'))
from uodi_validator import validate_uodi, compute_chk4, ownr_from_did


EXAMPLES = [
    {
        "id": 1,
        "label": "Minimum VCI — 3 passengers, Morón to Barracas, max 15 min",
        "uodi":  "P120-PASS-ROAD-****-****-****-****-****-********-P0003-"
                 "6GF3V7______0000-6GF9M2______0000-270226-M015-F6DA",
        "notes": "Minimum conforming string. All optional blocks wildcarded. "
                 "Both ORIG and DEST disclosed (no privacy needed for a local trip).",
    },
    {
        "id": 2,
        "label": "Cold-chain drone, 12 kg at −20°C, exact 3D coordinates",
        "uodi":  "P120-VALO-AIRS-FRIG-CRIT-URGE-REMO-****-XOM6LP4Z-K0012-"
                 "AR69Y7PGXQWT+120-AR69Y7PVMNBQ+080-270226-M000-FFEB::TEMP-NEG20",
        "notes": "PROP=FRIG triggers mandatory ::TEMP extension. "
                 "ORIG and DEST at +120m and +080m altitude (drone pads). "
                 "WAIT=M000 = immediate dispatch. Identified owner (XOM6LP4Z).",
    },
    {
        "id": 3,
        "label": "Anonymous vague cargo, 50 metric tons, incognito destination",
        "uodi":  "P120-CARG-ROAD-****-NORM-NORM-FULL-ELEC-********-T0050-"
                 "AR69Y7______0000-????????????????-270226-H006-E121",
        "notes": "Full anonymous Phase 1 broadcast. ORIG vague (~20 km region). "
                 "DEST incognito until handshake. Electric vehicle required. "
                 "Autonomous (FULL). 6-hour SLA.",
    },
    {
        "id": 4,
        "label": "Private executive flight, 4 passengers, return trip",
        "uodi":  "P120-PASS-AIRS-****-EXEC-NORM-HUMA-****-XOM6LP4Z-P0004-"
                 "AR69Y7PG____0000-????????????????-270226-H002-F7BA"
                 "::SHAR-NO::RETN-YES",
        "notes": "EXEC class, human pilot, exclusive aircraft (::SHAR-NO), "
                 "return trip (::RETN-YES). DEST incognito. Identified owner.",
    },
    {
        "id": 5,
        "label": "Live cattle transport, 450 kg",
        "uodi":  "P120-ANIM-ROAD-LIVE-NORM-NORM-HUMA-****-********-K0450-"
                 "AR69Y7______0000-????????????????-270226-H006-B185::SPEC-BOVI",
        "notes": "MODE=ANIM requires ::SPEC-[CODE]. SPEC-BOVI = bovine cattle. "
                 "PROP=LIVE for live animal handling. Anonymous buyer.",
    },
    {
        "id": 6,
        "label": "LNG tanker maritime, 5,000 kilolitres",
        "uodi":  "P120-CARG-SEAS-HAZM-NORM-NORM-****-****-********-G5000-"
                 "AR69Y7PG____0000-????????????????-270226-D003-8CCA::ENRG-GNGL",
        "notes": "PROP=HAZM (hazardous materials). CANT=G5000 = 5,000,000 litres LNG. "
                 "::ENRG-GNGL = liquefied natural gas. 3-day SLA.",
    },
    {
        "id": 7,
        "label": "Rideshare / Uber Pool, 1 passenger, urgent",
        "uodi":  "P120-PASS-ROAD-****-ECON-URGE-****-****-********-P0001-"
                 "6GF3V7______0000-????????????????-270226-M010-844F::SHAR-YES",
        "notes": "Economy class, urgent, shared vehicle accepted (::SHAR-YES). "
                 "DEST incognito. 10-minute SLA. Anonymous rider.",
    },
]


def run_all():
    print("UODI Standard v1.2 — Canonical Examples Validation")
    print("Patent Pending — U.S. Patent App. No. 63/993,355")
    print("Copyright (C) 2026 Daniel Eduardo Placanica")
    print("=" * 60)

    passed = 0
    for ex in EXAMPLES:
        print(f"\n[{ex['id']}] {ex['label']}")
        print(f"    {ex['uodi']}")
        print(f"    Note: {ex['notes']}")
        result = validate_uodi(ex["uodi"], verbose=False)
        status = "✅ VALID" if result else "❌ INVALID"
        print(f"    {status}")
        if result:
            passed += 1

    print(f"\n{'='*60}")
    print(f"Results: {passed}/{len(EXAMPLES)} passed")

    # OWNR demo
    print(f"\nOWNR examples:")
    for did in ["did:uodi:danielplacanica", "did:uodi:test-operator"]:
        print(f"  {did!r:40s} → {ownr_from_did(did)}")


if __name__ == "__main__":
    run_all()
