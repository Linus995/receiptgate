import json
import tempfile
import unittest
from pathlib import Path

from receiptgate import append_ledger, verify_contract, verify_ledger
from receiptgate.mcp_server import handle


class VerifyContractTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_passing_contract(self):
        Path(self.cwd, "out.txt").write_text("hello receipt", encoding="utf-8")
        receipt = verify_contract({
            "task": "write file",
            "checks": [
                {"type": "file", "path": "out.txt", "contains": "receipt"},
                {"type": "command", "run": "python3 -c \"print('ok')\"",
                 "stdout_contains": "ok"},
            ],
        }, cwd=self.cwd)
        self.assertTrue(receipt["passed"], receipt)

    def test_false_done_claim_fails_closed(self):
        # Agent claims the report was written; it was not.
        receipt = verify_contract({
            "task": "write report",
            "checks": [{"type": "file", "path": "report.md", "min_bytes": 100}],
        }, cwd=self.cwd)
        self.assertFalse(receipt["passed"])

    def test_stale_file_fails(self):
        p = Path(self.cwd, "old.txt")
        p.write_text("x" * 200, encoding="utf-8")
        receipt = verify_contract({
            "task": "fresh artifact",
            "checks": [{"type": "file", "path": "old.txt",
                        "fresh_within_seconds": -1}],
        }, cwd=self.cwd)
        self.assertFalse(receipt["passed"])

    def test_json_field_min(self):
        Path(self.cwd, "data.json").write_text('{"count": 42}', encoding="utf-8")
        ok = verify_contract({"task": "data", "checks": [
            {"type": "json_field", "path": "data.json",
             "field": "count", "min": 10}]}, cwd=self.cwd)
        bad = verify_contract({"task": "data", "checks": [
            {"type": "json_field", "path": "data.json",
             "field": "count", "min": 100}]}, cwd=self.cwd)
        self.assertTrue(ok["passed"])
        self.assertFalse(bad["passed"])

    def test_command_failure_fails(self):
        receipt = verify_contract({"task": "tests", "checks": [
            {"type": "command", "run": "python3 -c \"raise SystemExit(3)\""}]},
            cwd=self.cwd)
        self.assertFalse(receipt["passed"])


class LedgerTest(unittest.TestCase):
    def test_hash_chain_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = str(Path(tmp) / "ledger.jsonl")
            for i in range(3):
                append_ledger(verify_contract(
                    {"task": f"t{i}", "checks": [
                        {"type": "command", "run": "true"}]}, cwd=tmp), ledger)
            self.assertTrue(verify_ledger(ledger)["passed"])
            lines = Path(ledger).read_text(encoding="utf-8").splitlines()
            entry = json.loads(lines[1])
            entry["passed"] = False  # tamper after issuance
            lines[1] = json.dumps(entry)
            Path(ledger).write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.assertFalse(verify_ledger(ledger)["passed"])


class McpTest(unittest.TestCase):
    def test_tools_list_and_call(self):
        listed = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        self.assertEqual(listed["result"]["tools"][0]["name"], "verify_contract")
        called = handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                         "params": {"name": "verify_contract", "arguments": {
                             "contract": {"task": "x", "checks": [
                                 {"type": "command", "run": "true"}]}}}})
        receipt = json.loads(called["result"]["content"][0]["text"])
        self.assertTrue(receipt["passed"])


if __name__ == "__main__":
    unittest.main()
