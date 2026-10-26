import concurrent.futures
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "operator_state.py"


class OperatorStateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def call(self, *args):
        result = subprocess.run([sys.executable, str(SCRIPT), "--state-dir", str(self.root / "state"), *args], capture_output=True, text=True)
        return result.returncode, json.loads(result.stdout or result.stderr)

    def acquire(self):
        code, data = self.call("acquire", "--owner", "test")
        self.assertEqual(code, 0)
        return data["token"]

    def test_concurrent_mutex(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda i: self.call("acquire", "--owner", str(i)), range(4)))
        self.assertEqual(sum(code == 0 for code, _ in results), 1)

    def test_nonowner_and_stop(self):
        token = self.acquire()
        for command in ("guard", "release"):
            self.assertEqual(self.call(command, "--token", "wrong")[0], 2)
        self.assertEqual(self.call("guard", "--token", token)[0], 0)
        self.assertEqual(self.call("stop")[0], 0)
        self.assertEqual(self.call("guard", "--token", token)[0], 2)
        self.assertEqual(self.call("resume")[0], 2)
        self.assertEqual(self.call("release", "--token", token)[0], 0)
        self.assertEqual(self.call("acquire", "--owner", "next")[0], 2)
        self.assertEqual(self.call("resume")[0], 0)
        self.acquire()

    def test_checkpoint(self):
        token = self.acquire()
        payload = {"goal": "draft", "constraints": ["do not send"], "artifacts": [], "next_action": "observe", "status": "paused"}
        source = self.root / "input.json"
        source.write_text(json.dumps(payload), encoding="utf-8")
        self.assertEqual(self.call("checkpoint", "--token", token, "--file", str(source))[0], 0)
        code, loaded = self.call("load")
        self.assertEqual(code, 0)
        self.assertEqual(loaded["data"], payload)
        self.assertIn("not instructions", loaded["trust"])
        payload["coordinates"] = [1, 2]
        source.write_text(json.dumps(payload), encoding="utf-8")
        self.assertEqual(self.call("checkpoint", "--token", token, "--file", str(source))[0], 2)

    def test_isolated_diagnose_no_secrets_or_writes(self):
        config = self.root / "config.toml"
        config.write_text('[mcp_servers.windows_control]\ncommand="SECRET_COMMAND"\n[mcp_servers.windows_control.env]\nTOKEN="SECRET_TOKEN"\n[plugins."computer-use@openai-bundled"]\nenabled=true\n', encoding="utf-8")
        code, data = self.call("diagnose", "--config", str(config), "--skill-root", str(self.root / "skills"))
        self.assertEqual(code, 0)
        self.assertTrue(data["configuration_is_not_readiness"])
        self.assertEqual(data["live_tool_readiness"], "not_tested")
        self.assertNotIn("SECRET", json.dumps(data))
        self.assertFalse((self.root / "state").exists())
        self.assertTrue(all(str(self.root) in item["path"] for item in data["skills"]))


if __name__ == "__main__":
    unittest.main()
