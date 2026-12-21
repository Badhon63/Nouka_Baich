# Nouka Baich 🛶

A side-view traditional Bengali boat race (*Nouka Baich*) built with Python and Pygame.

The race starts from a village haat-bazar ghat and ends at a *Gram Mela* ghat. You race three rival boats down the river while dodging hyacinth, oncoming boats and sudden storms with big waves that can capsize your boat.

<!-- Add a screenshot or GIF here, e.g.:
![Gameplay](docs/screenshot.png)
-->

## Features

- Race with 3 AI rivals, each with their own speed, lane-changing and skill
- Start at a haat-bazar ghat, finish at a village mela (≈75 seconds per race)
- **Storms:** a warning with red danger lanes, then big waves that capsize any boat they hit
- **Oncoming boats:** sail boats and thatched country boats coming towards you; side-step them by changing lane
- Water hyacinth obstacles that slow you down
- Stamina-based boost, live position and mini race track
- Results screen with finishing times

## Requirements

- Python 3.8+
- [Pygame](https://www.pygame.org/) 2.x

```bash
pip install pygame
```

## Run

```bash
python game.py
```

Run it from the project folder so the `assets/` directory is found.

## Controls

| Key | Action |
|---|---|
| `UP` / `DOWN` (or `W` / `S`) | Change lane |
| `SPACE` | Start race / boost (uses stamina) / race again |
| `R` | Restart |
| `F11` | Toggle fullscreen (`ESC` exits fullscreen) |

## Tips

- Red flashing lanes show where the next big wave will hit. Move to a safe lane.
- An orange ⚠ at the right edge means a boat is about to come from that lane.
- Boost is limited by stamina, so save it for overtaking or escaping danger.

## Project structure

```
nouka/
├── game.py          # the whole game
├── README.md
└── assets/
    ├── boat_frame1.png, boat_frame2.png   # rowing boat animation
    ├── bank_road.png                      # river bank strip
    ├── river_water.png                    # river
    ├── village_compound.png, village_house.png,
    │   primary_school.png, tree.png       # bank scenery
    ├── hyacinth.png
    └── clouds.png
```

The haat-bazar ghat, the mela ghat, the oncoming boats and the big waves are drawn in code, so they need no image files. If an image in `assets/` is missing, the game falls back where it can.

## Configuration

Gameplay values are constants near the top of `game.py` (`RACE_LEN`, `CAPSIZE_TIME`, `WS`, `BS`) and the `RIVALS` list (name, speed and skill of each rival).

## Credits

- Code: *your name*
- Artwork: *add where your images came from, e.g. AI-generated, hand-drawn or licensed*

## License

*Choose a license (for example MIT) and add a `LICENSE` file, or state that all rights are reserved.*
