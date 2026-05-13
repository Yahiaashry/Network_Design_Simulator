import random
import math

class Node:
    def __init__(self, node_id, x, y):
        self.node_id = node_id
        self.x = x
        self.y = y
    
    def __repr__(self):
        return f"Node({self.node_id}, {self.x}, {self.y})"

class Edge:
    def __init__(self, u, v, cost, latency):
        self.u = u  # origin node_id
        self.v = v  # destination node_id
        self.cost = cost
        self.latency = latency

    def __repr__(self):
        return f"Edge({self.u}-{self.v}, cost={self.cost}, latency={self.latency})"

class Graph:
    def __init__(self):
        self.nodes = {}  # node_id -> Node
        self.edges = []  # list of Edge

    def add_node(self, node_id, x, y):
        node = Node(node_id, x, y)
        self.nodes[node_id] = node
        return node

    def add_edge(self, u, v, cost, latency):
        edge = Edge(u, v, cost, latency)
        self.edges.append(edge)
        return edge

    def generate_random(self, num_nodes, width, height, max_distance=None):
        self.nodes.clear()
        self.edges.clear()
        
        # Generate nodes
        for i in range(num_nodes):
            x = random.uniform(10, width - 10)
            y = random.uniform(10, height - 10)
            self.add_node(i, x, y)
            
        # Generate possible edges (fully connected for potential, but we can filter by max_distance to make it more realistic)
        for i in range(num_nodes):
            for j in range(i + 1, num_nodes):
                n1 = self.nodes[i]
                n2 = self.nodes[j]
                
                # Euclidean distance
                dist = math.hypot(n1.x - n2.x, n1.y - n2.y)
                
                if max_distance is None or dist <= max_distance:
                    # Installation cost proportional to distance
                    cost = int(dist * random.uniform(0.8, 1.2))
                    # Latency proportional to distance, with some noise
                    latency = int(dist * 0.1 * random.uniform(0.9, 1.1))
                    if latency == 0:
                        latency = 1
                        
                    self.add_edge(i, j, cost, latency)
