import unittest
import tempfile
from pathlib import Path
from harness.runner import get_revision_path, get_output_ref, record_manifest_output

class TestRevision(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.dir_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_get_revision_path_new_file(self):
        base_path = self.dir_path / "test_file.txt"
        resolved = get_revision_path(base_path)
        self.assertEqual(resolved, base_path)

    def test_get_revision_path_existing_file(self):
        base_path = self.dir_path / "test_file.txt"
        base_path.write_text("v1", encoding="utf-8")
        
        resolved = get_revision_path(base_path)
        expected = self.dir_path / "test_file_v2.txt"
        self.assertEqual(resolved, expected)

    def test_get_revision_path_multiple_existing(self):
        base_path = self.dir_path / "test_file.txt"
        base_path.write_text("v1", encoding="utf-8")
        (self.dir_path / "test_file_v2.txt").write_text("v2", encoding="utf-8")
        
        resolved = get_revision_path(base_path)
        expected = self.dir_path / "test_file_v3.txt"
        self.assertEqual(resolved, expected)

    def test_record_manifest_output_first_time(self):
        manifest = {}
        path_rec = {"path": "outputs/review_result.json", "sha256": "123"}
        record_manifest_output(manifest, "review_result_json", path_rec)
        self.assertEqual(manifest["outputs"]["review_result_json"], [path_rec])

    def test_record_manifest_output_convert_existing_dict(self):
        path_rec1 = {"path": "outputs/review_result.json", "sha256": "123"}
        manifest = {
            "outputs": {
                "review_result_json": path_rec1
            }
        }
        path_rec2 = {"path": "outputs/review_result_v2.json", "sha256": "456"}
        record_manifest_output(manifest, "review_result_json", path_rec2)
        self.assertEqual(manifest["outputs"]["review_result_json"], [path_rec1, path_rec2])

    def test_record_manifest_output_append_to_list(self):
        path_rec1 = {"path": "outputs/review_result.json", "sha256": "123"}
        manifest = {
            "outputs": {
                "review_result_json": [path_rec1]
            }
        }
        path_rec2 = {"path": "outputs/review_result_v2.json", "sha256": "456"}
        record_manifest_output(manifest, "review_result_json", path_rec2)
        self.assertEqual(manifest["outputs"]["review_result_json"], [path_rec1, path_rec2])

    def test_get_output_ref_dict(self):
        path_rec = {"path": "outputs/review_result.json", "sha256": "123"}
        manifest = {
            "outputs": {
                "review_result_json": path_rec
            }
        }
        ref = get_output_ref(manifest, "review_result_json")
        self.assertEqual(ref, path_rec)

    def test_get_output_ref_list(self):
        path_rec1 = {"path": "outputs/review_result.json", "sha256": "123"}
        path_rec2 = {"path": "outputs/review_result_v2.json", "sha256": "456"}
        manifest = {
            "outputs": {
                "review_result_json": [path_rec1, path_rec2]
            }
        }
        ref = get_output_ref(manifest, "review_result_json")
        self.assertEqual(ref, path_rec2)

    def test_get_output_ref_none(self):
        manifest = {}
        ref = get_output_ref(manifest, "non_existent")
        self.assertIsNone(ref)
