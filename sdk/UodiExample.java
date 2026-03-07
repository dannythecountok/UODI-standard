/**
 * UODI v1.2 — Java Example
 * Universal Omnimodal Demand Identifier
 * Patent Pending U.S. 63/993,355
 *
 * Demonstrates: builder, parser, and CRC-16-CCITT validator.
 * Spec: https://github.com/dannythecountok/UODI-standard
 *
 * Compile: javac UodiExample.java
 * Run:     java UodiExample
 *
 * No external dependencies required (Java 11+).
 */

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.Base64;

public class UodiExample {

    // -----------------------------------------------------------------------
    // Constants
    // -----------------------------------------------------------------------

    public static final String PVER           = "P120";
    public static final String OWNR_ANONYMOUS = "********";
    public static final String DEST_LOCKED    = "????????????????";

    // -----------------------------------------------------------------------
    // CRC-16-CCITT (XModem variant)
    // Polynomial 0x1021, init 0xFFFF, no reflection
    // -----------------------------------------------------------------------

    public static int crc16CCITT(byte[] data) {
        int crc = 0xFFFF;
        for (byte b : data) {
            crc ^= (b & 0xFF) << 8;
            for (int i = 0; i < 8; i++) {
                crc = (crc & 0x8000) != 0 ? ((crc << 1) ^ 0x1021) : (crc << 1);
                crc &= 0xFFFF;
            }
        }
        return crc;
    }

    public static String computeCHK4(String canonical87) {
        if (canonical87.length() != 87) {
            throw new IllegalArgumentException(
                "Canonical payload must be 87 chars, got " + canonical87.length());
        }
        int crc = crc16CCITT(canonical87.getBytes(StandardCharsets.US_ASCII));
        return String.format("%04X", crc);
    }

    // -----------------------------------------------------------------------
    // OWNR identity hash
    // -----------------------------------------------------------------------

