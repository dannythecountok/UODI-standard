/// UODI v1.2 — Rust Example
/// Universal Omnimodal Demand Identifier
/// Patent Pending U.S. 63/993,355
///
/// Demonstrates: builder, parser, and CRC-16-CCITT validator.
/// Spec: https://github.com/dannythecountok/UODI-standard
///
/// Run: rustc uodi_example.rs -o uodi_example && ./uodi_example
/// No external crates required.

use std::fmt;
use std::convert::TryInto;

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

const PVER: &str = "P120";
const OWNR_ANONYMOUS: &str = "********";
const DEST_LOCKED: &str = "????????????????";

// ---------------------------------------------------------------------------
// CRC-16-CCITT (XModem variant)
// Polynomial 0x1021, init 0xFFFF, no reflection
// ---------------------------------------------------------------------------

fn crc16_ccitt(data: &[u8]) -> u16 {
    let mut crc: u16 = 0xFFFF;
    for &byte in data {
        crc ^= (byte as u16) << 8;
        for _ in 0..8 {
            crc = if crc & 0x8000 != 0 {
                (crc << 1) ^ 0x1021
            } else {
                crc << 1
            };
        }
    }
    crc
}

fn compute_chk4(canonical87: &str) -> Result<String, String> {
    if canonical87.len() != 87 {
        return Err(format!(
            "Canonical payload must be 87 chars, got {}",
            canonical87.len()
        ));
    }
    let crc = crc16_ccitt(canonical87.as_bytes());
    Ok(format!("{:04X}", crc))
}

// ---------------------------------------------------------------------------
// OWNR identity hash (SHA-256 → Base32 truncated, no external crates)
// ---------------------------------------------------------------------------

fn sha256(data: &[u8]) -> [u8; 32] {
    // Pure-Rust SHA-256 (FIPS 180-4)
    const K: [u32; 64] = [
        0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
        0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
        0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
        0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
        0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
        0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
        0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
        0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2,
    ];
    let mut h: [u32; 8] = [
        0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,
        0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19,
    ];
    let bit_len = (data.len() as u64) * 8;
    let mut msg = data.to_vec();
    msg.push(0x80);
    while msg.len() % 64 != 56 { msg.push(0); }
    msg.extend_from_slice(&bit_len.to_be_bytes());

    for chunk in msg.chunks(64) {
        let mut w = [0u32; 64];
        for i in 0..16 {
            w[i] = u32::from_be_bytes(chunk[i*4..i*4+4].try_into().unwrap());
        }
        for i in 16..64 {
            let s0 = w[i-15].rotate_right(7) ^ w[i-15].rotate_right(18) ^ (w[i-15] >> 3);
            let s1 = w[i-2].rotate_right(17)  ^ w[i-2].rotate_right(19)  ^ (w[i-2] >> 10);
            w[i] = w[i-16].wrapping_add(s0).wrapping_add(w[i-7]).wrapping_add(s1);
        }
        let [mut a,mut b,mut c,mut d,mut e,mut f,mut g,mut hh] =
            [h[0],h[1],h[2],h[3],h[4],h[5],h[6],h[7]];
        for i in 0..64 {
            let s1 = e.rotate_right(6) ^ e.rotate_right(11) ^ e.rotate_right(25);
            let ch = (e & f) ^ (!e & g);
            let t1 = hh.wrapping_add(s1).wrapping_add(ch).wrapping_add(K[i]).wrapping_add(w[i]);
            let s0 = a.rotate_right(2) ^ a.rotate_right(13) ^ a.rotate_right(22);
            let maj = (a & b) ^ (a & c) ^ (b & c);
            let t2 = s0.wrapping_add(maj);
            hh=g; g=f; f=e; e=d.wrapping_add(t1);
            d=c; c=b; b=a; a=t1.wrapping_add(t2);
        }
        h[0]=h[0].wrapping_add(a); h[1]=h[1].wrapping_add(b);
        h[2]=h[2].wrapping_add(c); h[3]=h[3].wrapping_add(d);
        h[4]=h[4].wrapping_add(e); h[5]=h[5].wrapping_add(f);
        h[6]=h[6].wrapping_add(g); h[7]=h[7].wrapping_add(hh);
    }
    let mut out = [0u8; 32];
    for (i, v) in h.iter().enumerate() {
        out[i*4..i*4+4].copy_from_slice(&v.to_be_bytes());
    }
    out
}

