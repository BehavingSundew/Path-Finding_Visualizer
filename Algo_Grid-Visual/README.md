# Shortest-Path Visualizer

An interactive **Pygame** and **Tkinter** visualization of pathfinding algorithms, animating wavefront distance expansion and rendering **all shortest paths** between a start and destination node.

## Features & Visual Flow
- **Animated Grid Setup:** Grid cells drop in with gravity (`FALLING`), followed by obstacle placement in **Random** (`10%–20%`, rounded up) or **Manual** mode.
- **Constrained Node Selection:**
  - **Start node:** Restricted to the top row (`r == 0`) with dim-overlay guidance.
  - **Destination node:** Restricted to the lower-right region (`r >= rows // 2 + 1`, `c >= floor(2 * cols / 3) + 1`), excluding obstacles and the start cell.
- **Grassfire BFS & All Shortest Paths:** Computes distance layers from the start node via 4-directional BFS and backtracks from the destination to find every shortest path, drawing each path with its own color and slight offset.
- **Polished UI States:** Breathing prompts/buttons, hover states, algorithm selector modal (with `Dijkstra (Future)` listed as upcoming), and a **Restart** button once complete.

## Quick Start

### Prerequisites
- Python 3 with `tkinter` available on your system
- `pygame`

### Installation & Run
```bash
git clone https://github.com/BehavingSundew/Path_Planning.git
cd Path_Planning
pip install -r requirements.txt
python3 src/main.py