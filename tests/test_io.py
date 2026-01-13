import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from requests.auth import HTTPBasicAuth

from src.io import CountryCode, Kaggle, clear_folder, verify_folder


class TestCountryCode(unittest.TestCase):
    def test_country_code_values(self):
        self.assertEqual(CountryCode.UnitedKingdom.value, "GB")
        self.assertEqual(CountryCode.UnitedStates.value, "US")
        self.assertEqual(CountryCode.Korea.value, "KR")

    def test_country_code_from_value(self):
        code = CountryCode("GB")
        self.assertEqual(code, CountryCode.UnitedKingdom)

    def test_invalid_country_code_raises(self):
        with self.assertRaises(ValueError):
            CountryCode("INVALID")


class TestVerifyFolder(unittest.TestCase):
    def test_creates_missing_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            new_dir = os.path.join(tmpdir, "new_folder")
            self.assertFalse(os.path.exists(new_dir))
            verify_folder(new_dir)
            self.assertTrue(os.path.isdir(new_dir))

    def test_existing_directory_unchanged(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            verify_folder(tmpdir)
            self.assertTrue(os.path.isdir(tmpdir))


class TestClearFolder(unittest.TestCase):
    def test_clears_files_from_folder(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "test.txt")
            with open(test_file, "w") as f:
                f.write("test")
            self.assertTrue(os.path.exists(test_file))
            clear_folder(tmpdir)
            self.assertFalse(os.path.exists(test_file))

    def test_clears_subdirectories(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            subdir = os.path.join(tmpdir, "subdir")
            os.makedirs(subdir)
            self.assertTrue(os.path.exists(subdir))
            clear_folder(tmpdir)
            self.assertFalse(os.path.exists(subdir))


class TestKaggle(unittest.TestCase):
    def setUp(self):
        self.auth = HTTPBasicAuth("user", "pass")
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        import shutil

        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_init_sets_attributes(self):
        kaggle = Kaggle(self.auth, country_code="US", data_path=self.tmpdir)
        self.assertEqual(kaggle.country_code, "US")
        self.assertEqual(kaggle.data_path, self.tmpdir)

    def test_set_and_get_local_version(self):
        kaggle = Kaggle(self.auth, data_path=self.tmpdir)
        kaggle.set_local_version(42)
        version = kaggle.get_local_version()
        self.assertEqual(version, 42)

    def test_get_local_version_file_not_found(self):
        kaggle = Kaggle(self.auth, data_path=self.tmpdir)
        with self.assertRaises(FileNotFoundError):
            kaggle.get_local_version()

    @patch("src.io.requests.get")
    def test_check_latest_returns_version(self, mock_get):
        mock_response = MagicMock()
        mock_response.json.return_value = {"currentVersionNumberNullable": 115}
        mock_response.__enter__ = MagicMock(return_value=mock_response)
        mock_response.__exit__ = MagicMock(return_value=False)
        mock_get.return_value = mock_response

        kaggle = Kaggle(self.auth, data_path=self.tmpdir)
        version = kaggle.check_latest()
        self.assertEqual(version, 115)


if __name__ == "__main__":
    unittest.main()
