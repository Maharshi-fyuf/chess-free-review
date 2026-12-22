import os
import unittest
from unittest.mock import patch

from engine_config import find_stockfish


class EngineConfigTests(unittest.TestCase):
    def test_override_has_priority(self):
        with patch.dict(os.environ, {"STOCKFISH_PATH": "custom-engine"}, clear=True):
            with patch("engine_config.shutil.which", return_value="/opt/custom-engine") as which:
                self.assertEqual(find_stockfish(), "/opt/custom-engine")
                which.assert_called_once_with("custom-engine")

    def test_invalid_override_does_not_silently_fall_back(self):
        with patch.dict(os.environ, {"STOCKFISH_PATH": "bad-location"}, clear=True):
            with patch("engine_config.shutil.which", return_value=None):
                with self.assertRaisesRegex(FileNotFoundError, "STOCKFISH_PATH"):
                    find_stockfish()

    def test_engine_on_path(self):
        with patch.dict(os.environ, {}, clear=True):
            with patch("engine_config.shutil.which", return_value="/usr/bin/stockfish") as which:
                self.assertEqual(find_stockfish(), "/usr/bin/stockfish")
                which.assert_called_once_with("stockfish")

    def test_system_candidate_when_path_is_missing(self):
        def lookup(command):
            return str(command) if str(command).endswith("stockfish") and str(command) != "stockfish" else None

        with patch.dict(os.environ, {}, clear=True):
            with patch("engine_config.os.name", "posix"):
                with patch("engine_config.shutil.which", side_effect=lookup):
                    self.assertEqual(find_stockfish(), "/usr/games/stockfish")


if __name__ == "__main__":
    unittest.main()
