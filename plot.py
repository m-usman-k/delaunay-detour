"""Draw the longest detour from results/climb.json. Saves detour.png."""
import json

import matplotlib.pyplot as plt
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

from detour import RESULTS, delaunay_edges

value, points = json.loads((RESULTS / "climb.json").read_text())["snaps"][-1]
points = np.array(points)
edges = delaunay_edges(points)
length = np.linalg.norm(points[edges[:, 0]] - points[edges[:, 1]], axis=1)
graph = coo_matrix((length, (edges[:, 0], edges[:, 1])), (len(points),) * 2).tocsr()
walk, before = dijkstra(graph, directed=False, return_predecessors=True)
straight = np.linalg.norm(points[:, None] - points[None], axis=2)
np.fill_diagonal(straight, np.inf)
start, end = np.unravel_index(np.argmax(walk / straight), walk.shape)
path = [end]
while path[-1] != start:
    path.append(before[start, path[-1]])

fig, ax = plt.subplots(figsize=(7, 7))
for a, b in edges:
    ax.plot(*points[[a, b]].T, color="#c3c8d1", linewidth=1)
ax.scatter(*points.T, color="#0e0f12", s=14, zorder=3)
ax.plot(*points[[start, end]].T, color="#3b82f6", linewidth=2, linestyle="--", label="straight line")
ax.plot(*points[path].T, color="#f59e0b", linewidth=3, label=f"walk, {value:.3f} times as long")
ax.set_aspect("equal")
ax.axis("off")
ax.legend(loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.06))
fig.savefig("detour.png", dpi=130, bbox_inches="tight")
