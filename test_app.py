import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

import app


class JarvisWebTests(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.JarvisHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def test_homepage_serves_chat_ui(self):
        with urlopen(self.base_url) as response:
            self.assertEqual(response.status, 200)
            self.assertIn(b"Jarvis Assistant", response.read())

    def test_health_check(self):
        with urlopen(f"{self.base_url}/healthz") as response:
            self.assertEqual(json.loads(response.read()), {"status": "ok"})

    @patch("app.jarvis.respond", return_value="Hello from Jarvis.")
    def test_chat_endpoint_returns_reply(self, mock_respond):
        request = Request(
            f"{self.base_url}/chat",
            data=json.dumps({"message": "hello"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request) as response:
            self.assertEqual(
                json.loads(response.read()),
                {"reply": "Hello from Jarvis."},
            )
        mock_respond.assert_called_once_with("hello")

    def test_chat_endpoint_rejects_invalid_json(self):
        request = Request(
            f"{self.base_url}/chat",
            data=b"not json",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as error:
            urlopen(request)
        self.assertEqual(error.exception.code, 400)
        self.assertEqual(
            json.loads(error.exception.read()),
            {"error": "Request body must be valid JSON"},
        )


if __name__ == "__main__":
    unittest.main()
