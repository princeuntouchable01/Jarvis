import json
import unittest
from io import BytesIO
from unittest.mock import patch

import jarvis


class JarvisTests(unittest.TestCase):
    def test_greeting(self):
        self.assertIn("Hello!", jarvis.respond("hello"))

    def test_calculation(self):
        self.assertEqual(jarvis.respond("calculate 12 / 3 + 2"), "6.0")

    def test_rejects_unsafe_expression(self):
        reply = jarvis.respond("calculate __import__('os').getcwd()")
        self.assertIn("Calculation failed:", reply)

    def test_exit(self):
        self.assertIsNone(jarvis.respond("exit"))

    def test_echo(self):
        self.assertEqual(jarvis.respond("echo ready"), "ready")

    def test_research_requires_a_topic(self):
        self.assertIn("provide a topic", jarvis.respond("research"))

    @patch("jarvis.urlopen")
    def test_research_returns_summary_and_source(self, mock_urlopen):
        response_data = {
            "query": {
                "pages": [
                    {
                        "title": "Solar energy",
                        "extract": "Solar energy is energy from the Sun.",
                        "fullurl": "https://en.wikipedia.org/wiki/Solar_energy",
                    }
                ]
            }
        }
        mock_response = BytesIO(json.dumps(response_data).encode("utf-8"))
        mock_response.__enter__ = lambda self: self
        mock_response.__exit__ = lambda self, *args: None
        mock_urlopen.return_value = mock_response

        result = jarvis.respond("research solar energy")

        self.assertIn("Solar energy is energy from the Sun.", result)
        self.assertIn("https://en.wikipedia.org/wiki/Solar_energy", result)

    @patch("jarvis.urlopen", side_effect=TimeoutError("timed out"))
    def test_research_reports_network_errors(self, mock_urlopen):
        self.assertEqual(
            jarvis.respond("research climate"),
            "Research failed: timed out",
        )


if __name__ == "__main__":
    unittest.main()