const BASE32_ALPHABET: &[u8] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";

fn base32_encode_8(data: &[u8; 5]) -> String {
    let mut out = String::with_capacity(8);
    let mut buf: u64 = 0;
    let mut bits = 0u32;
    for &b in data.iter() {
        buf = (buf << 8) | b as u64;
        bits += 8;
        while bits >= 5 {
            bits -= 5;
            out.push(BASE32_ALPHABET[((buf >> bits) & 0x1F) as usize] as char);
        }
    }
    if bits > 0 {
        out.push(BASE32_ALPHABET[((buf << (5 - bits)) & 0x1F) as usize] as char);
    }
    out
}

fn ownr_from_did(did: &str) -> String {
    let hash = sha256(did.as_bytes());
    let first5: [u8; 5] = hash[..5].try_into().unwrap();
    base32_encode_8(&first5)
}

// ---------------------------------------------------------------------------
// UODI fields
// ---------------------------------------------------------------------------

#[derive(Debug, Clone)]
pub struct UODIFields {
    pub mode: String,
    pub utype: String,   // 'type' is reserved in Rust
    pub prop: String,
    pub clas: String,
    pub prio: String,
    pub auto: String,
    pub fuel: String,
    pub ownr: String,
    pub cant: String,
    pub orig: String,
    pub dest: String,
    pub date: String,
    pub wait: String,
    pub extensions: Option<String>,
}

#[derive(Debug)]
pub struct ParsedUODI {
    pub fields: UODIFields,
    pub chk4: String,
}

impl ParsedUODI {
    pub fn is_anonymous(&self) -> bool         { self.fields.ownr == OWNR_ANONYMOUS }
    pub fn is_destination_disclosed(&self) -> bool { self.fields.dest != DEST_LOCKED }
}

impl fmt::Display for ParsedUODI {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", build(&self.fields).unwrap_or_default())
    }
}

// ---------------------------------------------------------------------------
// Build
// ---------------------------------------------------------------------------

pub fn build(f: &UODIFields) -> Result<String, String> {
    let blocks = [
        PVER, &f.mode, &f.utype, &f.prop, &f.clas, &f.prio,
        &f.auto, &f.fuel, &f.ownr, &f.cant, &f.orig, &f.dest,
        &f.date, &f.wait,
    ];
    let canonical: String = blocks.concat();
    if canonical.len() != 87 {
        return Err(format!("Canonical length error: expected 87, got {}", canonical.len()));
    }
    let chk4 = compute_chk4(&canonical)?;
    let all_blocks: Vec<&str> = blocks.to_vec();
    let chk4_owned = chk4.clone();
    let core = {
        let mut parts: Vec<String> = all_blocks.iter().map(|s| s.to_string()).collect();
        parts.push(chk4_owned);
        parts.join("-")
    };
    Ok(match &f.extensions {
        Some(ext) => format!("{}::{}", core, ext),
        None => core,
    })
}

// ---------------------------------------------------------------------------
// Parse
// ---------------------------------------------------------------------------

pub fn parse(uodi_str: &str) -> Result<ParsedUODI, String> {
    let (core_str, extensions) = if let Some(idx) = uodi_str.find("::") {
        (&uodi_str[..idx], Some(uodi_str[idx + 2..].to_string()))
    } else {
        (uodi_str, None)
    };

    let parts: Vec<&str> = core_str.split('-').collect();
    if parts.len() != 15 {
        return Err(format!("Expected 15 blocks, got {}", parts.len()));
    }
    if parts[0] != PVER {
        return Err(format!("Unsupported version prefix: {}", parts[0]));
    }

    let canonical: String = parts[..14].concat();
    if canonical.len() != 87 {
        return Err(format!("Canonical length must be 87, got {}", canonical.len()));
    }

    let expected_chk4 = compute_chk4(&canonical)?;
    if parts[14] != expected_chk4 {
        return Err(format!("CRC mismatch: expected {}, got {}", expected_chk4, parts[14]));
    }

    Ok(ParsedUODI {
        fields: UODIFields {
            mode:  parts[1].to_string(),
            utype: parts[2].to_string(),
            prop:  parts[3].to_string(),
            clas:  parts[4].to_string(),
            prio:  parts[5].to_string(),
            auto:  parts[6].to_string(),
            fuel:  parts[7].to_string(),
            ownr:  parts[8].to_string(),
            cant:  parts[9].to_string(),
            orig:  parts[10].to_string(),
            dest:  parts[11].to_string(),
            date:  parts[12].to_string(),
            wait:  parts[13].to_string(),
            extensions,
        },
        chk4: parts[14].to_string(),
    })
}

