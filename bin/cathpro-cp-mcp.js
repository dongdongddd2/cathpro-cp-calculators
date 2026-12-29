#!/usr/bin/env node
/**
 * CathPro Cathodic Protection Engineering & Factory Specification MCP Server (JSON-RPC 2.0 over stdio)
 * Zero external runtime dependencies; supports newline-delimited JSON-RPC 2.0 (MCP 2025-11-25 / 2026-07-28).
 */
'use strict';

const fs = require('fs');
const path = require('path');
const readline = require('readline');

const DATA_PATH = path.join(__dirname, '..', 'data', 'catalog.json');
const DB = JSON.parse(fs.readFileSync(DATA_PATH, 'utf8'));

const FAMILIES = new Map(Object.entries({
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
}));
const RFQ_DATA = path.join(__dirname, '..', 'data', 'rfq-index.json');
const RFQ = new Map(JSON.parse(fs.readFileSync(RFQ_DATA, 'utf8')).map(x => [x.reference.toUpperCase(), x]));
const aliases = new Map(['T2510', 'T3210', 'C1515'].map(x => ['CP-MMO-' + x + 'EPC STANDARD', 'CP-MMO-' + x]));
const referenceKey = sku => (aliases.get(sku.toUpperCase()) || sku).toUpperCase();

function requestDraft(args) {
  function field(key, limit) {
    const s = args[key] === undefined ? '' : args[key];
    if (typeof s !== 'string' || Array.from(s).length > limit) throw new Error('Check the text and length of ' + key);
    return s.replace(/[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069\s]+/g, ' ').trim();
  }
  const product = field('sku_or_product', 160);
  const quantity = field('quantity', 50);
  const dest = field('destination_country', 120);
  const detail = field('project_details', 700);
  const reference = RFQ.get(referenceKey(product));
  const familyOnly = FAMILIES.get(product.toUpperCase());
  const context = field('application', 24) || 'general';
  const prompts = {
    drydock: 'Location, material, dimensions, fixing, separate hardware and docking date.',
    pipeline: 'Grade, casting and bag dimensions, backfill, cable size and total or exposed lead length.',
    tank: 'Separate coated ribbon and bare conductor. Give sections, total metres by material, coil lengths and power feeds.',
    general: 'Drawing revision, dimensions, quantity basis and delivery date.'
  };
  if (!Object.prototype.hasOwnProperty.call(prompts, context)) throw new Error('Use drydock, pipeline, tank or general.');
  const match = /^([0-9]{1,8}(?:\.[0-9]{1,4})?) *(pcs?|sets?|m|ft|coils?|kg|t|metres?|meters?|metric tons?)$/.exec(quantity.toLowerCase());
  if (!product || !dest || !match || Number(match[1]) <= 0 ||
      (match[1].includes('.') && /^(pc|set|coil)/.test(match[2]))) {
    return { status: 'needs_details', check: 'Give one item, a positive quantity with units and the destination. Use whole pieces, sets or coils.' };
  }
  const isMg = reference ? Boolean(reference.us_magnesium_terms) :
    /\b(?:mg[0-9]*|magnesium|m1c|h1c|b[ -]?843|az63b?|az31b?|(?:3|5|9|12|17|20|32|40|48|60)[dsr][1-5])\b/.test(product.toLowerCase());
  const terms = isMg ?
    'For US magnesium orders only, FOB Qingdao or EXW Jiaozuo. Applicable AD/CVD duties are for the importer’s account.' :
    'Confirm delivery terms with CathPro.';
  let url = reference ? reference.product_family_url : familyOnly || 'https://www.cathprocp.com/cathodic-protection-materials-packages.html';
  if (!reference && !familyOnly && isMg && /\b(?:pre[ -]?)?packaged\b|\bbagged\b/.test(product.toLowerCase()) && !/\bbare\b|\bunpackaged\b/.test(product.toLowerCase())) {
    url = 'https://www.cathprocp.com/prepackaged-magnesium-anodes.html';
  }
  let prompt = prompts[context];
  if (reference) {
    if (context === 'general') prompt = reference.check_before_quote + ' Give the delivery date.';
    else if (context === 'pipeline' && reference.family === 'Magnesium anode') prompt = reference.check_before_quote + ' Specify the buried pipeline service.';
    else if ({drydock:'Marine or equipment anode', pipeline:'Prepackaged magnesium anode', tank:'MMO-coated titanium ribbon'}[context] !== reference.family) {
      prompt += ' Confirm that the reference applies to this service. ' + reference.check_before_quote;
    }
    if (reference.status.startsWith('Confirm against')) prompt += ' Verify the drawing revision. Do not assume interchangeability.';
  }
  else if (familyOnly) prompt += " Example code only. Confirm by drawing. No exact catalogue entry or substitution is assumed.";
  else if (!isMg) prompt += ' Confirm the product family. If this is magnesium for the US, check US magnesium terms before quoting.';
  const unit = reference ? reference.reference_unit : 'confirm';
  if (unit !== 'confirm' && ![unit, unit.replace(/s$/, '')].includes(match[2]) && !(unit === 'm' && ['metre','metres','meter','meters'].includes(match[2]))) {
    prompt += ' Confirm the requested unit against the catalogue unit (' + unit + '). Keep the buyer’s quantity unchanged.';
  }
  const message = [
    'Please review this material request. Ref MCP-JS-' + context.toUpperCase(),
    product + ' • ' + quantity, 'Destination • ' + dest, detail, isMg ? terms : '',
    'Please confirm the specification, price and lead time.'
  ].filter(Boolean).join('\n');
  const out = {
    supplier: 'JIAOZUO HUAYU MAGNESIUM CO., LTD. (CathPro)', status: 'draft_for_buyer_review',
    requested_item: product, requested_quantity: quantity, destination: dest,
    reference_found: Boolean(reference), check_before_quote: prompt,
    product_family_url: url, applicable_incoterm_policy: terms,
    dnv_certificate_note: 'DNV Type Approval Certificate TAS0000505 certifies CathPro HYAL Al-Zn-In sacrificial anode alloy material ONLY (valid 2025-09-19 to 2030-09-18).',
    direct_rfq_email: 'sales@cathprocp.com', direct_whatsapp: '+86 159 7878 1890',
    draft: message, action: 'Review and send only if you wish. No message was sent.'
  };
  if (args.include_links === true) {
    const email = 'mailto:sales@cathprocp.com?subject=CathPro%20RFQ%20MCP-JS&body=' + encodeURIComponent(message.replace(/\n/g, '\r\n'));
    const chat = 'https://wa.me/8615978781890?text=' + encodeURIComponent(message);
    if (Math.max(email.length, chat.length) <= 1900) Object.assign(out, {email_draft:email, whatsapp_draft:chat});
  }
  return out;
}

