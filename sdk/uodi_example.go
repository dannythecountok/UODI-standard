// UODI v1.2 — Go Example
// Universal Omnimodal Demand Identifier
// Patent Pending U.S. 63/993,355
//
// Demonstrates: builder, parser, and CRC-16-CCITT validator.
// Spec: https://github.com/dannythecountok/UODI-standard
//
// Run: go run uodi_example.go

package main

import (
	"crypto/sha256"
	"encoding/base32"
	"errors"
	"fmt"
	"strings"
)

// ---------------------------------------------------------------------------
// CRC-16-CCITT (XModem variant)
// Polynomial 0x1021, init 0xFFFF, no reflection
// ---------------------------------------------------------------------------

func crc16CCITT(data []byte) uint16 {
	var crc uint16 = 0xFFFF
	for _, b := range data {
		crc ^= uint16(b) << 8
		for i := 0; i < 8; i++ {
			if crc&0x8000 != 0 {
				crc = (crc << 1) ^ 0x1021
			} else {
				crc <<= 1
			}
		}
	}
	return crc
}

func computeCHK4(canonical87 string) (string, error) {
	if len(canonical87) != 87 {
		return "", fmt.Errorf("canonical payload must be 87 chars, got %d", len(canonical87))
	}
	crc := crc16CCITT([]byte(canonical87))
	return fmt.Sprintf("%04X", crc), nil
}

// ---------------------------------------------------------------------------
// OWNR identity hash
// ---------------------------------------------------------------------------

func ownrFromDID(did string) string {
	hash := sha256.Sum256([]byte(did))
	encoded := base32.StdEncoding.EncodeToString(hash[:])
	return strings.ToUpper(encoded[:8])
}

const (
	OWNRAnonymous = "********"
	DestLocked    = "????????????????"
	PVER          = "P120"
)

// ---------------------------------------------------------------------------
// UODIFields holds all 14 payload blocks (CHK4 is computed)
// ---------------------------------------------------------------------------

type UODIFields struct {
	Mode string // PASS | CARG | VALO | ANIM
	Type string // ROAD | AIRS | SEAS | RAIL | ORBT | UNDE
	Prop string // FRIG | HAZM | ARMD | LIVE | ****
	Clas string // EXEC | NORM | ECON | CRIT | ****
	Prio string // URGE | NORM | LOWP | ****
	Auto string // FULL | REMO | HUMA | ****
	Fuel string // ELEC | HYDR | COMB | ****
	Ownr string // 8-char hash or ********
	Cant string // [UNIT][NNNN] e.g. P0003
	Orig string // 16-char GPF encoded origin
	Dest string // 16-char GPF encoded destination or ????????????????
	Date string // DDMMYY
	Wait string // M/H/D[XXX]

	Extensions string // optional tail, e.g. "TEMP-NEG20"
}

// ---------------------------------------------------------------------------
// Build
// ---------------------------------------------------------------------------

func Build(f UODIFields) (string, error) {
	blocks := []string{
		PVER, f.Mode, f.Type, f.Prop, f.Clas, f.Prio,
		f.Auto, f.Fuel, f.Ownr, f.Cant, f.Orig, f.Dest,
		f.Date, f.Wait,
	}
	canonical := strings.Join(blocks, "")
	if len(canonical) != 87 {
		return "", fmt.Errorf("canonical length error: expected 87, got %d", len(canonical))
	}
	chk4, err := computeCHK4(canonical)
	if err != nil {
		return "", err
	}
	blocks = append(blocks, chk4)
	core := strings.Join(blocks, "-")
	if f.Extensions != "" {
		return core + "::" + f.Extensions, nil
	}
	return core, nil
}

// ---------------------------------------------------------------------------
// Parse
// ---------------------------------------------------------------------------

type ParsedUODI struct {
	UODIFields
	CHK4 string
}

func Parse(uodiStr string) (*ParsedUODI, error) {
	var extensions string
	coreStr := uodiStr

	if idx := strings.Index(uodiStr, "::"); idx != -1 {
		coreStr    = uodiStr[:idx]
		extensions = uodiStr[idx+2:]
	}

	parts := strings.Split(coreStr, "-")
	if len(parts) != 15 {
		return nil, fmt.Errorf("expected 15 blocks, got %d", len(parts))
	}
	if parts[0] != PVER {
		return nil, fmt.Errorf("unsupported version prefix: %s", parts[0])
	}

	canonical := strings.Join(parts[:14], "")
	if len(canonical) != 87 {
		return nil, errors.New("canonical length must be 87")
	}

	expectedCHK4, err := computeCHK4(canonical)
	if err != nil {
		return nil, err
	}
	if parts[14] != expectedCHK4 {
		return nil, fmt.Errorf("CRC mismatch: expected %s, got %s", expectedCHK4, parts[14])
	}

	return &ParsedUODI{
		UODIFields: UODIFields{
			Mode: parts[1], Type: parts[2], Prop: parts[3],
			Clas: parts[4], Prio: parts[5], Auto: parts[6],
			Fuel: parts[7], Ownr: parts[8], Cant: parts[9],
			Orig: parts[10], Dest: parts[11], Date: parts[12],
			Wait: parts[13], Extensions: extensions,
		},
		CHK4: parts[14],
	}, nil
}

