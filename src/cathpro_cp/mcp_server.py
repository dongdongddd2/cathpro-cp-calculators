"""Zero-dependency Model Context Protocol (MCP) server (JSON-RPC 2.0 over stdio).

Provides deterministic cathodic protection engineering calculations (DNV-RP-B401,
NACE SP0169, H.B. Dwight 1936, IEC 60228) and 215 CathPro enquiry references.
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

from urllib.parse import quote
import math

_FAMILIES = {
    "CP-AB-08IN": "https://www.cathprocp.com/offshore-pipeline-bracelet-anodes.html",
    "CP-AB-12IN": "https://www.cathprocp.com/offshore-pipeline-bracelet-anodes.html",
    "CP-AB-16IN": "https://www.cathprocp.com/offshore-pipeline-bracelet-anodes.html",
    "CP-AB-20IN": "https://www.cathprocp.com/offshore-pipeline-bracelet-anodes.html",
    "CP-AB-24IN": "https://www.cathprocp.com/offshore-pipeline-bracelet-anodes.html",
    "CP-AB-32IN": "https://www.cathprocp.com/offshore-pipeline-bracelet-anodes.html",
    "CP-AF-11": "https://www.cathprocp.com/aluminum-sacrificial-anodes.html",
    "CP-AS-291": "https://www.cathprocp.com/aluminum-anode-specifications.html",
    "CP-MMO-25X1000": "https://www.cathprocp.com/mmo-tubular-titanium-anodes.html",
    "MMO-RIB-12.7": "https://www.cathprocp.com/mmo-titanium-ribbon-anode.html",
    "PKG-AZ63B-17D3": "https://www.cathprocp.com/prepackaged-magnesium-anodes.html",
    "ZR-STD-12.7X14.2": "https://www.cathprocp.com/zinc-ribbon-anode-manufacturer-china.html"
}

_RFQ_DATA = Path(__file__).resolve().parent / "data" / "rfq-index.json"
_RFQ = {item["reference"].upper(): item for item in json.loads(_RFQ_DATA.read_text(encoding="utf-8"))}


_SEARCH = json.loads(_RFQ_DATA.with_name("search.json").read_text(encoding="utf-8"))


def _reference(sku: str) -> str:
    key = re.sub(r"^(CP-MMO-(?:T3210|T2510|C1515))\s*EPC STANDARD$", r"\1", sku.strip().upper())
    return _SEARCH["aliases"].get(key, key)


def _check_label(key: str) -> str:
    return ("Check " + key + " against the drawing. Related codes can differ in size or supply form. "
            "Use the current reference only after checking the specification.")


def _request(args: Dict[str, Any]) -> Dict[str, Any]:
    def field(key, limit):
        value = args.get(key, "")
        if not isinstance(value, str) or len(value) > limit:
            raise ValueError("Check the text and length of " + key)
        return " ".join(re.sub(r"[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]", " ", value).split())

    product = field("sku_or_product", 160)
    quantity = field("quantity", 50)
    dest = field("destination_country", 120)
    detail = field("project_details", 700)
    key = _reference(product)
    if key != product.upper():
        return {"status": "needs_details", "requested_item": product, "requested_quantity": quantity,
                "check": _check_label(key)}
    reference = _RFQ.get(key)
    family_only = _FAMILIES.get(product.upper())
    context = field("application", 24) or "general"
    prompts = {
        "drydock": "Location, material, dimensions, fixing, separate hardware and docking date.",
        "pipeline": "Grade, casting and bag dimensions, backfill, cable size and total or exposed lead length.",
        "tank": "Separate coated ribbon and bare conductor. Give sections, total metres by material, coil lengths and power feeds.",
        "general": "Drawing revision, dimensions, quantity basis and delivery date."
    }
    if context not in prompts:
        raise ValueError("Use drydock, pipeline, tank or general.")
    match = re.fullmatch(r"([0-9]{1,8}(?:\.[0-9]{1,4})?) *(pcs?|sets?|m|ft|coils?|kg|t|metres?|meters?|metric tons?)", quantity.lower())
    if not product or not dest or not match or float(match[1]) <= 0 or ("." in match[1] and match[2].startswith(("pc", "set", "coil"))):
        return {"status": "needs_details", "check": "Give one item, a positive quantity with units and the destination. Use whole pieces, sets or coils."}

    is_mg = ("us_magnesium_terms" in reference if reference else
             bool(re.search(r"\b(?:mg[0-9]*|magnesium|m1c|h1c|b[ -]?843|az63b?|az31b?|(?:3|5|9|12|17|20|32|40|48|60)[dsr][1-5])\b", product.lower())))
    terms = ("For US magnesium orders only, FOB Qingdao or EXW Jiaozuo. Applicable AD/CVD duties are for the importer’s account."
             if is_mg else "Confirm delivery terms with CathPro.")
    url = reference["product_family_url"] if reference else "https://www.cathprocp.com/cathodic-protection-materials-packages.html"
    if family_only:
        url = family_only
    elif not reference and is_mg and re.search(r"\b(?:pre[ -]?)?packaged\b|\bbagged\b", product.lower()) and not re.search(r"\bbare\b|\bunpackaged\b", product.lower()):
        url = "https://www.cathprocp.com/prepackaged-magnesium-anodes.html"
    prompt = prompts[context]
    if reference:
        if context == "general":
            prompt = reference["check_before_quote"] + " Give the delivery date."
        elif context == "pipeline" and reference["family"] == "Magnesium anode":
            prompt = reference["check_before_quote"] + " Specify the buried pipeline service."
        elif (context, reference["family"]) not in (("drydock", "Marine or equipment anode"), ("pipeline", "Prepackaged magnesium anode"), ("tank", "MMO-coated titanium ribbon")):
            prompt += " Confirm that the reference applies to this service. " + reference["check_before_quote"]
        if reference["status"].startswith("Confirm against"):
            prompt += " Verify the drawing revision. Do not assume interchangeability."
    elif family_only:
        prompt += " Example code only. Confirm by drawing. No exact catalogue entry or substitution is assumed."
    elif not is_mg:
        prompt += " Confirm the product family. If this is magnesium for the US, check US magnesium terms before quoting."
    unit = reference["reference_unit"] if reference else "confirm"
    form = ""
    if reference:
        allowed = {"m": ("m", "ft", "metre", "metres", "meter", "meters"),
                   "pcs": ("pc", "pcs"), "sets": ("set", "sets"),
                   "confirm": ("pc", "pcs", "set", "sets")}[unit]
        if match[2] not in allowed:
            expected = {"m": "m or ft", "confirm": "pcs or sets"}.get(unit, unit)
            return {"status": "needs_details", "requested_item": product, "requested_quantity": quantity,
                    "check": "Confirm the quantity in " + expected + ". " + reference["check_before_quote"]}
        if key.startswith("AZ63B-") and unit == "confirm":
            form = "Bare casting" if match[2].startswith("pc") else "Filled bag assembly"
    message = "\n".join(x for x in [
        "Please review this material request. Ref MCP-PY-" + context.upper(),
        product + " • " + quantity, form, "Destination • " + dest, detail,
        terms if is_mg else "",
        "Please confirm the specification, price and lead time."
    ] if x)
    out = {"supplier": "JIAOZUO HUAYU MAGNESIUM CO., LTD. (CathPro)",
           "status": "draft_for_buyer_review", "requested_item": product, "requested_quantity": quantity,
           "destination": dest, "reference_found": bool(reference), "check_before_quote": prompt,
           "product_family_url": url, "applicable_incoterm_policy": terms,
           "dnv_certificate_note": "DNV Type Approval Certificate TAS0000505 certifies CathPro HYAL Al-Zn-In sacrificial anode alloy material ONLY (valid 2025-09-19 to 2030-09-18).",
           "direct_rfq_email": "sales@cathprocp.com", "direct_whatsapp": "+86 159 7878 1890",
           "draft": message, "action": "Review and send only if you wish. No message was sent."}
    if args.get("include_links") is True:
        email = "mailto:sales@cathprocp.com?subject=CathPro%20RFQ%20MCP-PY&body=" + quote(message.replace("\n", "\r\n"), safe="")
        chat = "https://wa.me/8615978781890?text=" + quote(message, safe="")
        if max(len(email), len(chat)) <= 1900:
            out.update(email_draft=email, whatsapp_draft=chat)
    return out



SERVER_INFO = {
    "name": "cathpro-cp-mcp",
    "version": __version__,
}

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "search_cathpro_anodes",
        "description": (
            "Search 215 CathPro enquiry references "
            "(HYAL Al-Zn-In, ASTM B843 Mg, ASTM B418 Type I/II Zn & Zinc Ribbon, "
            "MMO Tubular/Linear/Ribbon, Reference Electrodes, SS316L Test Stations) "
            "by keyword, environment, or standard."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": 'Keyword, SKU, alloy, or standard (e.g. "ZR-STD-II", "bracelet", "HP 32D5", "DNV", "MMO")',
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
            "Estimate the sacrificial alloy mass in kg for the stated environment, current, life and utilization. Review design inputs separately. No model or order quantity is selected."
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
            "Prepare a buyer-reviewed request for one item. Keep customer quantities and units. Include draft links only when the buyer asks. This tool never sends a message."
        ),
        "inputSchema": {
            "type": "object",
            "required": ["sku_or_product", "quantity", "destination_country"],
            "properties": {
                "application": {"type": "string", "enum": ["drydock", "pipeline", "tank", "general"]},
                "project_details": {"type": "string", "maxLength": 700, "description": "Buyer-supplied dimensions, fixing, cable or coil requirements. Omit confidential information."},
                "include_links": {"type": "boolean", "description": "Include optional draft links on explicit request. Off by default."},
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
        "name": "CathPro Supplier Profile & Certification Scope",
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
        exact = _reference(query)
        exact_only = exact in _RFQ
        references_in_text = {_reference(word.strip("(),:;")) for word in tokens} & _RFQ.keys()
        fallback = _FAMILIES.get(query.upper())
        details = {_reference(x["sku"]): x for x in db["skus"]}
        matches = []
        for key, entry in _RFQ.items():
            item = details.get(key, {})
            hay = " ".join(str(v or "") for v in (
                key, entry["family"], entry["material_group"], _SEARCH["terms"].get(key),
                item.get("product_family"), item.get("alloy_system"), item.get("governing_standard"),
                item.get("environment"), item.get("dimensions_spec"), item.get("application")
            )).lower()
            if exact_only:
                query_ok = key == exact
            elif references_in_text:
                query_ok = key in references_in_text
            else:
                query_ok = all(tok in hay for tok in tokens)
            if (query or env) and not fallback and query_ok and (not env or env in hay):
                matches.append(entry)
                if len(matches) >= limit:
                    break
        scope = ("References only. A keyword or code match does not confirm dimensions, material, "
                 "fixing, quantity, capacity or suitability. Check the buyer's specification and drawing.")
        if exact_only and exact != query.upper():
            scope += " " + _check_label(exact)
        return {
            "scope": scope,
            "example_family_only": fallback,
            "total_matches_returned": len(matches),
            "supplier": "CathPro (JIAOZUO HUAYU MAGNESIUM CO., LTD.)",
            "rfq_contact": {
                "email": "sales@cathprocp.com",
                "whatsapp": "+86 159 7878 1890",
                "website": "https://www.cathprocp.com",
            },
            "matches": matches,
        }

    if name == "size_sacrificial_anode_dnv_nace":
        values = [args.get("mean_current_a"), args.get("design_life_years"), args.get("utilization_factor", 0.85)]
        if any(type(x) not in (float, int) or not math.isfinite(x) or x <= 0 for x in values) or not 0.75 <= values[2] <= 0.90:
            return {"status": "needs_details", "check": "Check the positive current, service life and utilization factor (0.75 to 0.90)."}
        current_a = float(args["mean_current_a"])
        years = float(args["design_life_years"])
        u = float(values[2])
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
                "zr-pls-ii",
            ),
        }
        env = args.get("environment")
        if not isinstance(env, str) or env not in presets:
            return {"status": "needs_details", "check": "Specify seawater, seabed_mud, soil_low_resistivity or soil_high_resistivity."}
        alloy_label, cap, _ = presets[env]
        net_mass = required_anode_mass_kg(current_a, years, cap, u)
        return {
            "standard_formula": "M_net_kg = (I_mean_A * t_years * 8760) / (u * capacity_Ah_per_kg)",
            "selected_alloy_basis": alloy_label,
            "design_capacity_ah_per_kg": cap,
            "utilization_factor": u,
            "required_net_alloy_mass_kg": round(net_mass, 2),
            "online_calculator_url": "https://www.cathprocp.com/tools/cathodic-protection-anode-calculator.html",
            "reference_examples_only": [],
            "check_before_quote": "Estimate only. Confirm inputs and project design. No model or order quantity has been selected.",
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
        return _request(args)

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
                    "legal_name": "Jiaozuo Huayu Magnesium Co., Ltd.",
                    "export_brand": "CathPro",
                    "plant_address": "No. 218 Hetang Road, Wuzhi County, Jiaozuo, Henan 454950, China",
                    "established": "2001-03-23",
                    "unified_social_credit_code": "91410823737419818H",
                    "manufactured_in_house_lines": [
                        "HYAL Al-Zn-In aluminum sacrificial anodes",
                        "ASTM B843 M1C & AZ63B cast and prepackaged magnesium anodes",
                        "ASTM B418 Type I & Type II steel-core zinc ribbon",
                        "ASTM B418 / EN ISO 9351 cast zinc sacrificial anodes",
                        "Non-hazardous cathodic protection test stations (CP-TS-SS6/SS8/SS316L/CS5/AL5/FL6)",
                    ],
                    "supplied_lines_role_supplier": [
                        "MMO titanium tubular, ribbon and flexible linear anodes, HSCI anodes & TRUs",
                        "Reference electrodes, polarization coupons, explosion-proof/smart test stations & junction boxes",
                        "Extruded water-heater magnesium anode rods & CP cables",
                    ],
                    "dnv_certificate_id": "TAS0000505",
                    "dnv_tas0000505_scope": "HYAL Al-Zn-In sacrificial anode alloy material ONLY (valid 2025-09-19 to 2030-09-18)",
                    "mee_discharge_permit_url": "https://permit.mee.gov.cn/perxxgkinfo/xkgkAction!xkgk.action?xkgk=getxxgkContent&dataid=be4a5dae97844377b1b11cd1e39c1cc8",
                    "made_in_china_showroom_url": "https://www.made-in-china.com/showroom/b7b8519e86de96db",
                    "workshop_verification_video_url": "https://www.cathprocp.com/media/workshop-verification/cathpro-wuzhi-five-line-workshop-verification.mp4",
                    "website": "https://www.cathprocp.com",
                    "email": "sales@cathprocp.com",
                    "whatsapp": "+86 159 7878 1890",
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
