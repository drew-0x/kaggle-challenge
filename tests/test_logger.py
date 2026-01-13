import logging
import unittest

from src.logger import logger, setup_logger


class TestLogger(unittest.TestCase):
    def setUp(self):
        logger.handlers.clear()
        logger.setLevel(logging.NOTSET)

    def test_logger_exists(self):
        self.assertIsInstance(logger, logging.Logger)

    def test_logger_name(self):
        self.assertEqual(logger.name, "app")

    def test_setup_logger_verbose_sets_info_level(self):
        setup_logger(verbose=True)
        self.assertEqual(logger.getEffectiveLevel(), logging.INFO)

    def test_setup_logger_non_verbose_adds_null_handler(self):
        setup_logger(verbose=False)
        has_null_handler = any(
            isinstance(h, logging.NullHandler) for h in logger.handlers
        )
        self.assertTrue(has_null_handler)

    def test_setup_logger_returns_none(self):
        result = setup_logger(verbose=True)
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