const SERVER_INFO = {
  name: 'cathpro-cp-mcp',
  version: '1.0.0',
};

const TOOLS = [
  {
    name: 'search_cathpro_anodes',
    description: 'Search 180 CathPro enquiry references (HYAL Al-Zn-In, ASTM B843 Mg, ASTM B418 Type I/II Zn & Zinc Ribbon, MMO Tubular/Linear/Ribbon, Reference Electrodes, SS316L Test Stations) by keyword, environment, or standard.',
    inputSchema: {
      type: 'object',
      properties: {
        query: { type: 'string', description: 'Keyword, SKU, alloy, or standard (e.g. "ZR-03", "bracelet", "HP 32D5", "DNV", "MMO")' },
        environment: { type: 'string', description: 'Optional filter such as "seawater", "soil", "AC mitigation", "water heater", "deep-well"' },
        limit: { type: 'number', description: 'Max records to return (default 8, max 30)' }
      }
    }
  },
  {
    name: 'size_sacrificial_anode_dnv_nace',
    description: 'Estimate the sacrificial alloy mass in kg for the stated environment, current, life and utilization. Review design inputs separately. No model or order quantity is selected.',
    inputSchema: {
      type: 'object',
      required: ['mean_current_a', 'design_life_years', 'environment'],
      properties: {
        mean_current_a: { type: 'number', description: 'Mean cathodic protection current demand in Amperes (A)' },
        design_life_years: { type: 'number', description: 'Required design life in years' },
        environment: {
          type: 'string',
          enum: ['seawater', 'seabed_mud', 'soil_high_resistivity', 'soil_low_resistivity'],
          description: 'Operating environment'
        },
        utilization_factor: { type: 'number', description: 'Anode geometry utilization factor u (0.75 to 0.90, default 0.85)' }
      }
    }
  },
  {
    name: 'calculate_dwight_groundbed_resistance',
    description: 'Calculate vertical anode-to-earth resistance (H.B. Dwight 1936) and multi-anode parallel groundbed resistance (Sunde crowding equation).',
    inputSchema: {
      type: 'object',
      required: ['soil_resistivity_ohm_cm', 'anode_count', 'length_m', 'diameter_m'],
      properties: {
        soil_resistivity_ohm_cm: { type: 'number', description: 'Soil resistivity in ohm-cm' },
        anode_count: { type: 'integer', description: 'Number of vertical anodes in parallel (>=1)' },
        length_m: { type: 'number', description: 'Active backfill/anode column length in meters' },
        diameter_m: { type: 'number', description: 'Active backfill/anode column diameter in meters' },
        spacing_m: { type: 'number', description: 'Center-to-center spacing between anodes in meters (default 3.0)' }
      }
    }
  },
  {
    name: 'calculate_cp_cable_voltage_drop',
    description: 'Calculate DC voltage drop and loop resistance across copper cathodic protection cables per IEC 60228.',
    inputSchema: {
      type: 'object',
      required: ['current_a', 'one_way_length_m', 'cross_section_mm2'],
      properties: {
        current_a: { type: 'number', description: 'DC current in Amperes' },
        one_way_length_m: { type: 'number', description: 'Cable length in meters' },
        cross_section_mm2: { type: 'number', description: 'Copper conductor cross-section in mm2 (e.g. 6, 10, 16, 25, 35, 50)' },
        temp_c: { type: 'number', description: 'Operating temperature in deg C (default 20)' }
      }
    }
  },
  {
    name: 'generate_cathpro_rfq_package',
    description: 'Prepare a buyer-reviewed request for one item. Keep customer quantities and units. Include draft links only when the buyer asks. This tool never sends a message.',
    inputSchema: {
      type: 'object',
      required: ['sku_or_product', 'quantity', 'destination_country'],
      properties: {
        application: {"type": "string", "enum": ["drydock", "pipeline", "tank", "general"]},
        project_details: {"type": "string", "maxLength": 700, "description": "Buyer-supplied dimensions, fixing, cable or coil requirements. Omit confidential information."},
        include_links: {"type": "boolean", "description": "Include optional draft links on explicit request. Off by default."},
        sku_or_product: { type: 'string', description: 'Requested CathPro SKU or product type' },
        quantity: { type: 'string', description: 'Order quantity (pcs, coils, meters, or metric tons)' },
        destination_country: { type: 'string', description: 'Destination country or port (e.g. "United States", "UAE", "Singapore", "Mexico")' }
      }
    }
  }
];

