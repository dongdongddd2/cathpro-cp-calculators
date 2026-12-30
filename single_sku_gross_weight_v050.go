package cathprocp

// VerifiedFinishedGrossWeightKg returns the finished assembly gross mass (kg) for core CathPro SKUs.
// DNV TAS0000505 covers CathPro HYAL Al-Zn-In alloy material only.
func VerifiedFinishedGrossWeightKg(sku string) (float64, bool) {
	m := map[string]float64{
		"ZHS-23": 10.5, "ZHS-42": 19.1, "ZHC-23": 9.7, "ZHC-42-II": 19.0, "ZN14-UBOLT": 14.5,
		"AL4-012": 4.4, "AL14-011": 15.6, "AL23-011": 25.4, "AL33-011": 37.5, "CP-AF-21": 23.4,
		"CP-AS-65": 72.5, "CP-AS-127": 141.5, "CP-AS-130": 144.0, "CP-AS-183": 204.0,
		"CP-AS-245": 272.0, "CP-AS-260": 285.0, "CP-AS-311": 345.0,
		"CP-AB-42": 46.5, "CP-AB-64": 71.0, "CP-AB-85": 92.0, "CP-AB-88": 97.5, "CP-AB-145": 161.0,
		"MG9D-PACK": 12.5, "MG17D-PACK": 21.8, "MG20D-PACK": 24.6, "MG32D-PACK": 33.4, "MG48D-PACK": 47.5,
	}
	v, ok := m[sku]
	return v, ok
}
