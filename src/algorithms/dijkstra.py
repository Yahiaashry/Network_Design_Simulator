import heapq

def dijkstra_routing_tables(graph):
    """
    Computes forwarding table for each node in the graph.
    Returns: dict[source_id] -> dict[dest_id] -> {"next_hop": next_id, "latency": total_latency}
    """
    routing_tables = {}
    
    for start_node_id in graph.nodes:
        # Distance dictionary
        distances = {n: float('inf') for n in graph.nodes}
        distances[start_node_id] = 0
        
        # Previous node dictionary to reconstruct paths
        previous = {n: None for n in graph.nodes}
        
        # Priority queue
        pq = [(0, start_node_id)]
        
        # Determine adjacency
        adj = {n: [] for n in graph.nodes}
        for edge in graph.edges:
            adj[edge.u].append((edge.v, edge.latency))
            adj[edge.v].append((edge.u, edge.latency))  # assuming bidirectional links
            
        while pq:
            current_dist, current_node = heapq.heappop(pq)
            
            # Optimization: since Python heapq can't easily update priorities, 
            # we just push new values and skip if we found a better one already
            if current_dist > distances[current_node]:
                continue
                
            for neighbor, weight in adj[current_node]:
                distance = current_dist + weight
                
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    previous[neighbor] = current_node
                    heapq.heappush(pq, (distance, neighbor))
        
        # Build forwarding table for start_node_id
        forwarding_table = {}
        for target_id in graph.nodes:
            if target_id == start_node_id:
                continue
                
            if distances[target_id] == float('inf'):
                # Unreachable
                continue
                
            # Tracing back to find the next hop
            curr = target_id
            while previous[curr] is not None and previous[curr] != start_node_id:
                curr = previous[curr]
                
            forwarding_table[target_id] = {
                "next_hop": curr,
                "latency": distances[target_id]
            }
            
        routing_tables[start_node_id] = forwarding_table
        
    return routing_tables

def get_path(source_id, dest_id, routing_tables):
    """Reconstructs the full path from source to dest using the routing tables"""
    path = [source_id]
    curr = source_id
    while curr != dest_id:
        if dest_id not in routing_tables[curr]:
            return None # No path exists
        next_hop = routing_tables[curr][dest_id]["next_hop"]
        path.append(next_hop)
        curr = next_hop
    return path
