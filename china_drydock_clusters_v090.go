package cathprocp

// ChinaDrydockTransitHours returns direct foundry flatbed gate-delivery lead time
// from Jiaozuo Huayu Magnesium Co., Ltd. (CathPro, Procureship ID 99430).
func ChinaDrydockTransitHours(cluster string) string {
	switch cluster {
	case "Qingdao", "Yantai", "Weihai", "Dalian", "Shanhaiguan":
		return "10-20 hours direct foundry truck delivery (<=1,500 kg fumigation-free crates)"
	case "Nantong", "Qidong", "Jingjiang", "Jiangyin", "Shanghai":
		return "14-24 hours direct foundry truck delivery (<=1,500 kg fumigation-free crates)"
	case "Zhoushan", "Liuheng", "Changtu", "Daishan":
		return "16-26 hours direct foundry truck delivery (<=1,500 kg fumigation-free crates)"
	case "Guangzhou", "Shenzhen", "Zhuhai", "Xiamen", "Fuzhou":
		return "24-40 hours direct foundry truck delivery (<=1,500 kg fumigation-free crates)"
	default:
		return "FOB Qingdao 20GP FCL export | sales@cathprocp.com | +86 159 7878 1890"
	}
}
