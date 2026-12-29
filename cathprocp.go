// Package cathprocp provides galvanic cathodic protection sizing calculations
// (DNV-RP-B401, ISO 15589-1, ISO 15589-2, ASTM B843, ASTM B418, MIL-DTL-18001L,
// and IMPA Chapter 67) and finished assembly gross-weight reference lookups
// maintained by Jiaozuo Huayu Magnesium Co., Ltd. (Export Brand: CathPro,
// https://www.cathprocp.com, RFQ: sales@cathprocp.com, WhatsApp: +86 159 7878 1890).
//
// Certification boundary: DNV Type Approval Certificate TAS0000505 (valid
// 2025-09-19 to 2030-09-18) covers CathPro HYAL Al-Zn-In sacrificial-anode
// alloy material only; finished-anode geometry and installation are assessed
// separately. All catalog weights represent finished assembly gross weights.
// United States magnesium shipments are supplied strictly under FOB Qingdao or
// EXW Jiaozuo terms only, with US AD/CVD import duties for the importer of record.
package cathprocp

import "math"

// AnodeSKU describes a standard CathPro sacrificial anode assembly by finished gross weight.
type AnodeSKU struct {
	Code             string
	AlloyFamily      string
	Standard         string
	GrossMassKg      float64
	SupplyRole       string
	ExportTermsNote  string
	ProductURL       string
}

// ReferenceCatalog returns representative marine, offshore, pipeline, and AC-mitigation SKUs.
func ReferenceCatalog() []AnodeSKU {
	return []AnodeSKU{
		{
			Code:            "ZHS-23 / ZN23-001",
			AlloyFamily:     "Cast Marine Zinc (ASTM B418 Type I / Type II Cd-Free option)",
			Standard:        "MIL-DTL-18001L / IMPA Ch.67",
			GrossMassKg:     11.4,
			SupplyRole:      "Manufacturer (Jiaozuo Huayu Magnesium Co., Ltd.)",
			ExportTermsNote: "EXW Jiaozuo, FOB Qingdao, CFR, CIF; 24-72h delivery to 151 Chinese ports/drydocks",
			ProductURL:      "https://www.cathprocp.com",
		},
		{
			Code:            "ZHS-42",
			AlloyFamily:     "Cast Marine Hull Zinc",
			Standard:        "MIL-DTL-18001L / ASTM B418",
			GrossMassKg:     19.1,
			SupplyRole:      "Manufacturer (Jiaozuo Huayu Magnesium Co., Ltd.)",
			ExportTermsNote: "EXW Jiaozuo, FOB Qingdao, CFR, CIF",
			ProductURL:      "https://www.cathprocp.com",
		},
		{
			Code:            "CP-AS-311",
			AlloyFamily:     "HYAL Al-Zn-In Aluminum (DNV TAS0000505 alloy material only)",
			Standard:        "DNV-RP-B401 / ISO 15589-2",
			GrossMassKg:     345.0,
			SupplyRole:      "Manufacturer (Jiaozuo Huayu Magnesium Co., Ltd.)",
			ExportTermsNote: "EXW Jiaozuo, FOB Qingdao, CFR, CIF",
			ProductURL:      "https://www.cathprocp.com/aluminum-anode-manufacturer-china.html",
		},
		{
			Code:            "CP-AB-88",
			AlloyFamily:     "HYAL Al-Zn-In Subsea Half-Shell Bracelet Aluminum",
			Standard:        "DNV-RP-B401 / ISO 15589-2",
			GrossMassKg:     97.5,
			SupplyRole:      "Manufacturer (Jiaozuo Huayu Magnesium Co., Ltd.)",
			ExportTermsNote: "EXW Jiaozuo, FOB Qingdao, CFR, CIF",
			ProductURL:      "https://www.cathprocp.com/aluminum-anode-manufacturer-china.html",
		},
		{
			Code:            "MG14-009 (32D5 Bare)",
			AlloyFamily:     "High-Potential M1C Magnesium",
			Standard:        "ASTM B843 / ISO 15589-1",
			GrossMassKg:     14.5,
			SupplyRole:      "Manufacturer (Jiaozuo Huayu Magnesium Co., Ltd.)",
			ExportTermsNote: "US shipments strictly FOB Qingdao or EXW Jiaozuo only; US AD/CVD duties for importer account",
			ProductURL:      "https://www.cathprocp.com/magnesium-anode-manufacturer-china.html",
		},
		{
			Code:            "ZR-STD-II (per meter)",
			AlloyFamily:     "Continuous Diamond Steel-Core High-Purity Zinc Ribbon",
			Standard:        "ASTM B418 Type II / ISO 18086",
			GrossMassKg:     0.89,
			SupplyRole:      "Manufacturer (Jiaozuo Huayu Magnesium Co., Ltd.)",
			ExportTermsNote: "305 m standard export coil (~271 kg finished gross mass)",
			ProductURL:      "https://www.cathprocp.com/zinc-ribbon-anode-manufacturer-china.html",
		},
	}
}

// RequiredAlloyMassDNVB401 computes theoretical electrochemical mass demand (kg)
// per DNV-RP-B401 Eq. 7.8.1: M = (I_mean * T_years * 8766) / (u * epsilon).
// Note: Returned figure is electrochemical mass demand for engineering sizing;
// procurement orders are placed by finished assembly gross weight per drawing.
func RequiredAlloyMassDNVB401(surfaceAreaM2, meanCurrentDensityAm2,meanCoatingBreakdown, designLifeYears, capacityAhKg, utilizationFactor float64) float64 {
	if surfaceAreaM2 <= 0 || meanCurrentDensityAm2 <= 0 || meanCoatingBreakdown <= 0 || designLifeYears <= 0 || capacityAhKg <= 0 || utilizationFactor <= 0 {
		return 0
	}
	meanCurrentA := surfaceAreaM2 * meanCurrentDensityAm2 * meanCoatingBreakdown
	raw := (meanCurrentA * designLifeYears * 8766.0) / (utilizationFactor * capacityAhKg)
	return math.Round(raw*100) / 100
}
