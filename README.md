# Corgi Astronaut Slurping Ramen in Zero Gravity

[![make.fun · u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)
[![rank](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/glenbergk-commits/corgi-ramen/rank.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)
[![reward](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/glenbergk-commits/corgi-ramen/reward.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)

An entry for the make.fun bounty
[Corgi Astronaut Slurping Ramen in Zero Gravity](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8).

## The picture

Nobody warned the corgi that instant ramen behaves differently
in orbit. The cup has tipped clean over, and its noodles have
made a break for it: one long strand is already drifting up past
the helmet toward the window, and the rest are boiling out of
the cup in a ribbon that curls -- just barely -- past the tips
of his chopsticks.

The dog himself is having the time of his life. He floats in a
spacesuit built for a much longer animal, helmet on, hind legs
paddling at nothing, one paw stretched out with the chopsticks
and his tongue out with them. His eyes never leave the noodles.
Earth turns quietly in the round window behind him, the soup
has given up on gravity entirely and travels in perfect little
spheres, and somewhere in the lower right a single noodle has
escaped all the way to the wall panel and is not coming back.

It is one dog, one cup and one hopeless, cheerful chase, and
the whole story is told by the picture alone.

## How it is made

- `artwork.py` paints the scene with Pillow from fixed
  coordinates only -- no randomness anywhere -- so every run
  produces a byte-identical PNG that can be regenerated and
  compared at any time. The scene is painted at four times its
  final size and downscaled once, which keeps the edges smooth.
- `entry.png` is the finished picture, 1024 by 1024 pixels.
- `main.py` is the program the grader runs. Using nothing but
  the standard library, it copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`) and
  verifies the copy byte for byte.

## Regenerating the picture

```sh
pip install pillow
python3 artwork.py entry.png
```

## License

MIT — see `LICENSE`.
