# Internet Network Design Simulator: Comprehensive Project Report

## 1. Project Overview & Motivation

### Why We Did It
The *Internet Network Design Simulator* was conceived as an educational and analytical tool to bridge the gap between abstract graph theory and real-world network engineering. In physical infrastructure, Internet Service Providers (ISPs) are faced with a fundamental dual-optimization problem:
1.  **Financial Cost:** Laying down physical fiber-optic cables is extremely expensive. The network must be built with the absolute minimum amount of cable necessary to ensure every router is connected.
2.  **Performance (Latency):** Packets traversing the network must reach their destination as quickly as possible. Taking a zigzagging, "cheap" route often results in unacceptable lag.

We developed this project to visually and mathematically demonstrate how classical computer science algorithms resolve these opposing forces.

### Why We Need It
Modern internet architecture cannot rely on brute-force planning or static lookup tables; the sheer scale of the global network guarantees hardware and memory exhaustion. We need this simulator to model how real networks:
*   Solve the infrastructure cost problem using efficient Minimum Spanning Trees (MST).
*   Solve the routing latency problem using fast shortest-path traversal.
*   Solve the global scaling (memory) problem using recursive geographic partitioning (Divide & Conquer).
By wrapping these complex algorithms into an interactive visualization, we provide an intuitive platform for engineers, students, and analysts to benchmark and verify standard routing protocols dynamically.

---

## 2. Project Architecture & File Structure

The project is structured in a clear, modular way to separate the backend graph algorithms from the user interface and data structures. Here is a comprehensive breakdown of every folder and important file in the workspace:

```text
algo/
│
├── main.py
├── README.md
├── PRESENTATION.md
├── REPORT.md (This file)
│
└── src/
    ├── models.py
    │
    ├── algorithms/
    │   ├── brute_force.py
    │   ├── dijkstra.py
    │   ├── divide_conquer.py
    │   └── kruskal.py
    │
    └── ui/
        ├── canvas.py
        └── main_window.py
```

### Root Directory
*   **`main.py`**: The main execution entry point for the application. It bootstraps the environment, initializes the PyQt6 application structure, instantiates the main window, and begins the GUI event loop. 
*   **`README.md`**: The user guide and operational manual. It instructs users on how to run the software and explains how to interact with GUI elements (buttons, visualization canvas, and report panels).
*   **`PRESENTATION.md`**: The high-level technical summary, acting as an executive presentation of the methodologies, algorithms, and visualization capabilities employed.

### `src/` (Source Code)

#### Core Data Models
*   **`models.py`**: Contains the foundational data classes and structs representing the network. Defines entities like `Node` (the routers), `Edge` (the fiber links containing cost/latency metrics), and the overall `Graph` data structures that the algorithms manipulate.

#### `algorithms/` (The Technical Engine)
*   **`kruskal.py`**: Implements Kruskal’s Algorithm utilizing a high-efficiency Union-Find (Disjoint Set) data structure with path compression. This file calculates the exact Minimum Spanning Tree (MST), determining the cheapest possible fiber layout connecting all nodes without loops.
*   **`dijkstra.py`**: Implements Dijkstra’s shortest-path algorithm using priority queues. It evaluates edge *latency* rather than cost, pre-computing the exact forwarding routing tables ("Next Hop") for every individual router to guarantee the fastest packet delivery.
*   **`divide_conquer.py`**: Implements Recursive Bisection to slice the graph hardware into smaller, distinct geographic regions. It solves the scaling problem by generating intra-region local backbones and inter-region gateways, demonstrating hierarchical "state-level" routing topologies.
*   **`brute_force.py`**: A strict verification engine. It uses an exhaustive backtracking simulation to physically generate every conceivable spanning tree combination for smaller network sets. It acts as the mathematical "Ground Truth" to verify the accuracy of the greedy Kruskal implementation.

#### `ui/` (User Interface & Visualization)
*   **`canvas.py`**: A custom PyQt6 painting widget responsible for all visual rendering. It handles the dynamic drawing of the routers (blue circles), the infrastructure lines, Kruskal frame-by-frame animations, colored bounding boxes for geographic partitions, and the live animation of packets traversing the network.
*   **`main_window.py`**: Defines the application's overall layout. It orchestrates the control panels, the routing table data views, report text boxes, and binds the front-end button click events to the backend algorithmic computations.

---

## 3. Detailed Algorithmic Operations

### Cost Optimization (Kruskal's Algorithm)
The software simulates laying cable by sorting all potential links by distance (cost). The Union-Find structure ensures that as affordable links are permanently added to the network (highlighted in red), cycle-forming redundant cables are instantly rejected. This builds the ultimate underlying physical "Backbone".

### Latency Optimization (Dijkstra's Algorithm)
For an individual router, structural cost does not matter—only speed. Dijkstra's establishes the localized "Next Hop" forwarding tables. When a packet is fired in the GUI from a Source to a Destination, it follows this strict algorithmic breadcrumb trail, providing visual proof of latency accumulation as it lands on each node in the shortest-path chain.

### Geographic Scaling (Divide & Conquer)
Instead of forcing a single router to map millions of global IP addresses (a flat $O(1)$ networking array that would break memory limits), the code recursively slices the canvas into green bounding boxes. It generates local inner routing (Thick Blue lines) and long-haul trunk routing (Thick Orange lines). Evaluating this hierarchy trades rapid $O(1)$ memory arrays for simulated recursive $O(\log n)$ tree computations, a necessary benchmarked trade-off for global scalability.

### Algorithmic Verification
The project does not assume its greedy pathways are correct. The system allows users to execute **Brute-Force Verification**, which forces the computer to calculate every theoretical connection matrix, proving experimentally that Kruskal's calculated matrix is the uncontested absolute mathematical minimum. This feature turns the application into a verifiable mathematical proof rather than just a drawing tool.