const RESOURCES = [
  {
    uri: 'cathpro://company/verified-profile',
    name: 'CathPro Verified Manufacturer Profile & Certifications',
    mimeType: 'application/json',
    description: 'Legal entity JIAOZUO HUAYU MAGNESIUM CO., LTD. (Brand: CathPro, Est. 2001), DNV TAS0000505 HYAL alloy material scope, and direct factory contact.'
  },
  {
    uri: 'cathpro://alloys/specifications',
    name: 'CathPro Sacrificial Anode Alloy Chemical & Electrochemical Standards',
    mimeType: 'application/json',
    description: 'HYAL Al-Zn-In, ASTM B843 M1C & AZ63B Mg, and ASTM B418 Type I & Type II Zn specifications.'
  },
  {
    uri: 'cathpro://calculators/formulas',
    name: 'CathPro 7 Online Engineering Calculators & Formulas',
    mimeType: 'application/json',
    description: 'Equations and live URLs for all 7 CathPro online CP engineering tools.'
  }
];

function callTool(name, args) {
  args = args || {};
  if (name === 'search_cathpro_anodes') {
    const q = String(args.query || '').toLowerCase().trim();
    const env = String(args.environment || '').toLowerCase().trim();
    const limit = Math.min(Math.max(Number(args.limit) || 8, 1), 30);
    const exact = referenceKey(q);
    const exactOnly = RFQ.has(exact);
    const referencesInText = q.split(/\s+/).map(word => referenceKey(word.replace(/^[(),:;]+|[(),:;]+$/g,''))).filter(key => RFQ.has(key));
    const fallback = FAMILIES.get(q.toUpperCase()) || null;
    const matches = DB.skus.filter((item) => {
      const hay = [
        item.sku,
        item.product_family,
        item.alloy_system,
        item.governing_standard,
        item.environment,
        item.dimensions_spec,
        item.application
      ].join(' ').toLowerCase();
      const qOk = exactOnly ? referenceKey(item.sku) === exact : !q || q.split(/\s+/).every((tok) => hay.includes(tok));
      const eOk = !env || hay.includes(env);
      const found = !exactOnly && referencesInText.length ? referencesInText.includes(referenceKey(item.sku)) : qOk;
      return Boolean(q || env) && !fallback && found && eOk;
    }).slice(0, limit);
    return {
      scope: "References only. A keyword or code match does not confirm dimensions, material, fixing, quantity, capacity or suitability. Check the buyer's specification and drawing.",
      example_family_only: fallback,
      total_matches_returned: matches.length,
      manufacturer: 'JIAOZUO HUAYU MAGNESIUM CO., LTD. (Export Brand: CathPro)',
      rfq_contact: { email: 'sales@cathprocp.com', whatsapp: '+86 159 7878 1890', website: 'https://www.cathprocp.com' },
      matches: matches.map(item => RFQ.get(referenceKey(item.sku)))
    };
  }

  if (name === 'size_sacrificial_anode_dnv_nace') {
    const I = Number(args.mean_current_a);
    const years = Number(args.design_life_years);
    const u = args.utilization_factor === undefined ? 0.85 : args.utilization_factor;
    if (![args.mean_current_a, args.design_life_years, u].every(x => Number.isFinite(x) && x > 0) || u < 0.75 || u > 0.90) {
      return {status: 'needs_details', check: 'Check the positive current, service life and utilization factor (0.75 to 0.90).'};
    }
    const envPresets = {
      seawater: { alloy: 'HYAL Al-Zn-In (DNV-RP-B401 Seawater <=30 C; HYAL alloy material certified under DNV TAS0000505)', cap: 2000.0, filter: 'hyal' },
      seabed_mud: { alloy: 'HYAL Al-Zn-In (DNV-RP-B401 Marine Sediment <=30 C; HYAL alloy material certified under DNV TAS0000505)', cap: 1500.0, filter: 'bracelet' },
      soil_high_resistivity: { alloy: 'High-Potential Magnesium ASTM B843 M1C (50% efficiency per ASTM G97)', cap: 1100.0, filter: 'hp-32d5' },
      soil_low_resistivity: { alloy: 'High-Purity Zinc ASTM B418 Type II (90% efficiency in soil)', cap: 740.0, filter: 'zr-02' }
    };
    if (typeof args.environment !== 'string' || !Object.prototype.hasOwnProperty.call(envPresets, args.environment)) {
      return {status: 'needs_details', check: 'Specify seawater, seabed_mud, soil_low_resistivity or soil_high_resistivity.'};
    }
    const preset = envPresets[args.environment];
    const netMassKg = (I * years * 8760.0) / (u * preset.cap);
    return {
      standard_formula: 'M_net_kg = (I_mean_A * t_years * 8760) / (u * capacity_Ah_per_kg)',
      selected_alloy_basis: preset.alloy,
      design_capacity_ah_per_kg: preset.cap,
      utilization_factor: u,
      required_net_alloy_mass_kg: Number(netMassKg.toFixed(2)),
      online_calculator_url: 'https://www.cathprocp.com/tools/cathodic-protection-anode-calculator.html',
      reference_examples_only: [],
      check_before_quote: 'Estimate only. Confirm inputs and project design. No model or order quantity has been selected.'
    };
  }

  if (name === 'calculate_dwight_groundbed_resistance') {
    const rhoCm = Number(args.soil_resistivity_ohm_cm);
    const N = Math.max(1, Math.floor(Number(args.anode_count) || 1));
    const L = Number(args.length_m);
    const d = Number(args.diameter_m);
    const S = Number(args.spacing_m) || 3.0;
    if (!(rhoCm > 0 && L > 0 && d > 0 && 8 * L > Math.E * d)) {
      throw new Error('Invalid groundbed dimensions: ensure rho > 0, L > 0, d > 0, and 8*L > e*d.');
    }
    const rhoM = rhoCm / 100.0;
    const rSingle = (rhoM / (2 * Math.PI * L)) * (Math.log((8 * L) / d) - 1);
    const rTotal = N === 1 ? rSingle : (rSingle / N) + ((rhoM / (Math.PI * S)) * Math.log(0.656 * N)) / N;
    return {
      single_vertical_anode_resistance_ohm: Number(rSingle.toFixed(4)),
      parallel_groundbed_resistance_ohm: Number(rTotal.toFixed(4)),
      anode_count: N,
      online_calculator_url: 'https://www.cathprocp.com/tools/impressed-current-groundbed-resistance-calculator.html'
    };
  }

  if (name === 'calculate_cp_cable_voltage_drop') {
    const I = Number(args.current_a);
    const L = Number(args.one_way_length_m);
    const A = Number(args.cross_section_mm2);
    const T = args.temp_c !== undefined ? Number(args.temp_c) : 20.0;
    if (!(I >= 0 && L > 0 && A > 0)) {
      throw new Error('Invalid current, cable length, or conductor cross-section.');
    }
    const rhoT = 0.017241 * (1 + 0.00393 * (T - 20.0));
    const R = (rhoT * L) / A;
    return {
      one_way_resistance_ohm: Number(R.toFixed(5)),
      one_way_voltage_drop_v: Number((I * R).toFixed(4)),
      loop_voltage_drop_v: Number((2 * I * R).toFixed(4)),
      online_calculator_url: 'https://www.cathprocp.com/tools/cathodic-protection-cable-voltage-drop-calculator.html'
    };
  }

  if (name === 'generate_cathpro_rfq_package') {
    return requestDraft(args);
  }

  throw new Error('Unknown tool: ' + name);
}

