import csv, tempfile, unittest, os
import report

class T(unittest.TestCase):
    def rows(self):
        return list(csv.DictReader(open("orders.csv")))
    def test_clean(self):
        rows, dropped = report.clean(self.rows())
        self.assertEqual(len(rows), 4)
        self.assertEqual(dropped, 3)  # duplicate, cancelled, bad qty
    def test_summary(self):
        rows, _ = report.clean(self.rows())
        s = report.summarize(rows)
        self.assertEqual(s["revenue"], 300 + 90 + 1200 + 150)
        self.assertEqual(s["top_products"][0][0], "Grinder")
    def test_outputs(self):
        d = tempfile.mkdtemp()
        report.main("orders.csv", d)
        self.assertTrue(os.path.exists(os.path.join(d, "report.md")))
        self.assertTrue(os.path.exists(os.path.join(d, "clean_orders.csv")))

if __name__ == "__main__":
    unittest.main()
