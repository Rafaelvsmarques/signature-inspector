import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from signature_inspector.fixtures import minimal_pdf
from signature_inspector.inspect_pdf import inspect_bytes, inspect_file, InspectionError, MAX_FILE_BYTES


class InspectorTests(unittest.TestCase):
    def test_no_visible_candidate_is_not_validation(self):
        report = inspect_bytes(minimal_pdf(False))
        self.assertEqual(report["byte_range_candidates"], [])
        self.assertEqual(report["trust_status"], "unknown_not_evaluated")

    def test_placeholder_range_hashes_match_manual_hash(self):
        data = minimal_pdf()
        report = inspect_bytes(data)
        item = report["byte_range_candidates"][0]
        self.assertTrue(item["bounds_valid"])
        self.assertTrue(item["two_segment_shape"])
        a, length, b, tail = item["range_values"]
        selected = data[a:a+length] + data[b:b+tail]
        self.assertEqual(item["coverage"]["selected_bytes_sha256"], hashlib.sha256(selected).hexdigest())
        self.assertEqual(report["file_sha256"], hashlib.sha256(data).hexdigest())
        self.assertTrue(item["coverage"]["gap_looks_like_hex_string"])
        self.assertEqual(item["coverage"]["bytes_after_second_segment"], 0)
        self.assertEqual(report["trust_status"], "unknown_not_evaluated")

    def test_appended_bytes_and_revision_tokens(self):
        baseline = inspect_bytes(minimal_pdf())
        extra = inspect_bytes(minimal_pdf(True, True))
        left = baseline["byte_range_candidates"][0]["coverage"]
        right = extra["byte_range_candidates"][0]["coverage"]
        self.assertEqual(left["selected_bytes_sha256"], right["selected_bytes_sha256"])
        self.assertNotEqual(baseline["file_sha256"], extra["file_sha256"])
        self.assertGreater(right["bytes_after_second_segment"], 0)
        self.assertTrue(right["eof_token_after_second_segment"])
        self.assertTrue(right["startxref_token_after_second_segment"])
        self.assertEqual(extra["lexical_markers"]["prev_name_count"], 1)
        self.assertEqual(extra["lexical_markers"]["eof_token_count"], 2)

    def test_malformed_array(self):
        report = inspect_bytes(b"%PDF-1.4\n/ByteRange [0 5 abc 20]")
        r = report["byte_range_candidates"][0]
        self.assertFalse(r["bounds_valid"])
        self.assertIsNone(r["coverage"])

    def test_out_of_bounds_and_negative_offsets(self):
        for value in (b"[0 5 9999 20]", b"[-1 5 20 5]", b"[0 5 0 -9]"):
            with self.subTest(value=value):
                r = inspect_bytes(b"%PDF-1.4\n/ByteRange " + value)["byte_range_candidates"][0]
                self.assertFalse(r["bounds_valid"])

    def test_bounds_valid_but_overlap_shape_invalid(self):
        r = inspect_bytes(b"%PDF-1.4\n/ByteRange [0 15 10 5]")["byte_range_candidates"][0]
        self.assertTrue(r["bounds_valid"])
        self.assertFalse(r["two_segment_shape"])
        self.assertIsNone(r["coverage"])

    def test_gap_shape_not_proof(self):
        data = bytearray(minimal_pdf())
        report = inspect_bytes(bytes(data))
        gap = report["byte_range_candidates"][0]["coverage"]["gap_offset"]
        data[gap] = ord("(")
        result = inspect_bytes(bytes(data))["byte_range_candidates"][0]
        self.assertTrue(result["two_segment_shape"])
        self.assertFalse(result["coverage"]["gap_looks_like_hex_string"])
        self.assertTrue(result["issues"])

    def test_marker_count_can_include_lexical_decoys(self):
        report = inspect_bytes(b"%PDF-1.4\n% /ByteRange [0 5 8 1]\n%%EOF\ntrailing")
        self.assertEqual(len(report["byte_range_candidates"]), 1)
        self.assertTrue(report["lexical_markers"]["non_whitespace_after_last_eof_token"])
        self.assertEqual(report["trust_status"], "unknown_not_evaluated")

    def test_array_length_and_candidate_cap(self):
        data = b"%PDF-1.4\n" + b"/ByteRange " * 70
        report = inspect_bytes(data)
        self.assertEqual(len(report["byte_range_candidates"]), 64)
        self.assertTrue(report["candidate_limit_reached"])
        invalid = inspect_bytes(b"%PDF-1.4\n/ByteRange [" + b"0 " * 300 + b"]")
        self.assertFalse(invalid["byte_range_candidates"][0]["bounds_valid"])

    def test_reject_non_pdf_and_size_limit(self):
        for data in (b"", b"missing header", b"%PDF-1.4" + b"x" * MAX_FILE_BYTES):
            with self.assertRaises(InspectionError):
                inspect_bytes(data)

    def test_read_only_input_and_cli_subprocess(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.pdf"
            generated = subprocess.run([sys.executable, "examples/create_fixture.py", str(path),
                                        "--variant", "appended"], capture_output=True, text=True)
            self.assertEqual(generated.returncode, 0, generated.stderr)
            before = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(inspect_file(path)["file_sha256"], before)
            run = subprocess.run([sys.executable, "-m", "signature_inspector", str(path)],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(json.loads(run.stdout)["file_sha256"], before)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)
            duplicate = subprocess.run([sys.executable, "examples/create_fixture.py", str(path)],
                                       capture_output=True, text=True)
            self.assertEqual(duplicate.returncode, 1)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)


if __name__ == "__main__":
    unittest.main()
