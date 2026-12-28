# delaunay-detour

Put some dots on paper and connect them with a Delaunay triangulation. Now walk from one dot to another along the lines. How much longer can that be than going straight?

The exact worst case was open for almost 40 years. A new [paper](https://arxiv.org/abs/2612.41435) proves that it is about 1.5935. This is my own small test of how close you get with simple tools.

![The longest detour I found](detour.png)

- **Random dots:** 2,000 sets of 100 dots. The worst detour in a set is usually around 1.35, and the longest one was 1.48.
- **Climbing:** start with 60 random dots, move one a little, and keep the move if the worst detour gets longer. Four starts of 55 seconds gave 1.500, 1.490, 1.490 and 1.446.

So random dots do not get near the limit, and a minute of climbing does not reach it either.

## Run it

```
pip install -r requirements.txt
python detour.py random
python detour.py climb
python plot.py
```

`random` gives the same numbers every time. `climb` stops after a fixed time, so it depends on your PC.

The proofs and the programs that check them are in the [authors' repository](https://github.com/MoGuanlin/Ramulus). Nothing here checks the proof.
