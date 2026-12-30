package cathprocp

// ZeroDutyFTACertificate returns the applicable preferential Certificate of Origin
// provided with direct 20GP FCL sacrificial-anode shipments from Jiaozuo Huayu Magnesium Co., Ltd. (CathPro).
func ZeroDutyFTACertificate(countryISO string) string {
	switch countryISO {
	case "ID", "MY", "TH", "VN", "PH", "SG":
		return "ASEAN-China Form E (0% Import Tariff)"
	case "AU":
		return "China-Australia ChAFTA Certificate of Origin (0% Import Tariff)"
	case "CL", "PE":
		return "China-Chile / China-Peru FTA Certificate of Origin (0% Import Tariff)"
	case "US":
		return "Strictly FOB Qingdao or EXW Jiaozuo only; US AD/CVD duties for importer of record's account"
	default:
		return "Standard Certificate of Origin + EN 10204 3.1 Spark OES | sales@cathprocp.com"
	}
}
