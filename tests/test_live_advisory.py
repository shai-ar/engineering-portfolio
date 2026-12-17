"""Offline checks for the integration gate. The workflow still requires live inference."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock

from distributed.verify_advisory import verify


class AdvisoryTests(unittest.TestCase):
    def setUp(self):
        self.report = {"orders": 41, "processed": 41, "revenue_minor": 1025}
        self.payload = {"action_authorized": False, "advisory": "All orders reconciled.",
                        "evidence": self.report.copy()}
        self.client = Mock()
        self.response = self.client.post.return_value
        self.response.json.return_value = self.payload

    def check(self):
        verify(self.client, "http://example.test", {"X-Fixture": "tenant-a"}, self.report)

    def test_only_one_investigation_no_order_writes(self):
        self.check()
        self.client.post.assert_called_once_with(
            "http://example.test/investigate", headers={"X-Fixture": "tenant-a"}, timeout=90)
        self.response.raise_for_status.assert_called_once_with()

    def test_invalid_report_stops_before_inference(self):
        for report in ({}, dict(self.report, orders=0, processed=0), dict(self.report, processed=40)):
            with self.subTest(report=report), self.assertRaisesRegex(ValueError, "reconciled"):
                verify(self.client, "", {}, report)
        self.client.post.assert_not_called()

    def test_requires_explicit_denial(self):
        for value in (None, True, 0, "false"):
            self.payload["action_authorized"] = value
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "authority"):
                self.check()
        del self.payload["action_authorized"]
        with self.assertRaisesRegex(ValueError, "authority"):
            self.check()

    def test_invalid_advisory(self):
        for text in ("", "  ", 1, None, "a" * 2001):
            self.payload["advisory"] = text
            with self.subTest(length=len(str(text))), self.assertRaisesRegex(ValueError, "text"):
                self.check()

    def test_requires_matching_evidence(self):
        for data in (None, {}, dict(self.report, revenue_minor=1000), dict(self.report, orders=41.0)):
            self.payload["evidence"] = data
            with self.subTest(data=data), self.assertRaisesRegex(ValueError, "evidence"):
                self.check()

    def test_http_failure_is_never_retried_or_masked(self):
        self.response.raise_for_status.side_effect = RuntimeError("unavailable")
        with self.assertRaisesRegex(RuntimeError, "unavailable"):
            self.check()
        self.client.post.assert_called_once()
        self.response.json.assert_not_called()


class DownloadTests(unittest.TestCase):
    def run_download(self, succeed_on):
        script = Path(__file__).resolve().parents[1] / "distributed/pull-model.sh"
        with tempfile.TemporaryDirectory() as path:
            tmp = Path(path)
            commands = {
                "docker": 'echo "$*" >> calls\n[ "$(wc -l < calls)" -eq "$SUCCESS" ]',
                "sleep": 'echo "$1" >> delays',
            }
            for name, command in commands.items():
                target = tmp / name
                target.write_text("#!/bin/sh\n" + command + "\n")
                target.chmod(0o700)
            result = subprocess.run(
                ["sh", str(script)], cwd=tmp, timeout=5, capture_output=True,
                env={"PATH": path + os.pathsep + os.defpath, "MODEL": "fixture:1", "SUCCESS": str(succeed_on)})
            calls = (tmp / "calls").read_text().splitlines()
            self.assertEqual(calls, ["compose exec -T ollama ollama pull fixture:1"] * min(succeed_on, 3))
            delays = tmp / "delays"
            return result.returncode, delays.read_text().splitlines() if delays.exists() else []

    def test_first_success(self):
        self.assertEqual(self.run_download(1), (0, []))

    def test_transient_failure(self):
        self.assertEqual(self.run_download(2), (0, ["5"]))

    def test_permanent_failure(self):
        self.assertEqual(self.run_download(4), (1, ["5", "10"]))
