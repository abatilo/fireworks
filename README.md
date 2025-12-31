# Fireworks

A spectacular ASCII fireworks show right in your terminal.

```
                    *  .  *
               .  *  *  .  *  .
            *  .  ✦  ●  ✦  .  *
         .  *  ◆  ✧  @  ✧  ◆  *  .
            *  .  ✦  ●  ✦  .  *
               .  *  *  .  *  .
                    *  .  *
                       |
                       |
                       :
                       .
```

## Features

- **6 Explosion Types**: Circle, star, double-ring, spiral, heart, and ring patterns
- **Realistic Physics**: Particles with gravity, drag, and momentum
- **Colorful Display**: Full terminal color support with brightness fading
- **Rocket Trails**: Watch rockets ascend before they burst
- **Celebration Messages**: Random encouraging messages appear during the show
- **Interactive**: Launch your own fireworks or enable chaos mode

## Installation

```bash
git clone https://github.com/alexeldeib/fireworks.git
cd fireworks
```

## Usage

### Docker (Recommended)

```bash
docker run -it --rm ghcr.io/alexeldeib/fireworks
```

### From Source

```bash
python fireworks.py
```

Or with uv:

```bash
uv run fireworks.py
```

## Controls

| Key | Action |
|-----|--------|
| `SPACE` | Launch fireworks |
| `R` | Toggle rapid fire mode |
| `Q` | Quit the show |

## Requirements

- Python 3.10+
- A terminal with color support
- curses (included with Python on macOS/Linux)

## License

MIT
