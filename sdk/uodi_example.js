/**
 * UODI v1.2 — Node.js Example
 * Universal Omnimodal Demand Identifier
 * Patent Pending U.S. 63/993,355
 *
 * Demonstrates: builder, parser, and CRC-16-CCITT validator.
 * Spec: https://github.com/dannythecountok/UODI-standard
 *
 * No external dependencies required.
 */

"use strict";

const crypto = require("crypto");

// ---------------------------------------------------------------------------
// CRC-16-CCITT (XModem variant)
// Polynomial 0x1021, init 0xFFFF, no reflection
// ---------------------------------------------------------------------------

function crc16ccitt(data) {
  let crc = 0xffff;
  for (let i = 0; i < data.length; i++) {
    crc ^= data[i] << 8;
    for (let j = 0; j < 8; j++) {
      crc = crc & 0x8000 ? ((crc << 1) ^ 0x1021) : (crc << 1);
      crc &= 0xffff;
    }
  }
  return crc;
}

function computeChk4(canonical87) {
  if (canonical87.length !== 87) {
    throw new Error(`Canonical payload must be 87 chars, got ${canonical87.length}`);
  }
  const bytes = Buffer.from(canonical87, "ascii");
  return crc16ccitt(bytes).toString(16).toUpperCase().padStart(4, "0");
}

// ---------------------------------------------------------------------------
// OWNR identity hash
// ---------------------------------------------------------------------------

function ownrFromDid(did) {
  const hash = crypto.createHash("sha256").update(did, "utf8").digest();
  return hash.toString("base64url").toUpperCase().slice(0, 8);
}

const OWNR_ANONYMOUS = "********";
const DEST_LOCKED    = "????????????????";
const PVER           = "P120";

// ---------------------------------------------------------------------------
// UODI builder
// ---------------------------------------------------------------------------

function buildUodi({
  mode, type, prop, clas, prio, auto, fuel, ownr,
  cant, orig, dest, date, wait,
  extensions = null,
}) {
  const blocks = [PVER, mode, type, prop, clas, prio, auto, fuel, ownr, cant, orig, dest, date, wait];
  const canonical = blocks.join("");
  if (canonical.length !== 87) {
    throw new Error(`Canonical payload length error: expected 87, got ${canonical.length}`);
  }
  const chk4 = computeChk4(canonical);
  blocks.push(chk4);
  const core = blocks.join("-");
  return extensions ? `${core}::${extensions}` : core;
}

// ---------------------------------------------------------------------------
// UODI parser
// ---------------------------------------------------------------------------

function parseUodi(uodiStr) {
  let extensions = null;
  let coreStr = uodiStr;

  const extIdx = uodiStr.indexOf("::");
  if (extIdx !== -1) {
    coreStr     = uodiStr.slice(0, extIdx);
    extensions  = uodiStr.slice(extIdx + 2);
  }

  const parts = coreStr.split("-");
  if (parts.length !== 15) {
    throw new Error(`Expected 15 blocks, got ${parts.length}`);
  }

  if (parts[0] !== PVER) {
    throw new Error(`Unsupported version prefix: ${parts[0]}`);
  }

  const canonical = parts.slice(0, 14).join("");
  if (canonical.length !== 87) {
    throw new Error(`Canonical length must be 87, got ${canonical.length}`);
  }

  const expectedChk4 = computeChk4(canonical);
  if (parts[14] !== expectedChk4) {
    throw new Error(`CRC mismatch: expected ${expectedChk4}, got ${parts[14]}`);
  }

  return {
    pver: parts[0],
    mode: parts[1],
    type: parts[2],
    prop: parts[3],
    clas: parts[4],
    prio: parts[5],
    auto: parts[6],
    fuel: parts[7],
    ownr: parts[8],
    cant: parts[9],
    orig: parts[10],
    dest: parts[11],
    date: parts[12],
    wait: parts[13],
    chk4: parts[14],
    extensions,
    isAnonymous:           () => parts[8] === OWNR_ANONYMOUS,
    isDestinationDisclosed: () => parts[11] !== DEST_LOCKED,
  };
}

// ---------------------------------------------------------------------------
// Validation helper
// ---------------------------------------------------------------------------

function validate(uodiStr) {
  try {
    parseUodi(uodiStr);
    return true;
  } catch {
    return false;
  }
}

// ---------------------------------------------------------------------------
// Examples
// ---------------------------------------------------------------------------

console.log("=".repeat(60));
console.log("UODI v1.2 — Node.js SDK Example");
console.log("=".repeat(60));

// Example 1: 3 passengers, road, anonymous, 15-min SLA
const wire1 = buildUodi({
  mode: "PASS", type: "ROAD",
  prop: "****", clas: "****", prio: "****", auto: "****", fuel: "****",
  ownr: OWNR_ANONYMOUS,
  cant: "P0003",
  orig: "6GF3V7______0000",
  dest: "6GF9M2______0000",
  date: "270226",
  wait: "M015",
});
console.log("\n[1] 3 passengers, road, anonymous");
console.log(`    Wire : ${wire1}`);
console.log(`    Valid: ${validate(wire1)}`);

// Example 2: Cold-chain drone, 12 kg, exact 3D coordinates
const wire2 = buildUodi({
  mode: "VALO", type: "AIRS",
  prop: "FRIG", clas: "CRIT", prio: "URGE", auto: "REMO", fuel: "****",
  ownr: ownrFromDid("did:example:drone-operator-001"),
  cant: "K0012",
  orig: "AR69Y7PGXQWT+120",
  dest: "AR69Y7PVMNBQ+080",
  date: "270226",
  wait: "M000",
  extensions: "TEMP-NEG20",
});
console.log("\n[2] Cold-chain drone, 12 kg, temp -20°C");
console.log(`    Wire : ${wire2}`);
console.log(`    Valid: ${validate(wire2)}`);

// Example 3: LNG tanker, destination locked (Phase 1)
const wire3 = buildUodi({
  mode: "CARG", type: "SEAS",
  prop: "HAZM", clas: "NORM", prio: "NORM", auto: "****", fuel: "****",
  ownr: OWNR_ANONYMOUS,
  cant: "G5000",
  orig: "AR69Y7PG____0000",
  dest: DEST_LOCKED,
  date: "270226",
  wait: "D003",
  extensions: "ENRG-GNGL",
});
const parsed3 = parseUodi(wire3);
console.log("\n[3] LNG tanker, 5000 kL, destination locked (Phase 1)");
console.log(`    Wire         : ${wire3}`);
console.log(`    Valid        : ${validate(wire3)}`);
console.log(`    Anonymous    : ${parsed3.isAnonymous()}`);
console.log(`    Dest locked  : ${!parsed3.isDestinationDisclosed()}`);

// Round-trip parse
console.log("\n[Round-trip parse of example 1]");
const parsed1 = parseUodi(wire1);
console.log(`    mode=${parsed1.mode}, type=${parsed1.type}, cant=${parsed1.cant}, wait=${parsed1.wait}`);
console.log(`    CHK4=${parsed1.chk4}`);

// Tamper detection
console.log("\n[Tamper detection]");
const tampered = wire1.slice(0, -4) + "0000";
console.log(`    Tampered wire valid: ${validate(tampered)}`);
