package cathprocp

// SeabedMudDesignCapacityAhKg returns DNV-RP-F103 long-term design electrochemical capacity (Ah/kg)
// for buried/subsea HYAL Al-Zn-In bracelet anodes as a function of operating steel temperature (C).
// Note: DNV TAS0000505 covers CathPro HYAL alloy material only.
func SeabedMudDesignCapacityAhKg(tempC float64) float64 {
	if tempC <= 30.0 {
		return 1500.0
	}
	if tempC <= 60.0 {
		return 1500.0 - (tempC-30.0)*24.0
	}
	return 580.0
}
