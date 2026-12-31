# Nouka Baich 🛶

A side-view traditional Bengali boat race (_Nouka Baich_) built with Python and Pygame.

The race starts from a village haat-bazar ghat and ends at a _Gram Mela_ ghat. You race three rival boats down the river while dodging hyacinth, oncoming boats and sudden storms with big waves that can capsize your boat.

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

## Play online

The game is published to GitHub Pages (built to WebAssembly with [pygbag](https://github.com/pygame-web/pygbag)):

**https://YOUR-USERNAME.github.io/YOUR-REPO/**

Keyboard only (no touch controls yet). Click the page once so it can receive key presses.

## Requirements

- Python 3.8+
- [Pygame](https://www.pygame.org/) 2.x

```bash
pip install pygame
```

## Run

```bash
python main.py
```

Run it from the project folder so the `assets/` directory is found.

## Controls

| Key                             | Action                                                                              |
| ------------------------------- | ----------------------------------------------------------------------------------- |
| **Hold `ENTER`**                | Row - the boat keeps moving while you hold it, and glides to a stop when you let go |
| **Hold `SPACE`** (with `ENTER`) | Boost - uses the BOOST bar, which refills when you stop boosting                    |
| `UP` / `DOWN` (or `W` / `S`)    | Change lane (you can also pick a lane before the start)                             |
| `ENTER` / `SPACE`               | Start the race / race again from the results screen                                 |
| `R`                             | Restart                                                                             |
| `M`                             | Sound on / off                                                                      |
| `F11`                           | Toggle fullscreen (`ESC` exits fullscreen)                                          |

## Tips

- Keep `ENTER` held the whole race - you only move while it is held.
- Use `SPACE` boost when rivals come alongside, or to escape danger.
- Red flashing lanes show where the next big wave will hit. Move to a safe lane.
- An orange ⚠ at the right edge means a boat is about to come from that lane.

## Sound

Put the sounds in `assets/sounds/` (the game also finds them in `assets/New folder/`):
`bg_song1`, `bg_song2`, `bg_song3` (plays while your boat is moving), `starting_crowd`, `ending_crowd`, `wave_sound` (when a wave capsizes a boat). `.mp3`, `.ogg` and `.wav` all work on desktop; the web build converts them to `.ogg` (needs `ffmpeg`).

## Project structure

```
nouka/
├── main.py          # the whole game (desktop + browser)
├── tools/build_web.py                      # makes small assets for the web build
├── .github/workflows/pages.yml             # auto-deploy to GitHub Pages
├── README.md
└── assets/
    ├── boat_frame1.png, boat_frame2.png   # rowing boat animation
    ├── bank_road.png                      # river bank strip
    ├── river_water.png                    # river
    ├── village_compound.png, village_house.png,
    │   primary_school.png, tree.png       # bank scenery
    ├── hyacinth.png, wave.png, small_boat.png
    ├── clouds.png
    └── sounds/                            # bg_song1-3, wave_sound, starting_crowd, ending_crowd
```

The haat-bazar ghat, the mela ghat, the oncoming boats and the big waves are drawn in code, so they need no image files. If an image in `assets/` is missing, the game falls back where it can.

## Configuration

Gameplay values are constants near the top of `main.py` (`RACE_LEN`, `CAPSIZE_TIME`, `WS`, `BS`) and the `RIVALS` list (name, speed and skill of each rival).

## Credits

- Code: _your name_
- Artwork: _add where your images came from, e.g. AI-generated, hand-drawn or licensed_

## License

_Choose a license (for example MIT) and add a `LICENSE` file, or state that all rights are reserved._
