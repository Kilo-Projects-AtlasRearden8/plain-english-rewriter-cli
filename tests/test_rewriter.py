"""Tests for the plain-English rewriter."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from plain_english_rewriter.core import RewriterError, build_messages, call_endpoint, rewrite_text, save_result


class MockHandler(BaseHTTPRequestHandler):
    """A tiny OpenAI-compatible mock endpoint for offline tests."""

    MODE = "ok"

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        if self.MODE == "error":
            self.send_response(500)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"internal error")
            return
        if self.MODE == "badjson":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b"{not json")
            return
        choice = {"message": {"content": "REWRITTEN OUTPUT"}}
        data = json.dumps({"choices": [choice]}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args) -> None:
        pass


class CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = HTTPServer(("127.0.0.1", 0), MockHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()

    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}/v1"

    def test_call_endpoint_returns_content(self) -> None:
        content = call_endpoint(
            self.base_url(),
            "test-model",
            [{"role": "user", "content": "hello world"}],
        )
        self.assertEqual(content, "REWRITTEN OUTPUT")

    def test_call_endpoint_http_error(self) -> None:
        MockHandler.MODE = "error"
        try:
            with self.assertRaises(RewriterError):
                call_endpoint(self.base_url(), "m", [{"role": "user", "content": "x"}])
        finally:
            MockHandler.MODE = "ok"

    def test_call_endpoint_bad_json(self) -> None:
        MockHandler.MODE = "badjson"
        try:
            with self.assertRaises(RewriterError):
                call_endpoint(self.base_url(), "m", [{"role": "user", "content": "x"}])
        finally:
            MockHandler.MODE = "ok"

    def test_build_messages(self) -> None:
        messages = build_messages("The quick brown fox.", 6)
        self.assertEqual(messages[0]["role"], "system")
        self.assertIn("grade 6", messages[0]["content"])
        self.assertEqual(messages[1]["role"], "user")
        self.assertIn("The quick brown fox.", messages[1]["content"])

    def test_save_result_creates_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = save_result("hello", tmp, "notes.txt", 8)
            self.assertTrue(out.exists())
            self.assertEqual(out.read_text(encoding="utf-8"), "hello")
            self.assertIn("grade-8", out.name)
            self.assertTrue(out.name.endswith(".txt"))

    def test_rewrite_text_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = rewrite_text(
                "Artificial intelligence is changing how people learn.",
                grade=5,
                base_url=self.base_url(),
                model="mock-model",
                output_dir=tmp,
                input_name="lesson.txt",
            )
            self.assertEqual(result.rewritten, "REWRITTEN OUTPUT")
            self.assertEqual(result.grade, 5)
            self.assertEqual(result.model, "mock-model")
            self.assertEqual(Path(result.output_path).read_text(encoding="utf-8"), "REWRITTEN OUTPUT")
            self.assertIn("grade-5", Path(result.output_path).name)


class CLITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = HTTPServer(("127.0.0.1", 0), MockHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()

    def test_cli_stdin_writes_stdout_and_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "plain_english_rewriter",
                    "-",
                    "--grade",
                    "4",
                    "--base-url",
                    f"http://127.0.0.1:{self.port}/v1",
                    "--model",
                    "cli-mock",
                    "--output-dir",
                    tmp,
                ],
                input="Some long and complicated input text to rewrite.\n",
                capture_output=True,
                text=True,
                cwd=str(Path(__file__).resolve().parents[1]),
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stdout.strip(), "REWRITTEN OUTPUT")
            saved = list(Path(tmp).glob("*.txt"))
            self.assertEqual(len(saved), 1)
            self.assertIn("grade-4", saved[0].name)


if __name__ == "__main__":
    unittest.main()
