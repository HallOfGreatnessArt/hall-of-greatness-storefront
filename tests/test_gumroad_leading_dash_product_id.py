import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from gumroad_cli_args import product_page_command


class GumroadLeadingDashProductIdTests(unittest.TestCase):
    def test_preview_keeps_flags_before_end_of_options_marker(self):
        args = product_page_command(
            "preview", "-xxDky4SN6tySBvz5Vjm7w==", "landing.html",
            flags=("--json", "--no-input", "--non-interactive"),
        )
        marker = args.index("--")
        self.assertEqual(args[marker + 1], "-xxDky4SN6tySBvz5Vjm7w==")
        self.assertEqual(args[marker + 2], "landing.html")
        self.assertLess(args.index("--json"), marker)
        self.assertLess(args.index("--no-input"), marker)

    def test_url_command_supports_leading_dash_id_and_flags(self):
        args = product_page_command(
            "url", "-xxDky4SN6tySBvz5Vjm7w==",
            flags=("--json", "--jq", ".product.landing_url", "--no-input", "--non-interactive"),
        )
        marker = args.index("--")
        self.assertEqual(args[marker + 1], "-xxDky4SN6tySBvz5Vjm7w==")
        self.assertEqual(args[-1], "-xxDky4SN6tySBvz5Vjm7w==")
        self.assertLess(args.index("--jq"), marker)

    def test_rejects_empty_id_and_unknown_action(self):
        with self.assertRaises(ValueError):
            product_page_command("preview", "")
        with self.assertRaises(ValueError):
            product_page_command("delete", "abc")


if __name__ == "__main__":
    unittest.main()
