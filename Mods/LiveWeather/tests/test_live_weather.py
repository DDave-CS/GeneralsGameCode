"""Offline tests for live_weather.py. Run: python -m unittest discover Mods/LiveWeather/tests"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import live_weather as lw  # noqa: E402


def obs(code=0, snow=0.0, rain=0.0, wind=0.0, time="2026-12-19T14:30"):
    return lw.Observation("Testville", 0.0, 0.0, time, code, snow, rain, wind)


class TimeOfDayTests(unittest.TestCase):
    def test_hours_map_to_presets(self):
        expected = {0: "NIGHT", 4: "NIGHT", 5: "MORNING", 10: "MORNING", 11: "AFTERNOON",
                    16: "AFTERNOON", 17: "EVENING", 19: "EVENING", 20: "NIGHT", 23: "NIGHT"}
        for hour, preset in expected.items():
            self.assertEqual(lw.time_of_day_for_hour(hour), preset, hour)


class ConditionTests(unittest.TestCase):
    def test_snow_code(self):
        self.assertEqual(lw.condition_for(obs(code=73)), "snow")

    def test_snowfall_without_snow_code(self):
        self.assertEqual(lw.condition_for(obs(code=3, snow=0.2)), "snow")

    def test_rain(self):
        self.assertEqual(lw.condition_for(obs(code=61)), "rain")

    def test_clear(self):
        self.assertEqual(lw.condition_for(obs(code=2)), "clear")


class GameWeatherTests(unittest.TestCase):
    def test_clear_disables_snow(self):
        game = lw.to_game_weather(obs(code=0))
        self.assertFalse(game.snow_enabled)

    def test_heavy_windy_snow_is_capped(self):
        game = lw.to_game_weather(obs(code=75, snow=10, wind=120, time="2026-12-19T21:00"))
        self.assertTrue(game.snow_enabled)
        self.assertEqual(game.snow_density, 4.0)
        self.assertEqual(game.snow_velocity, 8.0)
        self.assertEqual(game.snow_amplitude, 15.0)
        self.assertEqual(game.time_of_day, "NIGHT")

    def test_simulate_keeps_time(self):
        forced = lw.simulated(obs(time="2026-12-19T07:00"), "snow")
        self.assertEqual(lw.to_game_weather(forced).condition, "snow")
        self.assertEqual(lw.to_game_weather(forced).time_of_day, "MORNING")


class MapIniTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def block(self, code):
        o = obs(code=code, snow=1.0 if code == 75 else 0.0)
        return lw.weather_block(o, lw.to_game_weather(o))

    def test_creates_and_removes_own_file(self):
        path = lw.write_map_ini(self.dir, self.block(75))
        self.assertIn("SnowEnabled = Yes", path.read_text())
        lw.write_map_ini(self.dir, None)
        self.assertFalse(path.exists())

    def test_keeps_author_content_and_replaces_block(self):
        path = self.dir / "map.ini"
        path.write_text("; author stuff\nObject Foo\nEnd\n")
        lw.write_map_ini(self.dir, self.block(75))
        lw.write_map_ini(self.dir, self.block(0))
        text = path.read_text()
        self.assertIn("Object Foo", text)
        self.assertEqual(text.count(lw.BLOCK_START), 1)
        self.assertIn("SnowEnabled = No", text)
        self.assertTrue((self.dir / "map.ini.before-liveweather").exists())
        lw.write_map_ini(self.dir, None)
        self.assertEqual(path.read_text(), "; author stuff\nObject Foo\nEnd\n")

    def test_live_weather_ini(self):
        o = obs(time="2026-12-19T18:00")
        path = lw.write_live_weather_ini(self.dir, o, lw.to_game_weather(o))
        self.assertIn("TimeOfDay = 3", path.read_text())


if __name__ == "__main__":
    unittest.main()
