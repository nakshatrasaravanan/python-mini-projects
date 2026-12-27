import csv
import tempfile
import unittest
from pathlib import Path

import client_delivery_pack


class ClientDeliveryPackTests(unittest.TestCase):
    def test_build_manifest_records_hash_and_warns_on_sensitive_filename(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "delivery"
            output = Path(temp_dir) / "output"
            root.mkdir()
            (root / "final.txt").write_text("hello", encoding="utf-8")
            (root / ".env").write_text("SECRET=value", encoding="utf-8")

            records, warnings = client_delivery_pack.build_manifest(root, output)

            self.assertEqual(len(records), 2)
            self.assertTrue(all(record["sha256"] for record in records))
            self.assertTrue(any(".env" in warning for warning in warnings))

    def test_main_generates_three_outputs(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "delivery"
            output = Path(temp_dir) / "output"
            root.mkdir()
            output.mkdir()
            (root / "final.pdf").write_bytes(b"example")

            records, warnings = client_delivery_pack.build_manifest(root, output)
            client_delivery_pack.write_csv(output / "delivery_manifest.csv", records)
            client_delivery_pack.write_handover(
                output / "handover.md",
                "Test Client",
                "Test Project",
                records,
                warnings,
            )
            client_delivery_pack.write_client_message(
                output / "client_message.txt",
                "Test Client",
                "Test Project",
                len(records),
            )

            self.assertTrue((output / "delivery_manifest.csv").exists())
            self.assertTrue((output / "handover.md").exists())
            self.assertTrue((output / "client_message.txt").exists())

            with (output / "delivery_manifest.csv").open(
                newline="", encoding="utf-8"
            ) as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["category"], "Document")


if __name__ == "__main__":
    unittest.main()
