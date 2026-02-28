# Intellectual Property Notice
## UODI Standard v1.2 — Universal Omnimodal Demand Identifier

> This document establishes the full intellectual property status of the UODI standard.  
> It should be read alongside the [LICENSE](./LICENSE) file.

---

## ⚠️ Legal Priority

The **UODI Standard** and all associated technical specifications, algorithms,
encoding architecture, and protocol definitions are the exclusive intellectual
property of:

**Daniel Eduardo Placanica**  
República Argentina 1364, Gerli, Buenos Aires B1823MN, Argentina  
danielplacanica@gmail.com

### Established Legal Priority

| Protection | Reference | Date |
|------------|-----------|------|
| **U.S. Provisional Patent** | **U.S. Patent App. No. 63/993,355** | February 2026 |
| **Copyright Registration** | Safe Creative **2602284718909-6XLBXF** | February 2026 |
| **Trademark (in preparation)** | USPTO Class 9/42 — "UODI" | 2026 |

The filing of **U.S. Patent App. No. 63/993,355** establishes **February 2026**
as the legal priority date for all inventive elements of the UODI standard
under 35 U.S.C. §119(e). Any subsequent publication, implementation, or
standard claiming similar inventive elements is subordinate to this priority date.

---

## What Is Protected

The following elements are protected under U.S. patent law, copyright, and/or trademark:

1. **The 15-block positional encoding architecture** *(Patent Pending — U.S. Patent App. No. 63/993,355)*:
   The specific sequence, position, and width assignment of all 15 blocks constituting the UODI Core string.

2. **The Core Prefix Versioning System** (`P1xx` family):
   The method of encoding block-layout version as the first positional field, enabling forward-compatible parser design.

3. **The Geometric Precision Framework (GPF)**:
   The method of encoding three-dimensional geospatial coordinates at variable precision within a fixed-width field using geohash truncation, underscore padding, and signed altitude suffix.

4. **The Two-Phase Privacy Protocol**:
   The method of anonymous demand broadcast with CHK4-committed identity disclosure upon bilateral cryptographic agreement.

5. **The CHK4 Integrity Mechanism**:
   The specific application of CRC-16-CCITT over the 87-character canonical payload as an embedded tamper-evident commitment token.

6. **The Tail Extension Architecture** (`::` delimiter):
   The method of appending domain-specific data without affecting the integrity checksum of the immutable Core.

7. **The name "UODI"** and full designation "Universal Omnimodal Demand Identifier" *(Trademark application in preparation, USPTO Class 9/42)*.

8. **The Placanica Verified seal** (`::CERT-PLVR`):
   Issued exclusively by the Author under commercial certification license.

---

## What Is Permitted

Under the **Perpetual Attribution License**, the following uses are permitted
without additional authorization:

- ✅ Implementing the UODI encoding standard for **any purpose**, including commercial use
- ✅ Building products, platforms, and services that encode or decode UODI strings
- ✅ Publishing parsers, validators, or SDKs that process UODI strings
- ✅ Academic research, education, and non-commercial technical evaluation
- ✅ Publishing derivative specifications (`P200`, `P300`, etc.) — provided they cite UODI P120 as Core Ancestral

**Required attribution for all permitted uses:**
```
Built on UODI Standard v1.2 — Original specification by Daniel Eduardo Placanica (2026).
Patent Pending — U.S. Patent App. No. 63/993,355.
```

---

## What Is Prohibited

The following require **explicit written authorization** from the Author:

- ❌ Using the name "UODI" or "Universal Omnimodal Demand Identifier" for a competing standard
- ❌ Publishing a modified Core and presenting it as the original UODI standard
- ❌ Issuing or simulating the Placanica Verified (`::CERT-PLVR`) seal
- ❌ Incorporating the patented methods into products without a commercial patent license
- ❌ Removing or omitting the mandatory attribution notice

---

## Legal Consequences of Infringement

Unauthorized use of protected elements may constitute:

- **Patent infringement** under 35 U.S.C. §271 — injunctive relief and damages including lost profits and reasonable royalties
- **Copyright infringement** under 17 U.S.C. §501 — statutory damages up to $150,000 per work for willful infringement
- **Trademark infringement** under 15 U.S.C. §1114 upon registration — treble damages and attorney's fees

---

## Contact for Licensing

For patent licensing, commercial certification (PLVR seal),
trademark authorization, or implementation partnerships:

**Daniel Eduardo Placanica**  
danielplacanica@gmail.com  
[@O4DBmodel](https://x.com/O4DBmodel)

---

*Patent Pending — U.S. Patent App. No. 63/993,355*  
*Safe Creative: 2602284718909-6XLBXF*  
*© 2026 Daniel Eduardo Placanica. All Rights Reserved.*