pub fn validate(uodi_str: &str) -> bool {
    parse(uodi_str).is_ok()
}

// ---------------------------------------------------------------------------
// Examples
// ---------------------------------------------------------------------------

fn main() {
    let sep = "=".repeat(60);
    println!("{}", sep);
    println!("UODI v1.2 — Rust SDK Example");
    println!("{}", sep);

    // Example 1: 3 passengers, road, anonymous, 15-min SLA
    let wire1 = build(&UODIFields {
        mode: "PASS".into(), utype: "ROAD".into(),
        prop: "****".into(), clas: "****".into(), prio: "****".into(),
        auto: "****".into(), fuel: "****".into(),
        ownr: OWNR_ANONYMOUS.into(),
        cant: "P0003".into(),
        orig: "6GF3V7______0000".into(),
        dest: "6GF9M2______0000".into(),
        date: "270226".into(),
        wait: "M015".into(),
        extensions: None,
    }).unwrap();
    println!("\n[1] 3 passengers, road, anonymous");
    println!("    Wire : {}", wire1);
    println!("    Valid: {}", validate(&wire1));

    // Example 2: Cold-chain drone, 12 kg, exact 3D coordinates
    let wire2 = build(&UODIFields {
        mode: "VALO".into(), utype: "AIRS".into(),
        prop: "FRIG".into(), clas: "CRIT".into(), prio: "URGE".into(),
        auto: "REMO".into(), fuel: "****".into(),
        ownr: ownr_from_did("did:example:drone-operator-001"),
        cant: "K0012".into(),
        orig: "AR69Y7PGXQWT+120".into(),
        dest: "AR69Y7PVMNBQ+080".into(),
        date: "270226".into(),
        wait: "M000".into(),
        extensions: Some("TEMP-NEG20".into()),
    }).unwrap();
    println!("\n[2] Cold-chain drone, 12 kg, temp -20°C");
    println!("    Wire : {}", wire2);
    println!("    Valid: {}", validate(&wire2));

    // Example 3: LNG tanker, destination locked (Phase 1)
    let wire3 = build(&UODIFields {
        mode: "CARG".into(), utype: "SEAS".into(),
        prop: "HAZM".into(), clas: "NORM".into(), prio: "NORM".into(),
        auto: "****".into(), fuel: "****".into(),
        ownr: OWNR_ANONYMOUS.into(),
        cant: "G5000".into(),
        orig: "AR69Y7PG____0000".into(),
        dest: DEST_LOCKED.into(),
        date: "270226".into(),
        wait: "D003".into(),
        extensions: Some("ENRG-GNGL".into()),
    }).unwrap();
    let parsed3 = parse(&wire3).unwrap();
    println!("\n[3] LNG tanker, 5000 kL, destination locked (Phase 1)");
    println!("    Wire         : {}", wire3);
    println!("    Valid        : {}", validate(&wire3));
    println!("    Anonymous    : {}", parsed3.is_anonymous());
    println!("    Dest locked  : {}", !parsed3.is_destination_disclosed());

    // Round-trip parse
    println!("\n[Round-trip parse of example 1]");
    let p1 = parse(&wire1).unwrap();
    println!("    mode={}, type={}, cant={}, wait={}",
        p1.fields.mode, p1.fields.utype, p1.fields.cant, p1.fields.wait);
    println!("    CHK4={}", p1.chk4);

    // Tamper detection
    println!("\n[Tamper detection]");
    let tampered = format!("{}0000", &wire1[..wire1.len()-4]);
    println!("    Tampered wire valid: {}", validate(&tampered));
}
