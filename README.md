# 8Ball Pool

A desktop 8-ball pool game written in Python with Pygame. Play with a friend on the same computer, or against a bot with three difficulty levels.

![Aim and shoot](8ball-screenshots/features/01-aim.png)

## Run it

Requires Python 3.12.

```
python -m pip install -r requirements.txt
python program.py
```

## How to play

- Move the mouse to aim. The ball travels away from the cursor.
- Hold the left button and move farther from the cue ball for more power, then release to shoot.
- After the cue ball is potted, the next player clicks to place it.
- Press Esc to pause.

## Features

- Hand-written physics: friction, cushion bounces and ball collisions based on conservation of momentum
- Solids and stripes, foul detection, and an immediate loss for potting the 8 early
- Bot levels: Easy aims at a random ball, Medium at the nearest one, Hard computes a shot to a pocket

## Structure

| File | Role |
| --- | --- |
| `Main.py` | Game loop, pause and rules screens |
| `Menu.py` | Main menu |
| `game/Table.py` | Table, turns, fouls and winning |
| `game/Ball.py` | Ball movement and collisions |
| `game/Cue.py` | Aiming and shooting |
| `game/BotPlayer.py` | Computer player |
| `game/PlayerTracker.py` | Potted and remaining balls |

## Credits

Menu background: photo by Collen McGee, U.S. Army, public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Grand_Reopening_for_Warrior_Zone_8092925.jpg). Cropped and darkened. Its use does not imply endorsement.
