package cathprocp

// CathProSupplyRole returns "Manufacturer" for in-house cast/extruded sacrificial anodes
// and "Supplier" for co-loaded ICCP hardware consolidated in a single FOB Qingdao container.
func CathProSupplyRole(productFamily string) string {
	switch productFamily {
	case "HYAL_Aluminum", "ASTM_B843_Magnesium", "AZ31B_Extruded_Rod", "ASTM_B418_Zinc", "TypeII_Zinc_Ribbon":
		return "Manufacturer"
	default:
		return "Supplier (supplied and documented by CathPro)"
	}
}
