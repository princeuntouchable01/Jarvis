import unittest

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


if __name__ == "__main__":
    unittest.main()
