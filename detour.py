"""How much longer is a walk along Delaunay edges than a straight line?

    python detour.py random    2,000 sets of 100 random dots
    python detour.py climb     start from 60 random dots and push the detour up
"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import Delaunay

RESULTS = Path(__file__).parent / "results"
CLIMB_SECONDS = 55


def delaunay_edges(points):
    tri = Delaunay(points).simplices
    edges = np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [0, 2]]])
    edges.sort(axis=1)
    return np.unique(edges, axis=0)


def worst_detour(points):
    """Longest walk divided by straight distance, over all pairs of dots."""
    n = len(points)
    edges = delaunay_edges(points)
    length = np.linalg.norm(points[edges[:, 0]] - points[edges[:, 1]], axis=1)
    graph = coo_matrix((length, (edges[:, 0], edges[:, 1])), (n, n)).tocsr()
    walk = dijkstra(graph, directed=False)
    straight = np.linalg.norm(points[:, None] - points[None], axis=2)
    np.fill_diagonal(straight, np.inf)
    return float((walk / straight).max())


def random_sets(part):
    rng = np.random.default_rng(23000 + part)
    return [worst_detour(rng.random((100, 2))) for _ in range(500)]


def climb(seed):
    """Move one dot at a time and keep the move if the worst detour gets longer."""
    rng = np.random.default_rng(seed)
    points = rng.random((60, 2))
    best = worst_detour(points)
    snapshots = [(best, points.tolist())]
    tries, start = 0, time.time()
    while (elapsed := time.time() - start) < CLIMB_SECONDS:
        step = 0.12 * (1 - elapsed / CLIMB_SECONDS) ** 2 + 0.002
        moved = points.copy()
        moved[rng.integers(60)] += rng.normal(0, step, 2)
        tries += 1
        if moved.min() < 0 or moved.max() > 1:
            continue
        value = worst_detour(moved)
        if value > best:
            points, best = moved, value
            snapshots.append((best, points.tolist()))
    return best, tries, snapshots


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("random", "climb"):
        sys.exit(__doc__)
    RESULTS.mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        if mode == "random":
            values = np.concatenate(list(pool.map(random_sets, range(4))))
            print(f"{len(values)} sets, middle {np.median(values):.3f}, longest {values.max():.3f}")
            (RESULTS / "random.json").write_text(json.dumps(values.tolist()))
        else:
            runs = sorted(pool.map(climb, range(4)), key=lambda r: -r[0])
            for best, tries, snapshots in runs:
                print(f"{best:.4f} after {tries} tries, {len(snapshots)} steps up")
            best = {"all": [r[0] for r in runs], "tries": runs[0][1], "snaps": runs[0][2]}
            (RESULTS / "climb.json").write_text(json.dumps(best))


if __name__ == "__main__":
    main()
