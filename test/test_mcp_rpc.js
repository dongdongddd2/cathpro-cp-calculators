'use strict';
const assert = require('assert');
const { spawnSync } = require('child_process');
const path = require('path');

const serverBin = path.join(__dirname, '..', 'bin', 'cathpro-cp-mcp.js');
const requests = [
  { jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: '2025-11-25', capabilities: {}, clientInfo: { name: 'test', version: '1.0' } } },
  { jsonrpc: '2.0', id: 2, method: 'tools/list', params: {} },
  { jsonrpc: '2.0', id: 3, method: 'tools/call', params: { name: 'search_cathpro_anodes', arguments: { query: 'ZR-03', limit: 3 } } },
  { jsonrpc: '2.0', id: 4, method: 'tools/call', params: { name: 'size_sacrificial_anode_dnv_nace', arguments: { mean_current_a: 4.5, design_life_years: 25, environment: 'seawater', utilization_factor: 0.9 } } },
  { jsonrpc: '2.0', id: 5, method: 'tools/call', params: { name: 'generate_cathpro_rfq_package', arguments: { sku_or_product: 'HP-32D5 Magnesium Anode', quantity: '200 pcs', destination_country: 'United States' } } },
  { jsonrpc: '2.0', id: 6, method: 'resources/read', params: { uri: 'cathpro://company/verified-profile' } }
];

const input = requests.map((r) => JSON.stringify(r)).join('\n') + '\n';
const proc = spawnSync(process.execPath, [serverBin], { input, encoding: 'utf8' });
assert.strictEqual(proc.status, 0, 'MCP process failed: ' + proc.stderr);

const lines = proc.stdout.trim().split('\n').map((l) => JSON.parse(l));
assert.strictEqual(lines.length, 6, 'Expected 6 JSON-RPC responses');
assert.strictEqual(lines[0].result.serverInfo.name, 'cathpro-cp-mcp');
assert.strictEqual(lines[1].result.tools.length, 5);

const searchRes = JSON.parse(lines[2].result.content[0].text);
assert(searchRes.total_matches_returned >= 1, 'Expected ZR-03 match');

const sizeRes = JSON.parse(lines[3].result.content[0].text);
assert.strictEqual(sizeRes.required_net_alloy_mass_kg, 547.5);

const rfqRes = JSON.parse(lines[4].result.content[0].text);
assert(rfqRes.applicable_incoterm_policy.includes('FOB Qingdao or EXW Jiaozuo'), 'US Mg compliance missing');

const resRead = JSON.parse(lines[5].result.contents[0].text);
assert.strictEqual(resRead.dnv_certificate_id, 'TAS0000505');

console.log('MCP_JSON_RPC_TESTS_OK: 6/6 passed');
