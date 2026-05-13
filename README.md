# Internet Network Design Simulator - User Guide

Welcome to the Internet Network Design Simulator! This application demonstrates the trade-offs in network engineering by visualizing Kruskal's Algorithm (for Minimum Spanning Trees), Dijkstra's Algorithm (for latency-based routing), and brute-force MST verification.

## Getting Started

This project uses Python's standard library plus one external dependency: **PyQt6** for the GUI.

If you are starting from a fresh environment, install the project dependencies first:

```powershell
pip install -r requirements.txt
```

To launch the simulator, ensure your virtual environment is activated and run the main entry point:

```powershell
python main.py
```

## Interface Overview

The GUI is divided into two primary sections:
*   **Left Canvas (Visualizer):** Displays the randomly generated nodes (routers) and potential fiber links. Blue circles represent routers, and dashed lines represent potential fiber links. 
*   **Right Panel (Data & Controls):** Displays the routing table of any selected node, the packet animation controls, and the execution correctness reports.

---

## Step-by-Step Functionality Guide

### 1. Generating a Network Topology
* **How to test**: Click the **"Generate Graph"** button located at the top-left of the window.
* **What to see**: The canvas displays a randomized graph of 8 nodes (blue circles) and potential fiber links (dashed lines) inside an $800\times600$ bounding box.
* **What it means**: The system assigns real-world simulation attributes: installation `cost` and transmission `latency` are assigned proportionally to the physical distances between the routers. It also pre-computes the shortest-path routing tables in the background.

### 2. Finding the Minimum Spanning Tree (MST)
* **How to test**: Click the **"Run Kruskal (MST)"** button.
* **What to see**: Solid red lines highlight the cheapest possible connected backbone. The bottom-right Report section updates to show the total structural cost.
* **What it means**: Kruskal's Algorithm (with a path-compressed Union-Find) calculates the cheapest way to connect all routers physically without creating redundant loops.

### 3. Reviewing Local Routing Tables
* **How to test**: Use your mouse to **click on any blue node (Router)** in the visual canvas.
* **What to see**: The Data panel on the top right updates to show the local forwarding table for that specific node.
* **What it means**: This table is populated using **Dijkstra’s Algorithm**. It ignores structural "cost" and focuses entirely on finding the absolute lowest `latency` paths to every other node. It shows the router exactly who the "Next Hop" is to get a packet to its destination as fast as possible.

### 4. Simulating Packet Traversal
* **How to test**: In the "Packet Animation" section on the right, select a **Src** node ID and a **Dst** node ID. Click **"Send Packet"**.
* **What to see**: A green dot (the packet) spawns and travels rapidly along the pre-calculated shortest path. Watch the "Report" panel at the bottom right.
* **What it means**: As the packet hits each hop, the Report panel updates the **Accumulated Latency**. This proves that Dijkstra's algorithm is working and demonstrates how physical delays strictly compound as packets travel hop-by-hop across physical networks.

### 5. Animating Kruskal's Algorithm (Step-by-Step)
* **How to test**: Click the **"Animate Kruskal"** button.
* **What to see**: The canvas animates the Union-Find logic frame-by-frame:
    *   **Yellow solid line**: The algorithm is checking this edge.
    *   **Red solid line**: The edge was safely accepted into the MST.
    *   **Gray dashed line**: A cycle was predicted; edge rejected.
* **What it means**: Shows exactly how Kruskal's evaluates edges by sorting them from cheapest to most expensive, and how Union-Find prevents infinite loops.

### 6. Divide & Conquer Geographic Regions
* **How to test**: Click the **"Toggle Regions"** button.
* **What to see**: Three distinct things drawn over your nodes:
    *   **Green Dotted Boxes**: The geography is sliced recursively. Notice the text labels like **R.L** (Root $\rightarrow$ Left half) or **R.R.T** (Root $\rightarrow$ Right half $\rightarrow$ Top half). These define the recursion tree path.
    *   **Thick Light Blue Lines**: Lines connecting routers strictly inside the smallest green boxes.
    *   **Thick Orange Dashed Lines**: Lines that reach across the borders from one green box to another.
* **What it means**: This demonstrates **Divide and Conquer** scaling for huge networks (like the real Internet). 
    * The Green boxes split the world into manageable local geographic regions (like splitting the US into states). 
    * The Blue lines (Intra-Region MSTs) represent a local "state-level" backbone so local routers can talk to each other cheaply. 
    * The Orange lines (Gateway Links) are the massive cross-country trunk cables that connect the independent states together. 
    * Instead of every router memorizing paths to the entire globe, they only memorize their local blue network and use the orange gateway to send data outward.

### 7. Benchmarking Flat vs Hierarchical Lookups
* **How to test**: Click the **"Lookup Benchmark"** button.
* **What to see**: The report panel logs the simulation speeds of 5,000 queries.
* **What it means**: It compares standard Flat routing (one giant array, $O(1)$) versus traversing Hierarchical Gateway sub-trees ($O(\log n)$ depth logic). It proves that deep region-trees shrink routing table memory drastically but naturally incur simulated CPU delays due to recursive directory lookups.

### 8. Verifying Algorithm Correctness vs Brute-Force
* **How to test**: Click the **"Brute Force verify"** button.
* **What to see**: The bottom-right Report Panel will display the Brute Force cost, compare it against the Kruskal cost, output whether they "Match" (YES), the number of distinct spanning trees evaluated, and the execution time in milliseconds.
* **What it means**: The simulator uses exhaustive recursive backtracking to literally generate and cost-check every conceivable spanning tree combination of the 8 nodes to find the absolute minimum. This acts as a mathematical "ground truth" to prove that Kruskal's greedy logic isn't just fast, but 100% accurate.
