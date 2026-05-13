# Project 7: Internet Network Design Simulator
**Final Technical Report & Concept Overview**

## 1. Executive Summary
This project implements a comprehensive network topology design and routing simulator modeling the infrastructure challenges faced by Internet Service Providers (ISPs). Providers must physically design backbone networks that are cheap to build (minimizing total fiber cost) while ensuring that data routing is extremely fast (minimizing packet latency). Our Python/PyQt6 application visualizes this exact trade-off by dynamically generating network topologies and applying standard graph traversal and minimum spanning tree (MST) algorithms to identify the mathematical convergence of cost-efficiency and performance.

## 2. Core Methodologies & Algorithms

### 2.1 Minimizing Infrastructure Cost: Kruskal’s Algorithm
To solve the physical infrastructure cost problem, the simulator utilizes **Kruskal's Algorithm** to find the Minimum Spanning Tree (MST). 
*   **Application:** The algorithm sorts all potential fiber links across the map from cheapest to most expensive based on physical distance metrics. 
*   **Data Structure:** We implement a highly efficient **Union-Find** data structure equipped with *path compression* and *union by rank* to guarantee near-instant cycle detection. 
*   **Result:** By continuously accepting affordable edges that don't form redundant loops, we calculate the absolute cheapest interconnected fiber backbone required to bring every single router online.

### 2.2 Minimizing Latency: Dijkstra’s Algorithm
Cost-efficiency means little if the packets take a slow, winding path. To solve routing latency, we utilize **Dijkstra's Algorithm**.
*   **Application:** Edge weights are analyzed via "transmission latency" (ms) rather than their financial installation cost.
*   **Data Structure:** Priority Queues calculate the fastest potential route between routers.
*   **Result:** The algorithm computes exact, localized forwarding tables for each router in the simulation. These dict-based tables dictate the required direct "Next Hop" a packet must take to reach any final destination with the minimum accumulated lag.

### 2.3 Managing Global Scale: Divide & Conquer Geographic Partitioning
Real-world networks cannot rely on standard $O(1)$ flat routing tables, as billions of node pathways would instantly exceed hardware memory constraints.
*   **Application:** We implement a **Recursive Bisection (Divide and Conquer)** algorithm to simulate large-scale spatial partitioning. 
*   **Result:** The application visualizes splitting a simulated map into nested sub-regions. It strictly calculates local, "state-level" backbones (Intra-Region MSTs) to handle local traffic, and defines heavy bridging "trunks" (Inter-Region Gateways) to handle massive outbound geographic traffic, preventing individual routers from requiring omniscience of the global map structure.

## 3. Simulator Functionality & Visualizations
The GUI was purposefully built around live, interactive visualizations to prove the mathematical accuracy of the algorithms employed:

*   **Interactive Topology Canvas:** The simulator plots fully randomized graph nodes inside a designated boundary. Potential connections are drawn faintly, while the mathematically verified lowest-cost MST backbone highlights starkly in solid red lines.
*   **Step-by-Step Animation (Kruskal's):** Rather than outputting a dry number, the system visually animates the Union-Find sorting and selection criteria frame-by-frame, clearly differentiating between active edge evaluation, cycle rejection, and permanent MST acceptance.
*   **Live Packet Traversal:** Selecting a random source and destination allows users to literally watch a packet cross the network hop-by-hop. As Dijkstra's predetermined path is followed, the system prints a live, running tally proving the exact total latency accumulating across the network.
*   **Regional Overlay:** Activating the Divide and Conquer visualizer overlays the exact recursive bounding boxes dictating local network authority, actively displaying the intra-region networking lines bridging individual subnets.

## 4. Verification & Correctness Benchmarking
To guarantee the logical integrity of the simulation, the software includes multiple hard benchmarking tools:

*   **Brute Force MST Verification:** For smaller networks (8 nodes), Kruskal's "greedy" logic is challenged by an exhaustive Brute Force backtracking algorithm. The brute-force algorithm intentionally generates and costs every conceivable spanning tree permutation. By cross-referencing this ground-truth calculation, we can definitively prove Kruskal’s precision, with the report generating total tree combinations evaluated vs execution time in milliseconds.
*   **Lookup Speed Benchmarking:** To prove why Divide and Conquer hierarchical routing is a mandatory engineering trade-off for scalability, the application rapidly fires 5,000 lookup queries, directly comparing the blindingly fast lookup speeds of flat $O(1)$ networking arrays against the natural simulated CPU processing delay incurred traversing hierarchical $O(\log n)$ region trees.