func Validate(uodiStr string) bool {
	_, err := Parse(uodiStr)
	return err == nil
}

func (p *ParsedUODI) IsAnonymous() bool {
	return p.Ownr == OWNRAnonymous
}

func (p *ParsedUODI) IsDestinationDisclosed() bool {
	return p.Dest != DestLocked
}

// ---------------------------------------------------------------------------
// Examples
// ---------------------------------------------------------------------------

func main() {
	sep := strings.Repeat("=", 60)
	fmt.Println(sep)
	fmt.Println("UODI v1.2 — Go SDK Example")
	fmt.Println(sep)

	// Example 1: 3 passengers, road, anonymous, 15-min SLA
	wire1, err := Build(UODIFields{
		Mode: "PASS", Type: "ROAD",
		Prop: "****", Clas: "****", Prio: "****", Auto: "****", Fuel: "****",
		Ownr: OWNRAnonymous,
		Cant: "P0003",
		Orig: "6GF3V7______0000",
		Dest: "6GF9M2______0000",
		Date: "270226",
		Wait: "M015",
	})
	if err != nil {
		panic(err)
	}
	fmt.Println("\n[1] 3 passengers, road, anonymous")
	fmt.Printf("    Wire : %s\n", wire1)
	fmt.Printf("    Valid: %v\n", Validate(wire1))

	// Example 2: Cold-chain drone, 12 kg, exact 3D coordinates
	wire2, err := Build(UODIFields{
		Mode: "VALO", Type: "AIRS",
		Prop: "FRIG", Clas: "CRIT", Prio: "URGE", Auto: "REMO", Fuel: "****",
		Ownr:       ownrFromDID("did:example:drone-operator-001"),
		Cant:       "K0012",
		Orig:       "AR69Y7PGXQWT+120",
		Dest:       "AR69Y7PVMNBQ+080",
		Date:       "270226",
		Wait:       "M000",
		Extensions: "TEMP-NEG20",
	})
	if err != nil {
		panic(err)
	}
	fmt.Println("\n[2] Cold-chain drone, 12 kg, temp -20°C")
	fmt.Printf("    Wire : %s\n", wire2)
	fmt.Printf("    Valid: %v\n", Validate(wire2))

	// Example 3: LNG tanker, destination locked (Phase 1)
	wire3, err := Build(UODIFields{
		Mode: "CARG", Type: "SEAS",
		Prop: "HAZM", Clas: "NORM", Prio: "NORM", Auto: "****", Fuel: "****",
		Ownr:       OWNRAnonymous,
		Cant:       "G5000",
		Orig:       "AR69Y7PG____0000",
		Dest:       DestLocked,
		Date:       "270226",
		Wait:       "D003",
		Extensions: "ENRG-GNGL",
	})
	if err != nil {
		panic(err)
	}
	parsed3, err := Parse(wire3)
	if err != nil {
		panic(err)
	}
	fmt.Println("\n[3] LNG tanker, 5000 kL, destination locked (Phase 1)")
	fmt.Printf("    Wire         : %s\n", wire3)
	fmt.Printf("    Valid        : %v\n", Validate(wire3))
	fmt.Printf("    Anonymous    : %v\n", parsed3.IsAnonymous())
	fmt.Printf("    Dest locked  : %v\n", !parsed3.IsDestinationDisclosed())

	// Round-trip parse
	fmt.Println("\n[Round-trip parse of example 1]")
	parsed1, err := Parse(wire1)
	if err != nil {
		panic(err)
	}
	fmt.Printf("    mode=%s, type=%s, cant=%s, wait=%s\n",
		parsed1.Mode, parsed1.Type, parsed1.Cant, parsed1.Wait)
	fmt.Printf("    CHK4=%s\n", parsed1.CHK4)

	// Tamper detection
	fmt.Println("\n[Tamper detection]")
	tampered := wire1[:len(wire1)-4] + "0000"
	fmt.Printf("    Tampered wire valid: %v\n", Validate(tampered))
}
