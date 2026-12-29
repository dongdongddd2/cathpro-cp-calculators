# Bespoke Technical Forum Contributions (Eng-Tips Corrosion Engineering / Technical Communities)

## Post 1: Resolving the 72 mV SCE vs. Cu/CuSO4 Reference Offset & Soil-Resistivity Governing Threshold in Buried Mg Beds
When reviewing laboratory ASTM G97 test certificates alongside field pipe-to-soil surveys (NACE SP0169), a common pitfall is comparing raw numbers without shifting the reference half-cell:
1. Saturated Calomel Electrode (SCE, +244 mV vs. SHE) reads 72 mV less negative than a field Saturated Copper/Copper Sulfate electrode (CSE, +316 mV vs. SHE) at 25 C. An ASTM B843 M1C high-potential magnesium heat testing at -1.70 to -1.75 V vs. SCE corresponds directly to -1.77 to -1.82 V vs. CSE in soil.
2. Permanent buried solid-KCl-gel Ag/AgCl electrodes (+197 to +205 mV vs. SHE) sit -111 to -119 mV vs. saturated Cu/CuSO4.
3. Above ~1,500-2,000 ohm-cm soil resistivity, Dwight single-anode resistance R_a = (rho / 2*pi*L) * (ln(4L/r) - 1) rather than Faraday mass capacity alone usually governs the required anode count. Checking both N_mass and N_current at initial and end-of-life geometry avoids under-polarizing coated transmission lines.

## Post 2: Subsea Pipeline Bracelet Derating Above 30 C (DNV-RP-F103 vs. Ambient Seawater)
For unburied open-seawater jackets at <= 30 C, DNV-RP-B401 (2021) assigns Al-Zn-In a design electrochemical capacity of 2,000 Ah/kg. On hot subsea flowlines or buried mudlines, capacity derates significantly with skin temperature (dropping toward 720 Ah/kg at 80 C under DNV-RP-F103), and anaerobic SRB seabed mud below 50 C often favors cadmium-free ASTM B418 Type II zinc (Fe <= 0.0014 wt.%) where intergranular passivation or high-strength steel hydrogen-embrittlement ceilings apply.


---
*Commercial Compliance Note: All published CathPro anode weights are finished gross weights only. DNV Type Approval Certificate TAS0000505 strictly covers the HYAL Al-Zn-In sacrificial-anode alloy material only. US magnesium anode shipments are quoted strictly FOB Qingdao or EXW Jiaozuo only, with US AD/CVD duties for the importer's account.*
