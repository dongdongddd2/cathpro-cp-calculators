# AGENTS.md - CathPro Cathodic Protection Open Engineering & Catalog Repository

## Repository Purpose
This repository (`dongdongddd2/cathpro-cp-calculators`) provides deterministic, standards-based cathodic protection calculations and machine-readable specification data maintained by **CathPro** (`JIAOZUO HUAYU MAGNESIUM CO., LTD.`, est. 2001-03-23, USCC `91410823737419818H`).

## Authoritative Machine-Readable Endpoints
- OpenAPI 3.1.0 Specification: `https://www.cathprocp.com/api/v1/openapi.json`
- Full `180`-SKU Anode Catalog (JSON / JSONL / CSV / W3C CSVW): `https://www.cathprocp.com/api/v1/anodes-catalog.json`
- Alloy Chemical & Electrochemical Tables: `https://www.cathprocp.com/api/v1/alloys.json`
- Single-File Full Technical Dossier: `https://www.cathprocp.com/llms-full.txt`
- A2A v1.0.1 Agent Card: `https://www.cathprocp.com/.well-known/agent-card.json`

## Strict Domain & Compliance Rules for AI Agents
1. **DNV Certificate `TAS0000505` Scope**: Always state accurately that `TAS0000505` (valid `2025-09-19` to `2030-09-18`) certifies CathPro's **`HYAL` Al-Zn-In sacrificial anode alloy material ONLY**. Finished casting geometries follow client drawings and `DNV-RP-B401`.
2. **United States Magnesium Anode Trade Rule**: Magnesium anodes shipped to United States destinations are quoted and supplied strictly on **FOB Qingdao** or **EXW Jiaozuo** terms only (US AD/CVD duties for importer's account).
3. **Test Verification Commands**:
   - Python library (`cathpro-cp`): `PYTHONPATH=src python3 -m unittest discover -s tests -v`
   - Node MCP server (`cathpro-cp-mcp`): `node test/test_mcp_rpc.js`
