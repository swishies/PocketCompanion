# Pocket Companion

Raise a frost fox between adventures in World of Warcraft Forever. Pip can tag along as a tiny companion or open a play area when you board a flight. You can turn off automatic opening, and Pip never loses progress when you take a break.

![Pip jumping crystals and collecting stars in Trail Run](docs/assets/PocketCompanion-Trail-Run.gif)

*Shortened preview rendered from the addon's artwork and simulated controls.*

## Start playing

Type `/pocket` outside combat or click your fox. Drag the fox or panel to move it. Click your fox inside the panel for a pat. Feed berries, rename your companion and switch scarves as you level up.

- **Catch Stars** lasts 15 seconds. Click the large gold star before it moves.
- **Trail Run** lasts up to 45 seconds. Click the scene or **Jump** to clear crystals. Reach 15 seconds for Frostfall, 30 seconds for Suncrest, and the finish to meet Sunwing. Change homes with the button at the top left of the scene.

Progress and personal bests are saved per character. Combat hides the panel and pauses play. A panel that opened automatically on a taxi closes on landing. You can resume a paused round during the same session.

## Controls

| Command | Effect |
| --- | --- |
| `/pocket` | Toggle the play area |
| `/pocket show` | Bring Pip back |
| `/pocket hide` | Tuck Pip away until you open the panel again |
| `/pocket auto` | Toggle automatic opening on taxi rides |
| `/pocket art` | Switch between the illustrated backdrop and simple scenery |
| `/pocket reset` | Restore the default window position and keep progress |

## Installation and updates

Install [Pocket Companion on CurseForge](https://www.curseforge.com/wow/addons/pocket-companion) for WoW Forever once approved. Use **My Addons** to get updates. The addon needs no desktop companion, extra libraries or account login.

For a manual build, place only the inner `PocketCompanion` folder in the game's `Interface/AddOns` directory. Restart the game after adding artwork. Existing saves use the same `PocketCompanionDB` key.

## Development

The installable addon lives in `PocketCompanion/`. The artwork sources and packaging scripts live in `tools/`. The game reads the bundled textures directly. Offline tests simulate WoW events, saved data, drawing order and runner physics. They do not establish live client compatibility.

```sh
lua5.1 test/core.lua
lua5.1 test/trail.lua
PC_DEMO=game lua5.1 test/ui.lua
PC_DEMO=upgrade lua5.1 test/ui.lua
PC_DEMO=reload lua5.1 test/ui.lua
python3 tools/package.py
```

See [release instructions](docs/Release.md) and the [changelog](CHANGELOG.md).

## License

[All rights reserved](LICENSE). Pocket Companion is free to install and play.
