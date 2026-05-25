# Hill Climb Racing — Python Edition

A 2D Hill Climb Racing–style game built with Python and Pygame.

Drive your car over procedurally generated hilly terrain, collect fuel and coins,
and travel as far as possible without flipping over or running out of fuel!

## Screenshot

```
   ☁                    ☁
  ⛰️⛰️      🚗              ⛰️⛰️
 ~~~~~~~~~~~~\____/~~/\~~~~~/\~~~~
     🟡  ⛽       🟡     ⛽
```

## Installation

1. **Install Python 3.8+** (if not already installed):
   https://www.python.org/downloads/

2. **Install Pygame:**
   ```
   pip install pygame
   ```

3. **Run the game:**
   ```
   python hill_climb.py
   ```

## Controls

| Key              | Action             |
|------------------|---------------------|
| `→` / `D`       | Accelerate          |
| `←` / `A`       | Brake / Reverse     |
| `SPACE`          | Start / Restart     |
| `R`              | Restart (Game Over) |
| `ESC`            | Quit                |

## Features

- **Procedural terrain** — Infinite scrolling hills generated with layered sine waves
- **Car physics** — Gravity, slope-based rotation, ground contact, air time
- **Suspension effect** — Bouncy wheels for a satisfying feel
- **Fuel system** — Fuel depletes while driving; collect ⛽ canisters to refuel
- **Coins** — Collect 💰 for bonus score
- **Difficulty scaling** — Hills get taller and steeper the further you go
- **Parallax background** — Mountains and clouds scroll at different speeds
- **Exhaust particles** — Visual flair behind the car
- **Sound effects** — Programmatically generated (no external files needed):
  - Engine rumble while accelerating
  - Crash noise on flip
  - Pickup sounds for fuel and coins
  - Background music loop
- **Start screen & Game Over screen** with stats
- **High score tracking** (per session)

## Project Structure

```
hillclimbpython/
├── hill_climb.py    # Complete game (single file)
└── README.md        # This file
```

## How It Works

### Terrain Generation
The terrain is built from 5 layered sine waves with random amplitudes, frequencies,
and phases. As the player drives further, a difficulty multiplier increases the wave
amplitudes, creating steeper hills.

### Car Physics
- **Gravity** pulls the car downward each frame
- **Acceleration** is applied along the terrain slope direction
- **Ground collision** snaps the car to the surface and zeroes vertical velocity
- **Rotation** smoothly interpolates toward the terrain slope angle
- **Flip detection** triggers Game Over when the car is upside down on the ground

### Sound
All sounds are generated in code using raw audio sample math — no `.wav` or `.mp3`
files needed. The game uses sine waves, noise, and frequency sweeps.

## Customization

Key constants at the top of `hill_climb.py` you can tweak:

| Constant             | Default | Description                         |
|----------------------|---------|-------------------------------------|
| `MAX_SPEED`          | 8.0     | Top car speed                       |
| `ACCELERATION`       | 0.25    | How fast the car speeds up          |
| `GRAVITY`            | 0.4     | Downward pull strength              |
| `MAX_FUEL`           | 100.0   | Starting fuel amount                |
| `FUEL_CONSUMPTION`   | 0.03    | Fuel used per frame while driving   |
| `FUEL_PICKUP_AMOUNT` | 25.0    | Fuel restored per canister          |
| `TERRAIN_MAX_HILL`   | 180     | Maximum hill height variation       |
