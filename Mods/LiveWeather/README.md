# LiveWeather (Phase 1)

This tool brings real-world weather into Zero Hour skirmish maps. `live_weather.py` fetches the current weather for a real place from [Open-Meteo](https://open-meteo.com/) (free, no API key) and writes a `Weather` override into a map's `map.ini`. The engine already loads `map.ini` as an override before each map (`GameLogic::loadMapINI`), so Phase 1 needs no engine changes.

EA has not endorsed and does not support this product.

## Requirements

- Python 3.9 or newer. It uses only the standard library, so there is nothing to `pip install`.
- A skirmish map in your user Maps folder. Retail maps are packed inside `.big` files, so use a map that lives in
  `Documents\Command and Conquer Generals Zero Hour Data\Maps\<MapName>\`.
  The easiest way to get one is to open an Alpine map in World Builder and use Save As.

## Use

These commands are for Windows PowerShell 5.1. Run them one line at a time, because PowerShell 5.1 does not accept `&&`. They assume the repo is cloned to `C:\Dev\GeneralsGameCode`.

```powershell
# One-time setup: clone and switch to this branch
cd C:\Dev
git clone https://github.com/DDave-CS/GeneralsGameCode.git
cd C:\Dev\GeneralsGameCode
git checkout live-weather

# Later updates: get the newest version of the branch
cd C:\Dev\GeneralsGameCode
git pull

# Go to the tool folder
cd C:\Dev\GeneralsGameCode\Mods\LiveWeather

# See what it would do, without writing anything
python live_weather.py --place "Zermatt" --dry-run

# Point at your map folder once per PowerShell window
$map = "$env:USERPROFILE\Documents\Command and Conquer Generals Zero Hour Data\Maps\MyAlpine"

# Write the real weather into the map
python live_weather.py --place "Knysna" --map-dir $map

# Force snow to test it, keeping the real place and time
python live_weather.py --place "Sydney" --simulate snow --map-dir $map

# Put the map back to its own defaults
python live_weather.py --clear --map-dir $map
```

If `python` is not found, try `py` instead. That is the Windows Python launcher.

`--game-dir` also writes `LiveWeather.ini` (time of day and condition) into the game folder. That file is used by the Phase 2 engine hook and is ignored until that hook exists.

## Safety

- Only a marked block in `map.ini` is changed. Anything the map author put there is kept, and the first run saves a copy as `map.ini.before-liveweather`.
- If the weather can't be fetched, the block is removed so the map uses its own defaults, and the script exits with code 1.
- Use this only for skirmish and single player. Weather differences between players would desync multiplayer.

## Checking it works (spec criterion 2)

1. Run it with `--simulate snow` on your copied map, start a skirmish on that map, and you should see snow.
2. Run it with `--simulate clear` (or `--place Sydney` in summer), start again, and there should be no snow.

## Tests

```powershell
cd C:\Dev\GeneralsGameCode
python -m unittest discover Mods\LiveWeather\tests
```

## Phase 1 limits

- The game has only snow. Rain is detected and reported but shows as clear until Phase 3.
- Time of day is computed but not applied until the Phase 2 engine hook.
