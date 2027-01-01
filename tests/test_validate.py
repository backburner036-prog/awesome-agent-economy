import copy
import json
import sys
import unittest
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


if __name__ == "__main__":
    unittest.main()
