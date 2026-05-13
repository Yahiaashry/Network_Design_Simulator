import time

class UnionFindSimple:
    def __init__(self, n):
        self.parent = list(range(n))
    def find(self, i):
        if self.parent[i] == i:
            return i
        self.parent[i] = self.find(self.parent[i])
        return self.parent[i]
    def union(self, i, j):
        root_i = self.find(i)
        root_j = self.find(j)
        if root_i != root_j:
            self.parent[root_i] = root_j
            return True
        return False

def brute_force_mst(graph):
    """
    Exhaustively searches for the minimum spanning tree.
    Returns: min_cost, min_edges, num_trees_evaluated, execution_time_ms
    """
    edges = graph.edges
    n = len(graph.nodes)
    if n <= 1:
        return 0, [], 0, 0
        
    required_edges = n - 1
    
    min_cost = float('inf')
    best_tree = []
    trees_evaluated = 0
    
    start_time = time.time()
    
    # Recursive combination generator
    def search(idx, current_tree, current_cost):
        nonlocal min_cost, best_tree, trees_evaluated
        
        # Pruning: if we've reached required edges, check connectivity
        if len(current_tree) == required_edges:
            # Quick check if it's connected
            uf = UnionFindSimple(n)
            components = n
            for edge in current_tree:
                if uf.union(edge.u, edge.v):
                    components -= 1
                    
            if components == 1:
                trees_evaluated += 1
                if current_cost < min_cost:
                    min_cost = current_cost
                    best_tree = list(current_tree)
            return

        for i in range(idx, len(edges)):
            edge = edges[i]
            # Prune if cost already exceeds min_cost
            if current_cost + edge.cost >= min_cost:
                continue
                
            current_tree.append(edge)
            search(i + 1, current_tree, current_cost + edge.cost)
            current_tree.pop()
            
    search(0, [], 0)
    
    end_time = time.time()
    execution_time_ms = (end_time - start_time) * 1000
    
    return min_cost, best_tree, trees_evaluated, execution_time_ms
