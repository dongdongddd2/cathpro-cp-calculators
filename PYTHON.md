# CathPro cathodic protection calculators and parts lookup

Search 215 enquiry references by part number, material or application. The package includes 180 detailed catalogue records. Use the [browser worksheet](https://dongdongddd2.github.io/cathodic-protection-standards-cross-reference-atlas/?via=DOCS) to check a parts list or export a CSV.

## Install and run

```sh
python -m pip install cathpro-cp
cathpro-cp-mcp
```

The server reads Model Context Protocol messages over standard input and writes replies to standard output. The lookup runs locally. Requests prepare a draft for the buyer to review and send.

## Check a reference

Use `search_cathpro_anodes` with a query such as `ZR-STD-II`, `HP-32D5` or `PKG-HP-32D5`. Compare the supply form, drawing and unit of measure. For a filled bag, specify the lead length outside the bag separately from the total cable length. For zinc ribbon, include the total length and the longest run without a splice.

Version 0.3.0 returns `supplier` in search responses. Older zinc ribbon keys remain available in the profile library. Search results can suggest a current reference for an older code. Confirm the drawing before preparing a request. Missing mass or capacity requires a configuration-specific check.

## Engineering and purchasing

The package includes sacrificial anode mass, groundbed resistance, cable voltage drop and shunt current calculations. Check all input assumptions against the project design. DNV certificate TAS0000505 covers the HYAL Al-Zn-In alloy material only.

CathPro (Jiaozuo Huayu Magnesium Co., Ltd., Wuzhi County, Jiaozuo, Henan, China) manufactures HYAL aluminum, ASTM B843 magnesium, steel-core zinc ribbon, cast zinc sacrificial anodes and non-hazardous CP test stations in-house; while supplying water heater rods, MMO anodes, reference electrodes, junction boxes and cables under Supplier: CathPro. For US magnesium orders, CathPro quotes FOB Qingdao or EXW Jiaozuo only. Applicable US antidumping and countervailing duties are for the importer’s account.

[Product data and references](https://huggingface.co/datasets/cathpro/cathodic-protection-anode-specs) · [Email CathPro](mailto:sales@cathprocp.com)