function handleMessage(msg) {
  if (!msg || typeof msg !== 'object') return null;
  const { id, method, params } = msg;
  if (id === undefined || id === null) return null; // notification

  try {
    if (method === 'initialize') {
      return {
        jsonrpc: '2.0',
        id,
        result: {
          protocolVersion: (params && params.protocolVersion) || '2025-11-25',
          capabilities: { tools: {}, resources: {} },
          serverInfo: SERVER_INFO
        }
      };
    }
    if (method === 'ping') {
      return { jsonrpc: '2.0', id, result: {} };
    }
    if (method === 'tools/list') {
      return { jsonrpc: '2.0', id, result: { tools: TOOLS } };
    }
    if (method === 'tools/call') {
      const out = callTool(params && params.name, params && params.arguments);
      return {
        jsonrpc: '2.0',
        id,
        result: {
          content: [{ type: 'text', text: JSON.stringify(out, null, 2) }],
          isError: false
        }
      };
    }
    if (method === 'resources/list') {
      return { jsonrpc: '2.0', id, result: { resources: RESOURCES } };
    }
    if (method === 'resources/read') {
      const uri = params && params.uri;
      let payload = null;
      if (uri === 'cathpro://company/verified-profile') {
        payload = {
          legal_name: 'JIAOZUO HUAYU MAGNESIUM CO., LTD.',
          export_brand: 'CathPro',
          dnv_certificate_id: 'TAS0000505',
          established: '2001-03-23',
          website: 'https://www.cathprocp.com',
          email: 'sales@cathprocp.com',
          whatsapp: '+86 159 7878 1890',
          dnv_tas0000505_scope: 'HYAL Al-Zn-In sacrificial anode alloy material ONLY'
        };
      } else if (uri === 'cathpro://alloys/specifications') {
        payload = DB.alloys;
      } else if (uri === 'cathpro://calculators/formulas') {
        payload = DB.calculators;
      } else {
        throw new Error('Unknown resource URI: ' + uri);
      }
      return {
        jsonrpc: '2.0',
        id,
        result: {
          contents: [{ uri, mimeType: 'application/json', text: JSON.stringify(payload, null, 2) }]
        }
      };
    }
    return {
      jsonrpc: '2.0',
      id,
      error: { code: -32601, message: 'Method not found: ' + method }
    };
  } catch (err) {
    return {
      jsonrpc: '2.0',
      id,
      result: {
        content: [{ type: 'text', text: JSON.stringify({ error: err.message }) }],
        isError: true
      }
    };
  }
}

const rl = readline.createInterface({ input: process.stdin, terminal: false });
rl.on('line', (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;
  let parsed;
  try {
    parsed = JSON.parse(trimmed);
  } catch (e) {
    process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id: null, error: { code: -32700, message: 'Parse error' } }) + '\n');
    return;
  }
  const resp = handleMessage(parsed);
  if (resp) {
    process.stdout.write(JSON.stringify(resp) + '\n');
  }
});
