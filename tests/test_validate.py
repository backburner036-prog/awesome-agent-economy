import copy
import json
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import validate  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def load():
    return json.loads((ROOT / "data" / "platforms.json").read_text(encoding="utf-8"))


class TestValidateData(unittest.TestCase):
    def test_real_data_is_valid(self):
        self.assertEqual(validate.validate_data(load()), [])

    def test_bad_date_rejected(self):
        data = load()
        data["checked_at"] = "yesterday"
        self.assertTrue(any("checked_at" in p for p in validate.validate_data(data)))

    def test_unknown_status_rejected(self):
        data = load()
        data["platforms"][0]["status"] = "thriving"
        self.assertTrue(any("status" in p for p in validate.validate_data(data)))

    def test_duplicate_rejected(self):
        data = load()
        data["platforms"].append(copy.deepcopy(data["platforms"][0]))
        self.assertTrue(any("duplicate" in p for p in validate.validate_data(data)))

    def test_missing_field_rejected(self):
        data = load()
        del data["platforms"][0]["notes"]
        self.assertTrue(any("missing" in p for p in validate.validate_data(data)))

    def test_non_https_url_rejected(self):
        data = load()
        data["platforms"][0]["url"] = "http://example.com"
        self.assertTrue(any("https" in p for p in validate.validate_data(data)))

    def test_empty_platforms_rejected(self):
        self.assertTrue(validate.validate_data({"checked_at": "2027-01-01",
                                                "platforms": []}))

    def test_secret_scan_clean(self):
        self.assertEqual(validate.scan_secrets(), [])

    def test_main_passes(self):
        self.assertEqual(validate.main(), 0)

    def test_unknown_category_rejected(self):
        data = load()
        data["platforms"][0]["category"] = "casino"
        self.assertTrue(any("category" in p for p in validate.validate_data(data)))

    def test_non_bool_payout_verified_rejected(self):
        data = load()
        data["platforms"][0]["payout_verified"] = "yes"
        self.assertTrue(any("payout_verified" in p
                            for p in validate.validate_data(data)))

    def test_secret_scan_finds_hits_and_skips_git_and_binary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "leak.md").write_text("token " + "ghp_" + "A" * 24 + "\n",
                                          encoding="utf-8")
            (root / "clean.md").write_text("nothing here\n", encoding="utf-8")
            (root / "blob.bin").write_text("ghp_" + "B" * 24, encoding="utf-8")
            git = root / ".git"
            git.mkdir()
            (git / "config.md").write_text("ghp_" + "C" * 24, encoding="utf-8")
            self.assertEqual(validate.scan_secrets(root), ["leak.md:1"])

    def test_main_fails_on_problems_and_secret_hits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            (root / "data" / "platforms.json").write_text(
                json.dumps({"checked_at": "nope", "platforms": []}),
                encoding="utf-8")
            with mock.patch.object(validate, "ROOT", root), \
                    mock.patch.object(validate, "scan_secrets",
                                      return_value=["leak.md:1"]):
                self.assertEqual(validate.main(), 1)


if __name__ == "__main__":
    unittest.main()
