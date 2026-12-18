import unittest, json
from pathlib import Path

r = json.loads(Path("report.json").read_text())


class Report(unittest.TestCase):
    def test_grain(self):
        keys = ["state", "status"]
        self.assertEqual(len(r), len({tuple(x[k] for k in keys) for x in r}))

    def test_reconciliation(self):
        self.assertTrue(
            sum(x["orders"] for x in r) == 99441
            and all(x["exceptions"] <= x["orders"] for x in r)
        )

    def test_complete(self):
        self.assertTrue(all(v is not None for row in r for v in row.values()))
