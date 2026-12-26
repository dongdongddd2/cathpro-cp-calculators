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

const SERVER_INFO = {
  name: 'cathpro-cp-mcp',
  version: '1.0.0',
};

const TOOLS = [
  {
    name: 'search_cathpro_anodes',
    description: 'Search 160+ verified CathPro sacrificial & ICCP anode SKUs (HYAL Al-Zn-In, ASTM B843 Mg, ASTM B418 Type I/II Zn & Zinc Ribbon, MMO Tubular/Linear/Ribbon, Reference Electrodes, SS316L Test Stations) by keyword, environment, or standard.',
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
    description: 'Calculate required net sacrificial anode alloy mass (kg) and anode count per DNV-RP-B401 / NACE SP0169, and return matching CathPro factory models.',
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
    description: 'Generate a complete direct-factory RFQ specification summary with verified compliance rules (DNV TAS0000505 HYAL alloy material scope, US Mg FOB Qingdao / EXW rule) and direct factory contact.',
    inputSchema: {
      type: 'object',
      required: ['sku_or_product', 'quantity', 'destination_country'],
      properties: {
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
      const qOk = !q || q.split(/\s+/).every((tok) => hay.includes(tok));
      const eOk = !env || hay.includes(env);
      return qOk && eOk;
    }).slice(0, limit);
    return {
      total_matches_returned: matches.length,
      manufacturer: 'JIAOZUO HUAYU MAGNESIUM CO., LTD. (Export Brand: CathPro)',
      rfq_contact: { email: 'sales@cathprocp.com', whatsapp: '+86 159 7878 1890', website: 'https://www.cathprocp.com' },
      matches
    };
  }

  if (name === 'size_sacrificial_anode_dnv_nace') {
    const I = Number(args.mean_current_a);
    const years = Number(args.design_life_years);
    const u = Number(args.utilization_factor) || 0.85;
    if (!(I > 0 && years > 0 && u > 0 && u <= 1.0)) {
      throw new Error('mean_current_a, design_life_years must be > 0 and utilization_factor in (0, 1].');
    }
    const envPresets = {
      seawater: { alloy: 'HYAL Al-Zn-In (DNV-RP-B401 Seawater <=30 C; HYAL alloy material certified under DNV TAS0000505)', cap: 2000.0, filter: 'hyal' },
      seabed_mud: { alloy: 'HYAL Al-Zn-In (DNV-RP-B401 Marine Sediment <=30 C; HYAL alloy material certified under DNV TAS0000505)', cap: 1500.0, filter: 'bracelet' },
      soil_high_resistivity: { alloy: 'High-Potential Magnesium ASTM B843 M1C (50% efficiency per ASTM G97)', cap: 1100.0, filter: 'hp-32d5' },
      soil_low_resistivity: { alloy: 'High-Purity Zinc ASTM B418 Type II (90% efficiency in soil)', cap: 740.0, filter: 'zr-02' }
    };
    const preset = envPresets[args.environment] || envPresets.seawater;
    const netMassKg = (I * years * 8760.0) / (u * preset.cap);
    const sampleModels = DB.skus.filter((s) => JSON.stringify(s).toLowerCase().includes(preset.filter)).slice(0, 4);
    return {
      standard_formula: 'M_net_kg = (I_mean_A * t_years * 8760) / (u * capacity_Ah_per_kg)',
      selected_alloy_basis: preset.alloy,
      design_capacity_ah_per_kg: preset.cap,
      utilization_factor: u,
      required_net_alloy_mass_kg: Number(netMassKg.toFixed(2)),
      online_calculator_url: 'https://www.cathprocp.com/tools/cathodic-protection-anode-calculator.html',
      recommended_cathpro_models: sampleModels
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
    const prod = String(args.sku_or_product || '');
    const dest = String(args.destination_country || '');
    const isUS = /\b(us|usa|united states|america|houston|los angeles|new york)\b/i.test(dest);
    const isMg = /\b(mg|magnesium|hp-|az63|az31|17d3|32d5|48d5|9d3)\b/i.test(prod);
    const incotermRule = (isUS && isMg)
      ? 'STRICT US MAGNESIUM COMPLIANCE: Quoted and supplied strictly on FOB Qingdao or EXW Jiaozuo terms only; US antidumping and countervailing duties (AD/CVD) and customs clearance are for the importer of record.'
      : 'Available on EXW Jiaozuo, FOB Qingdao, CFR, or CIF destination port terms.';
    return {
      supplier: 'JIAOZUO HUAYU MAGNESIUM CO., LTD. (Export Brand: CathPro)',
      dnv_certificate_id: 'TAS0000505',
      direct_rfq_email: 'sales@cathprocp.com',
      direct_whatsapp: '+86 159 7878 1890',
      requested_item: prod,
      requested_quantity: String(args.quantity || ''),
      destination: dest,
      applicable_incoterm_policy: incotermRule,
      dnv_certificate_note: 'DNV Type Approval Certificate TAS0000505 certifies CathPro HYAL Al-Zn-In sacrificial anode alloy material ONLY (valid 2025-09-19 to 2030-09-18).',
      standard_qc_deliverables: ['EN 10204 3.1 MTC', 'Heat-by-heat OES Spectrometer COA', 'Electrochemical Test Record', 'ISPM-15 Export Packing List & Certificate of Origin']
    };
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
