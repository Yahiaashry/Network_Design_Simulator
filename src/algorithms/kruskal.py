class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, i):
        if self.parent[i] == i:
            return i
        # Path compression
        self.parent[i] = self.find(self.parent[i])
        return self.parent[i]

    def union(self, i, j):
        root_i = self.find(i)
        root_j = self.find(j)

        if root_i != root_j:
            # Union by rank
            if self.rank[root_i] < self.rank[root_j]:
                self.parent[root_i] = root_j
            elif self.rank[root_i] > self.rank[root_j]:
                self.parent[root_j] = root_i
            else:
                self.parent[root_j] = root_i
                self.rank[root_i] += 1
            return True
        return False

def kruskal_mst(graph):
    # Returns the set of edges in the MST, the total cost, and logs for visualization
    num_nodes = len(graph.nodes)
    if num_nodes == 0:
        return [], 0, []

    uf = UnionFind(num_nodes)
    mst_edges = []
    total_cost = 0
    logs = [] # to visualize sorting and cycle detection

    # Sort edges by cost
    sorted_edges = sorted(graph.edges, key=lambda e: e.cost)
    logs.append({"type": "sorted", "edges": sorted_edges.copy()})

    for edge in sorted_edges:
        logs.append({"type": "check", "edge": edge})
        if uf.union(edge.u, edge.v):
            mst_edges.append(edge)
            total_cost += edge.cost
            logs.append({"type": "add", "edge": edge})
        else:
            logs.append({"type": "cycle", "edge": edge})
            
        if len(mst_edges) == num_nodes - 1:
            break

    return mst_edges, total_cost, logs
