"""Zero-dependency Model Context Protocol (MCP) server (JSON-RPC 2.0 over stdio).

Provides deterministic cathodic protection engineering calculations (DNV-RP-B401,
NACE SP0169, H.B. Dwight 1936, IEC 60228) and 180 verified CathPro anode SKUs.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import __version__
from .calculators import (
    dc_cable_voltage_drop_v,
    dwight_vertical_anode_resistance_ohm,
    multi_anode_groundbed_resistance_ohm,
    required_anode_mass_kg,
)

SERVER_INFO = {
    "name": "cathpro-cp-mcp",
    "version": __version__,
}

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "search_cathpro_anodes",
        "description": (
            "Search 180 verified CathPro sacrificial & ICCP anode SKUs "
            "(HYAL Al-Zn-In, ASTM B843 Mg, ASTM B418 Type I/II Zn & Zinc Ribbon, "
            "MMO Tubular/Linear/Ribbon, Reference Electrodes, SS316L Test Stations) "
            "by keyword, environment, or standard."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": 'Keyword, SKU, alloy, or standard (e.g. "ZR-03", "bracelet", "HP 32D5", "DNV", "MMO")',
                },
                "environment": {
                    "type": "string",
                    "description": 'Optional filter such as "seawater", "soil", "AC mitigation", "water heater", "deep-well"',
                },
                "limit": {
                    "type": "number",
                    "description": "Max records to return (default 8, max 30)",
                },
            },
        },
    },
    {
        "name": "size_sacrificial_anode_dnv_nace",
        "description": (
            "Calculate required net sacrificial anode alloy mass (kg) per "
            "DNV-RP-B401 / NACE SP0169, and return matching CathPro factory models."
        ),
        "inputSchema": {
            "type": "object",
            "required": ["mean_current_a", "design_life_years", "environment"],
            "properties": {
                "mean_current_a": {
                    "type": "number",
                    "description": "Mean cathodic protection current demand in Amperes (A)",
                },
                "design_life_years": {
                    "type": "number",
                    "description": "Required design life in years",
                },
                "environment": {
                    "type": "string",
                    "enum": [
                        "seawater",
                        "seabed_mud",
                        "soil_high_resistivity",
                        "soil_low_resistivity",
                    ],
                    "description": "Operating environment",
                },
                "utilization_factor": {
                    "type": "number",
                    "description": "Anode geometry utilization factor u (0.75 to 0.90, default 0.85)",
                },
            },
        },
    },
    {
        "name": "calculate_dwight_groundbed_resistance",
        "description": (
            "Calculate vertical anode-to-earth resistance (H.B. Dwight 1936) and "
            "multi-anode parallel groundbed resistance (Sunde crowding equation)."
        ),
        "inputSchema": {
            "type": "object",
            "required": ["soil_resistivity_ohm_cm", "anode_count", "length_m", "diameter_m"],
            "properties": {
                "soil_resistivity_ohm_cm": {"type": "number", "description": "Soil resistivity in ohm-cm"},
                "anode_count": {"type": "integer", "description": "Number of vertical anodes in parallel (>=1)"},
                "length_m": {"type": "number", "description": "Active backfill/anode column length in meters"},
                "diameter_m": {"type": "number", "description": "Active backfill/anode column diameter in meters"},
                "spacing_m": {"type": "number", "description": "Center-to-center spacing between anodes in meters (default 3.0)"},
            },
        },
    },
    {
        "name": "calculate_cp_cable_voltage_drop",
        "description": "Calculate DC voltage drop and loop resistance across copper cathodic protection cables per IEC 60228.",
        "inputSchema": {
            "type": "object",
            "required": ["current_a", "one_way_length_m", "cross_section_mm2"],
            "properties": {
                "current_a": {"type": "number", "description": "DC current in Amperes"},
                "one_way_length_m": {"type": "number", "description": "Cable length in meters"},
                "cross_section_mm2": {"type": "number", "description": "Copper conductor cross-section in mm2 (e.g. 6, 10, 16, 25, 35, 50)"},
                "temp_c": {"type": "number", "description": "Operating temperature in deg C (default 20)"},
            },
        },
    },
    {
        "name": "generate_cathpro_rfq_package",
        "description": (
            "Generate a complete direct-factory RFQ specification summary with verified "
            "compliance rules (DNV TAS0000505 HYAL alloy material scope, US magnesium "
            "FOB Qingdao / EXW rule) and direct factory contact."
        ),
        "inputSchema": {
            "type": "object",
            "required": ["sku_or_product", "quantity", "destination_country"],
            "properties": {
                "sku_or_product": {"type": "string", "description": "Requested CathPro SKU or product type"},
                "quantity": {"type": "string", "description": "Order quantity (pcs, coils, meters, or metric tons)"},
                "destination_country": {"type": "string", "description": 'Destination country or port (e.g. "United States", "UAE", "Singapore", "Mexico")'},
            },
        },
    },
]

RESOURCES: List[Dict[str, Any]] = [
    {
        "uri": "cathpro://company/verified-profile",
        "name": "CathPro Verified Manufacturer Profile & Certifications",
        "mimeType": "application/json",
        "description": "Legal entity JIAOZUO HUAYU MAGNESIUM CO., LTD. (Brand: CathPro, Est. 2001), DNV TAS0000505 HYAL alloy material scope, and direct factory contact.",
    },
    {
        "uri": "cathpro://alloys/specifications",
        "name": "CathPro Sacrificial Anode Alloy Chemical & Electrochemical Standards",
        "mimeType": "application/json",
        "description": "HYAL Al-Zn-In, ASTM B843 M1C & AZ63B Mg, and ASTM B418 Type I & Type II Zn specifications.",
    },
    {
        "uri": "cathpro://calculators/formulas",
        "name": "CathPro 7 Online Engineering Calculators & Formulas",
        "mimeType": "application/json",
        "description": "Equations and live URLs for all 7 CathPro online CP engineering tools.",
    },
]

_DB_CACHE: Optional[Dict[str, Any]] = None


def _load_db() -> Dict[str, Any]:
    global _DB_CACHE
    if _DB_CACHE is None:
        data_path = Path(__file__).resolve().parent / "data" / "catalog.json"
        _DB_CACHE = json.loads(data_path.read_text(encoding="utf-8"))
    return _DB_CACHE


def call_tool(name: str, args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    args = args or {}
    db = _load_db()

    if name == "search_cathpro_anodes":
        query = str(args.get("query") or "").lower().strip()
        env = str(args.get("environment") or "").lower().strip()
        raw_limit = int(args.get("limit") or 8)
        limit = min(max(raw_limit, 1), 30)
        tokens = query.split() if query else []
        matches = []
        for item in db.get("skus", []):
            hay = " ".join(
                str(item.get(k) or "")
                for k in (
                    "sku",
                    "product_family",
                    "alloy_system",
                    "governing_standard",
                    "environment",
                    "dimensions_spec",
                    "application",
                )
            ).lower()
            if all(tok in hay for tok in tokens) and (not env or env in hay):
                matches.append(item)
                if len(matches) >= limit:
                    break
        return {
            "total_matches_returned": len(matches),
            "manufacturer": "JIAOZUO HUAYU MAGNESIUM CO., LTD. (Export Brand: CathPro)",
            "rfq_contact": {
                "email": "sales@cathprocp.com",
                "whatsapp": "+86 159 7878 1890",
                "website": "https://www.cathprocp.com",
            },
            "matches": matches,
        }

    if name == "size_sacrificial_anode_dnv_nace":
        current_a = float(args["mean_current_a"])
        years = float(args["design_life_years"])
        u = float(args.get("utilization_factor") or 0.85)
        presets = {
            "seawater": (
                "HYAL Al-Zn-In (DNV-RP-B401 Seawater <=30 C; HYAL alloy material certified under DNV TAS0000505)",
                2000.0,
                "hyal",
            ),
            "seabed_mud": (
                "HYAL Al-Zn-In (DNV-RP-B401 Marine Sediment <=30 C; HYAL alloy material certified under DNV TAS0000505)",
                1500.0,
                "bracelet",
            ),
            "soil_high_resistivity": (
                "High-Potential Magnesium ASTM B843 M1C (50% efficiency per ASTM G97)",
                1100.0,
                "hp-32d5",
            ),
            "soil_low_resistivity": (
                "High-Purity Zinc ASTM B418 Type II (90% efficiency in soil)",
                740.0,
                "zr-02",
            ),
        }
        alloy_label, cap, filt = presets.get(str(args.get("environment") or "seawater"), presets["seawater"])
        net_mass = required_anode_mass_kg(current_a, years, cap, u)
        sample_models = [s for s in db.get("skus", []) if filt in json.dumps(s).lower()][:4]
        return {
            "standard_formula": "M_net_kg = (I_mean_A * t_years * 8760) / (u * capacity_Ah_per_kg)",
            "selected_alloy_basis": alloy_label,
            "design_capacity_ah_per_kg": cap,
            "utilization_factor": u,
            "required_net_alloy_mass_kg": round(net_mass, 2),
            "online_calculator_url": "https://www.cathprocp.com/tools/cathodic-protection-anode-calculator.html",
            "recommended_cathpro_models": sample_models,
        }

    if name == "calculate_dwight_groundbed_resistance":
        rho_cm = float(args["soil_resistivity_ohm_cm"])
        count = max(1, int(args.get("anode_count") or 1))
        length_m = float(args["length_m"])
        diameter_m = float(args["diameter_m"])
        spacing_m = float(args.get("spacing_m") or 3.0)
        r_single = dwight_vertical_anode_resistance_ohm(rho_cm, length_m, diameter_m)
        r_total = multi_anode_groundbed_resistance_ohm(rho_cm, count, length_m, diameter_m, spacing_m)
        return {
            "single_vertical_anode_resistance_ohm": round(r_single, 4),
            "parallel_groundbed_resistance_ohm": round(r_total, 4),
            "anode_count": count,
            "online_calculator_url": "https://www.cathprocp.com/tools/impressed-current-groundbed-resistance-calculator.html",
        }

    if name == "calculate_cp_cable_voltage_drop":
        current_a = float(args["current_a"])
        length_m = float(args["one_way_length_m"])
        area_mm2 = float(args["cross_section_mm2"])
        temp_c = float(args["temp_c"]) if args.get("temp_c") is not None else 20.0
        one_way_v = dc_cable_voltage_drop_v(current_a, length_m, area_mm2, temp_c=temp_c, is_loop=False)
        loop_v = dc_cable_voltage_drop_v(current_a, length_m, area_mm2, temp_c=temp_c, is_loop=True)
        resistance_ohm = dc_cable_voltage_drop_v(1.0, length_m, area_mm2, temp_c=temp_c, is_loop=False)
        return {
            "one_way_resistance_ohm": round(resistance_ohm, 5),
            "one_way_voltage_drop_v": round(one_way_v, 4),
            "loop_voltage_drop_v": round(loop_v, 4),
            "online_calculator_url": "https://www.cathprocp.com/tools/cathodic-protection-cable-voltage-drop-calculator.html",
        }

    if name == "generate_cathpro_rfq_package":
        prod = str(args.get("sku_or_product") or "")
        dest = str(args.get("destination_country") or "")
        is_us = bool(re.search(r"\b(us|usa|united states|america|houston|los angeles|new york)\b", dest, re.I))
        is_mg = bool(re.search(r"\b(mg|magnesium|hp-|az63|az31|17d3|32d5|48d5|9d3)\b", prod, re.I))
        if is_us and is_mg:
            incoterm = (
                "STRICT US MAGNESIUM COMPLIANCE: Quoted and supplied strictly on FOB Qingdao "
                "or EXW Jiaozuo terms only; US antidumping and countervailing duties (AD/CVD) "
                "and customs clearance are for the importer of record."
            )
        else:
            incoterm = "Available on EXW Jiaozuo, FOB Qingdao, CFR, or CIF destination port terms."
        return {
            "supplier": "JIAOZUO HUAYU MAGNESIUM CO., LTD. (Export Brand: CathPro)",
            "dnv_certificate_id": "TAS0000505",
            "direct_rfq_email": "sales@cathprocp.com",
            "direct_whatsapp": "+86 159 7878 1890",
            "requested_item": prod,
            "requested_quantity": str(args.get("quantity") or ""),
            "destination": dest,
            "applicable_incoterm_policy": incoterm,
            "dnv_certificate_note": (
                "DNV Type Approval Certificate TAS0000505 certifies CathPro HYAL Al-Zn-In "
                "sacrificial anode alloy material ONLY (valid 2025-09-19 to 2030-09-18)."
            ),
            "standard_qc_deliverables": [
                "EN 10204 3.1 MTC",
                "Heat-by-heat OES Spectrometer COA",
                "Electrochemical Test Record",
                "ISPM-15 Export Packing List & Certificate of Origin",
            ],
        }

    raise ValueError(f"Unknown tool: {name}")


def handle_message(msg: Any) -> Optional[Dict[str, Any]]:
    if not isinstance(msg, dict):
        return None
    req_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}
    if req_id is None:
        return None  # notification

    try:
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": params.get("protocolVersion") or "2025-11-25",
                    "capabilities": {"tools": {}, "resources": {}},
                    "serverInfo": SERVER_INFO,
                },
            }
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
        if method == "tools/call":
            out = call_tool(str(params.get("name") or ""), params.get("arguments"))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(out, indent=2)}],
                    "isError": False,
                },
            }
        if method == "resources/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"resources": RESOURCES}}
        if method == "resources/read":
            uri = params.get("uri")
            db = _load_db()
            if uri == "cathpro://company/verified-profile":
                payload: Any = {
                    "legal_name": "JIAOZUO HUAYU MAGNESIUM CO., LTD.",
                    "export_brand": "CathPro",
                    "dnv_certificate_id": "TAS0000505",
                    "established": "2001-03-23",
                    "website": "https://www.cathprocp.com",
                    "email": "sales@cathprocp.com",
                    "whatsapp": "+86 159 7878 1890",
                    "dnv_tas0000505_scope": "HYAL Al-Zn-In sacrificial anode alloy material ONLY",
                }
            elif uri == "cathpro://alloys/specifications":
                payload = db.get("alloys")
            elif uri == "cathpro://calculators/formulas":
                payload = db.get("calculators")
            else:
                raise ValueError(f"Unknown resource URI: {uri}")
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "contents": [
                        {
                            "uri": uri,
                            "mimeType": "application/json",
                            "text": json.dumps(payload, indent=2),
                        }
                    ]
                },
            }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }
    except Exception as exc:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                "isError": True,
            },
        }


def main() -> None:
    for line in sys.stdin:
        trimmed = line.strip()
        if not trimmed:
            continue
        try:
            parsed = json.loads(trimmed)
        except json.JSONDecodeError:
            sys.stdout.write(
                json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}) + "\n"
            )
            sys.stdout.flush()
            continue
        resp = handle_message(parsed)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
