import json
import subprocess
import sys
import unittest


class TestCathProMcpServer(unittest.TestCase):
    def _send_requests(self, requests):
        payload = "\n".join(json.dumps(r) for r in requests) + "\n"
        proc = subprocess.run(
            [sys.executable, "-m", "cathpro_cp.mcp_server"],
            input=payload,
            capture_output=True,
            text=True,
            check=True,
        )
        return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]

    def test_mcp_stdio_roundtrip(self):
        resps = self._send_requests(
            [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "ping"},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {"name": "search_cathpro_anodes", "arguments": {"query": "ZR-03", "limit": 5}},
                },
                {
                    "jsonrpc": "2.0",
                    "id": 5,
                    "method": "tools/call",
                    "params": {
                        "name": "size_sacrificial_anode_dnv_nace",
                        "arguments": {"mean_current_a": 4.5, "design_life_years": 25, "environment": "seawater", "utilization_factor": 0.9},
                    },
                },
                {
                    "jsonrpc": "2.0",
                    "id": 6,
                    "method": "tools/call",
                    "params": {
                        "name": "calculate_dwight_groundbed_resistance",
                        "arguments": {"soil_resistivity_ohm_cm": 3500, "anode_count": 4, "length_m": 2.0, "diameter_m": 0.2, "spacing_m": 3.0},
                    },
                },
                {
                    "jsonrpc": "2.0",
                    "id": 7,
                    "method": "tools/call",
                    "params": {
                        "name": "calculate_cp_cable_voltage_drop",
                        "arguments": {"current_a": 10, "one_way_length_m": 50, "cross_section_mm2": 16},
                    },
                },
                {
                    "jsonrpc": "2.0",
                    "id": 8,
                    "method": "tools/call",
                    "params": {
                        "name": "generate_cathpro_rfq_package",
                        "arguments": {"sku_or_product": "HP 32D5 magnesium", "quantity": "100 pcs", "destination_country": "United States"},
                    },
                },
                {"jsonrpc": "2.0", "id": 9, "method": "resources/list"},
                {"jsonrpc": "2.0", "id": 10, "method": "resources/read", "params": {"uri": "cathpro://company/verified-profile"}},
            ]
        )
        by_id = {r["id"]: r for r in resps}
        self.assertEqual(len(resps), 10)
        self.assertEqual(by_id[1]["result"]["serverInfo"]["name"], "cathpro-cp-mcp")
        self.assertEqual(by_id[2]["result"], {})
        self.assertEqual(len(by_id[3]["result"]["tools"]), 5)

        search = json.loads(by_id[4]["result"]["content"][0]["text"])
        self.assertGreaterEqual(search["total_matches_returned"], 1)

        sizing = json.loads(by_id[5]["result"]["content"][0]["text"])
        self.assertAlmostEqual(sizing["required_net_alloy_mass_kg"], 547.5, places=1)

        rfq = json.loads(by_id[8]["result"]["content"][0]["text"])
        self.assertIn("FOB Qingdao", rfq["applicable_incoterm_policy"])
        self.assertIn("TAS0000505", rfq["dnv_certificate_note"])

        self.assertEqual(len(by_id[9]["result"]["resources"]), 3)
        profile = json.loads(by_id[10]["result"]["contents"][0]["text"])
        self.assertEqual(profile["dnv_certificate_id"], "TAS0000505")


if __name__ == "__main__":
    unittest.main()
