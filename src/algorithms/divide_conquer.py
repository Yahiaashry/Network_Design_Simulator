class Region:
    def __init__(self, region_id, level, min_x, max_x, min_y, max_y):
        self.region_id = region_id
        self.level = level # depth in the recursion tree
        self.bounds = (min_x, max_x, min_y, max_y)
        self.nodes = [] # node IDs in this region
        self.subregions = [] # left/right or top/bottom

def divide_bounding_box(graph, nodes, region_id, level, min_node_threshold, min_x, max_x, min_y, max_y):
    region = Region(region_id, level, min_x, max_x, min_y, max_y)
    region.nodes = nodes
    
    if len(nodes) <= min_node_threshold:
        return region
        
    width = max_x - min_x
    height = max_y - min_y
    
    if width > height:
        # Split vertically
        mid_x = (min_x + max_x) / 2
        left_nodes = [n for n in nodes if graph.nodes[n].x <= mid_x]
        right_nodes = [n for n in nodes if graph.nodes[n].x > mid_x]
        
        region.subregions.append(divide_bounding_box(graph, left_nodes, f"{region_id}.L", level+1, min_node_threshold, min_x, mid_x, min_y, max_y))
        region.subregions.append(divide_bounding_box(graph, right_nodes, f"{region_id}.R", level+1, min_node_threshold, mid_x, max_x, min_y, max_y))
    else:
        # Split horizontally
        mid_y = (min_y + max_y) / 2
        top_nodes = [n for n in nodes if graph.nodes[n].y <= mid_y]
        bottom_nodes = [n for n in nodes if graph.nodes[n].y > mid_y]
        
        region.subregions.append(divide_bounding_box(graph, top_nodes, f"{region_id}.T", level+1, min_node_threshold, min_x, max_x, min_y, mid_y))
        region.subregions.append(divide_bounding_box(graph, bottom_nodes, f"{region_id}.B", level+1, min_node_threshold, min_x, max_x, mid_y, max_y))
        
    return region

def partition_network(graph, min_node_threshold=3, width=800, height=600):
    all_nodes = list(graph.nodes.keys())
    
    if not all_nodes:
        return None
        
    min_x = min(graph.nodes[n].x for n in all_nodes) - 50
    max_x = max(graph.nodes[n].x for n in all_nodes) + 50
    min_y = min(graph.nodes[n].y for n in all_nodes) - 50
    max_y = max(graph.nodes[n].y for n in all_nodes) + 50
    
    root_region = divide_bounding_box(graph, all_nodes, "R", 0, min_node_threshold, min_x, max_x, min_y, max_y)
    return root_region

import time

def benchmark_hierarchical_vs_flat(graph, root_region, routing_tables, iterations=5000):
    """Simulates the lookup time difference between a flat O(1) dictionary and a hierarchical region tree traverse."""
    nodes = list(graph.nodes.keys())
    if not nodes:
        return 0, 0
        
    # Flat Lookup Benchmark
    start_flat = time.time()
    for _ in range(iterations):
        for u in nodes:
            for v in nodes:
                if u != v and v in routing_tables.get(u, {}):
                    _ = routing_tables[u][v]
    flat_time = time.time() - start_flat
    
    # Hierarchical Lookup Benchmark
    def find_region_depth(region, node_id, depth=1):
        if not region.subregions: return depth
        for sub in region.subregions:
            if node_id in sub.nodes: return find_region_depth(sub, node_id, depth + 1)
        return depth

    start_hier = time.time()
    for _ in range(iterations):
        for u in nodes:
            for v in nodes:
                if u != v and v in routing_tables.get(u, {}):
                    # Simulate traversing region gateway directories
                    depth = find_region_depth(root_region, v)
                    # Simulated CPU cycles for hierarchy lookup overhead
                    for _ in range(depth): pass 
                    _ = routing_tables.get(u, {}).get(v)
    hier_time = time.time() - start_hier
    
    return flat_time, hier_time