    public static String ownrFromDid(String did) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] hash = digest.digest(did.getBytes(StandardCharsets.UTF_8));
            // Base32 encode (RFC 4648, no padding) then take first 8 chars
            String b32 = Base64.getEncoder().encodeToString(hash)
                .replace("+", "A").replace("/", "B").replace("=", "");
            // Simple Base32 via re-encoding the first 5 bytes (40 bits = 8 Base32 chars)
            return base32Encode(Arrays.copyOf(hash, 5)).toUpperCase().substring(0, 8);
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }

    private static final String BASE32_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";

    private static String base32Encode(byte[] data) {
        StringBuilder sb = new StringBuilder();
        int buffer = 0, bitsLeft = 0;
        for (byte b : data) {
            buffer = (buffer << 8) | (b & 0xFF);
            bitsLeft += 8;
            while (bitsLeft >= 5) {
                bitsLeft -= 5;
                sb.append(BASE32_ALPHABET.charAt((buffer >> bitsLeft) & 0x1F));
            }
        }
        if (bitsLeft > 0) {
            buffer <<= (5 - bitsLeft);
            sb.append(BASE32_ALPHABET.charAt(buffer & 0x1F));
        }
        return sb.toString();
    }

    // -----------------------------------------------------------------------
    // UODI Fields (immutable record-style)
    // -----------------------------------------------------------------------

    public static class UODIFields {
        public final String mode, type, prop, clas, prio, auto, fuel, ownr;
        public final String cant, orig, dest, date, wait;
        public final String extensions;

        public UODIFields(String mode, String type, String prop, String clas,
                          String prio, String auto, String fuel, String ownr,
                          String cant, String orig, String dest,
                          String date, String wait, String extensions) {
            this.mode = mode; this.type = type; this.prop = prop; this.clas = clas;
            this.prio = prio; this.auto = auto; this.fuel = fuel; this.ownr = ownr;
            this.cant = cant; this.orig = orig; this.dest = dest;
            this.date = date; this.wait = wait; this.extensions = extensions;
        }
    }

    // -----------------------------------------------------------------------
    // Build
    // -----------------------------------------------------------------------

    public static String build(UODIFields f) {
        String[] blocks = {
            PVER, f.mode, f.type, f.prop, f.clas, f.prio,
            f.auto, f.fuel, f.ownr, f.cant, f.orig, f.dest, f.date, f.wait
        };
        String canonical = String.join("", blocks);
        if (canonical.length() != 87) {
            throw new IllegalArgumentException(
                "Canonical length error: expected 87, got " + canonical.length());
        }
        String chk4 = computeCHK4(canonical);
        String core = String.join("-", blocks) + "-" + chk4;
        return (f.extensions != null && !f.extensions.isEmpty())
            ? core + "::" + f.extensions
            : core;
    }

    // -----------------------------------------------------------------------
    // Parsed result
    // -----------------------------------------------------------------------

    public static class ParsedUODI {
        public final UODIFields fields;
        public final String chk4;

        public ParsedUODI(UODIFields fields, String chk4) {
            this.fields = fields;
            this.chk4 = chk4;
        }

        public boolean isAnonymous()            { return OWNR_ANONYMOUS.equals(fields.ownr); }
        public boolean isDestinationDisclosed() { return !DEST_LOCKED.equals(fields.dest); }
    }

    // -----------------------------------------------------------------------
    // Parse
    // -----------------------------------------------------------------------

    public static ParsedUODI parse(String uodiStr) {
        String extensions = null;
        String coreStr = uodiStr;

        int extIdx = uodiStr.indexOf("::");
        if (extIdx != -1) {
            coreStr    = uodiStr.substring(0, extIdx);
            extensions = uodiStr.substring(extIdx + 2);
        }

        String[] parts = coreStr.split("-", -1);
        if (parts.length != 15) {
            throw new IllegalArgumentException("Expected 15 blocks, got " + parts.length);
        }
        if (!PVER.equals(parts[0])) {
            throw new IllegalArgumentException("Unsupported version prefix: " + parts[0]);
        }

        String canonical = String.join("", Arrays.copyOf(parts, 14));
        if (canonical.length() != 87) {
            throw new IllegalArgumentException("Canonical length must be 87");
        }

        String expectedCHK4 = computeCHK4(canonical);
        if (!expectedCHK4.equals(parts[14])) {
            throw new IllegalArgumentException(
                "CRC mismatch: expected " + expectedCHK4 + ", got " + parts[14]);
        }

        UODIFields f = new UODIFields(
            parts[1], parts[2], parts[3], parts[4], parts[5], parts[6],
            parts[7], parts[8], parts[9], parts[10], parts[11], parts[12],
            parts[13], extensions
        );
        return new ParsedUODI(f, parts[14]);
    }

    public static boolean validate(String uodiStr) {
        try { parse(uodiStr); return true; }
        catch (Exception e) { return false; }
    }

    // -----------------------------------------------------------------------
    // Examples
    // -----------------------------------------------------------------------

    public static void main(String[] args) {
        String sep = "=".repeat(60);
        System.out.println(sep);
        System.out.println("UODI v1.2 — Java SDK Example");
        System.out.println(sep);

        // Example 1: 3 passengers, road, anonymous, 15-min SLA
        String wire1 = build(new UODIFields(
            "PASS", "ROAD", "****", "****", "****", "****", "****",
            OWNR_ANONYMOUS, "P0003",
            "6GF3V7______0000", "6GF9M2______0000",
            "270226", "M015", null
        ));
        System.out.println("\n[1] 3 passengers, road, anonymous");
        System.out.println("    Wire : " + wire1);
        System.out.println("    Valid: " + validate(wire1));

        // Example 2: Cold-chain drone, 12 kg, exact 3D coordinates
        String wire2 = build(new UODIFields(
            "VALO", "AIRS", "FRIG", "CRIT", "URGE", "REMO", "****",
            ownrFromDid("did:example:drone-operator-001"), "K0012",
            "AR69Y7PGXQWT+120", "AR69Y7PVMNBQ+080",
            "270226", "M000", "TEMP-NEG20"
        ));
        System.out.println("\n[2] Cold-chain drone, 12 kg, temp -20°C");
        System.out.println("    Wire : " + wire2);
        System.out.println("    Valid: " + validate(wire2));

        // Example 3: LNG tanker, destination locked (Phase 1)
        String wire3 = build(new UODIFields(
            "CARG", "SEAS", "HAZM", "NORM", "NORM", "****", "****",
            OWNR_ANONYMOUS, "G5000",
            "AR69Y7PG____0000", DEST_LOCKED,
            "270226", "D003", "ENRG-GNGL"
        ));
        ParsedUODI parsed3 = parse(wire3);
        System.out.println("\n[3] LNG tanker, 5000 kL, destination locked (Phase 1)");
        System.out.println("    Wire         : " + wire3);
        System.out.println("    Valid        : " + validate(wire3));
        System.out.println("    Anonymous    : " + parsed3.isAnonymous());
        System.out.println("    Dest locked  : " + !parsed3.isDestinationDisclosed());

        // Round-trip parse
        System.out.println("\n[Round-trip parse of example 1]");
        ParsedUODI p1 = parse(wire1);
        System.out.printf("    mode=%s, type=%s, cant=%s, wait=%s%n",
            p1.fields.mode, p1.fields.type, p1.fields.cant, p1.fields.wait);
        System.out.println("    CHK4=" + p1.chk4);

        // Tamper detection
        System.out.println("\n[Tamper detection]");
        String tampered = wire1.substring(0, wire1.length() - 4) + "0000";
        System.out.println("    Tampered wire valid: " + validate(tampered));
    }
}
