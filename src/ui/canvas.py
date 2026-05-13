from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsTextItem, QGraphicsRectItem
from PyQt6.QtGui import QPen, QBrush, QColor, QFont, QPainter
from PyQt6.QtCore import Qt, QTimer, QPointF

class NetworkCanvas(QGraphicsView):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        from PyQt6.QtGui import QPainter
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        self.graph = None
        self.node_items = {}
        self.node_text_items = {}
        self.edge_items = []
        self.region_items = []
        
        self.dragged_node_id = None
        
        # properties for animation
        self.packet_item = None
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.anim_step)
        self.anim_path = []
        self.anim_progress = 0.0
        self.anim_idx = 0

    def set_graph(self, graph):
        self.graph = graph
        
        if hasattr(self, 'anim_timer'):
            self.anim_timer.stop()
        if hasattr(self, 'kruskal_anim_timer'):
            self.kruskal_anim_timer.stop()

        self.scene.clear()
        self.node_items.clear()
        self.node_text_items.clear()
        self.edge_items.clear()
        self.region_items.clear()
        self.packet_item = None
        
        # Draw edges
        pen = QPen(QColor(150, 150, 150), 2)
        for edge in graph.edges:
            n1 = graph.nodes[edge.u]
            n2 = graph.nodes[edge.v]
            line = self.scene.addLine(n1.x, n1.y, n2.x, n2.y, pen)
            
            # Label
            mid_x = (n1.x + n2.x) / 2
            mid_y = (n1.y + n2.y) / 2
            text = self.scene.addText(f"C:{edge.cost} L:{edge.latency}", QFont("Arial", 8))
            rect = text.boundingRect()
            text.setPos(mid_x - rect.width()/2, mid_y - rect.height()/2)
            
            self.edge_items.append({"edge": edge, "line": line, "text": text})
            
        # Draw nodes
        brush = QBrush(QColor(100, 150, 255))
        pen = QPen(QColor(50, 50, 50), 2)
        r = 15
        for node_id, node in graph.nodes.items():
            circle = self.scene.addEllipse(node.x - r, node.y - r, r*2, r*2, pen, brush)
            text = self.scene.addText(str(node_id), QFont("Arial", 10, QFont.Weight.Bold))
            text.setPos(node.x - 10, node.y - 12)
            
            # Add custom data to the item for picking clicks
            circle.setData(0, node_id)
            text.setData(0, node_id)
            self.node_items[node_id] = circle
            self.node_text_items[node_id] = text

    def set_mst(self, mst_edges):
        mst_set = set((e.u, e.v) for e in mst_edges)
        
        pen_mst = QPen(QColor(255, 50, 50), 4)
        pen_dim = QPen(QColor(200, 200, 200), 1, Qt.PenStyle.DashLine)
        
        for item in self.edge_items:
            e = item["edge"]
            if (e.u, e.v) in mst_set or (e.v, e.u) in mst_set:
                item["line"].setPen(pen_mst)
                item["text"].setDefaultTextColor(QColor(200, 0, 0))
            else:
                item["line"].setPen(pen_dim)
                item["text"].setDefaultTextColor(QColor(150, 150, 150))

    def mousePressEvent(self, event):
        items = self.items(event.pos())
        for item in items:
            if item.data(0) is not None:
                node_id = item.data(0)
                self.main_window.select_node(node_id)
                self.dragged_node_id = node_id
                break
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.dragged_node_id is not None and self.graph:
            pos = self.mapToScene(event.pos())
            node_id = self.dragged_node_id
            node = self.graph.nodes[node_id]
            
            # Update coordinate
            node.x = pos.x()
            node.y = pos.y()
            
            # Update node visuals
            r = 15
            self.node_items[node_id].setRect(node.x - r, node.y - r, r*2, r*2)
            self.node_text_items[node_id].setPos(node.x - 10, node.y - 12)
            
            # Update edges
            import math
            for item in self.edge_items:
                e = item["edge"]
                if e.u == node_id or e.v == node_id:
                    n1 = self.graph.nodes[e.u]
                    n2 = self.graph.nodes[e.v]
                    item["line"].setLine(n1.x, n1.y, n2.x, n2.y)
                    
                    dist = math.hypot(n1.x - n2.x, n1.y - n2.y)
                    e.cost = int(dist)
                    e.latency = max(1, int(dist * 0.1))
                    
                    mid_x = (n1.x + n2.x) / 2
                    mid_y = (n1.y + n2.y) / 2
                    item["text"].setPlainText(f"C:{e.cost} L:{e.latency}")
                    rect = item["text"].boundingRect()
                    item["text"].setPos(mid_x - rect.width()/2, mid_y - rect.height()/2)
                    
            # Redraw regions if enabled
            if hasattr(self.main_window, 'regions_drawn') and self.main_window.regions_drawn:
                from algorithms.divide_conquer import partition_network
                self.main_window.root_region = partition_network(self.graph)
                self.draw_regions(self.main_window.root_region, True)
                
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self.dragged_node_id is not None:
            # Recompute routing tables so UI is in sync
            from algorithms.dijkstra import dijkstra_routing_tables
            self.main_window.routing_tables = dijkstra_routing_tables(self.graph)
            self.main_window.select_node(self.dragged_node_id)
            self.dragged_node_id = None
        super().mouseReleaseEvent(event)

    def play_animation(self, path):
        if not path or len(path) < 2:
            return
            
        if self.packet_item and getattr(self, "packet_item") is not None:
            try:
                if self.packet_item.scene() == self.scene:
                    self.scene.removeItem(self.packet_item)
            except RuntimeError:
                pass # Already deleted by scene.clear()
            
        self.packet_item = self.scene.addEllipse(0, 0, 16, 16, QPen(Qt.GlobalColor.black), QBrush(Qt.GlobalColor.green))
        self.packet_item.setZValue(10)
        
        self.anim_path = path
        self.anim_idx = 0
        self.anim_progress = 0.0
        self.current_packet_latency = 0.0
        
        # Initial pos
        n = self.graph.nodes[path[0]]
        self.packet_item.setPos(n.x - 8, n.y - 8)
        self.main_window.lbl_report.setText(f"Packet departing Node {path[0]} | Accumulated Latency: 0.00 ms")
        
        self.anim_timer.start(30) # ~30 fps

    def anim_step(self):
        if self.anim_idx >= len(self.anim_path) - 1:
            self.anim_timer.stop()
            self.main_window.lbl_report.setText(f"Packet reached destination. Total Latency: {self.current_packet_latency:.2f} ms")
            return
            
        u_id = self.anim_path[self.anim_idx]
        v_id = self.anim_path[self.anim_idx + 1]
        u = self.graph.nodes[u_id]
        v = self.graph.nodes[v_id]
        
        # interpolate
        self.anim_progress += 0.05
        if self.anim_progress >= 1.0:
            self.anim_progress = 0.0
            
            # Add exactly the edge latency
            edge = next((e for e in self.graph.edges if (e.u == u_id and e.v == v_id) or (e.v == u_id and e.u == v_id)), None)
            if edge:
                 self.current_packet_latency += edge.latency
                 
            self.anim_idx += 1
            self.main_window.lbl_report.setText(f"Packet at Node {self.anim_path[self.anim_idx]} | Accumulated Latency: {self.current_packet_latency:.2f} ms")
            
            if self.anim_idx >= len(self.anim_path) - 1:
                self.anim_timer.stop()
                self.main_window.lbl_report.setText(f"Packet reached destination Node {self.anim_path[-1]}.\nTotal Latency: {self.current_packet_latency:.2f} ms")
                return
            
            u_id = self.anim_path[self.anim_idx]
            v_id = self.anim_path[self.anim_idx + 1]
            u = self.graph.nodes[u_id]
            v = self.graph.nodes[v_id]
            
        curr_x = u.x + (v.x - u.x) * self.anim_progress
        curr_y = u.y + (v.y - u.y) * self.anim_progress
        
        self.packet_item.setPos(curr_x - 8, curr_y - 8)

    def draw_regions(self, root_region, show=True):
        for item in self.region_items:
            try:
                if item.scene() == self.scene:
                    self.scene.removeItem(item)
            except RuntimeError:
                pass
        self.region_items.clear()
        
        if not show or not root_region:
            return
            
        # Optional: Import kruskal here to generate local MSTs
        from algorithms.kruskal import kruskal_mst
        from models import Graph
            
        def _draw(region):
            min_x, max_x, min_y, max_y = region.bounds
            rect = self.scene.addRect(min_x, min_y, max_x - min_x, max_y - min_y, 
                                     QPen(QColor(0, 150, 0, 100), 2, Qt.PenStyle.DotLine), 
                                     QBrush(Qt.GlobalColor.transparent))
            text = self.scene.addText(region.region_id, QFont("Arial", 8))
            text.setDefaultTextColor(QColor(0, 150, 0, 150))
            text.setPos(min_x + 5, min_y + 5)
            self.region_items.extend([rect, text])
            
            if not region.subregions and len(region.nodes) > 1:
                # Leaf region: calculate and draw Intra-Region MST
                local_graph = Graph()
                # Map global node ID to local index 0...N-1
                local_id_map = {}
                for idx, n_id in enumerate(region.nodes):
                    local_id_map[n_id] = idx
                    n = self.graph.nodes[n_id]
                    local_graph.add_node(idx, n.x, n.y)
                
                # Add edges where both endpoints are in this region
                for e in self.graph.edges:
                    if e.u in region.nodes and e.v in region.nodes:
                        local_graph.add_edge(local_id_map[e.u], local_id_map[e.v], e.cost, e.latency)
                
                local_mst, _, _ = kruskal_mst(local_graph)
                
                # Map local edges back to global nodes for drawing
                pen_local = QPen(QColor(0, 200, 255, 180), 6) # Thick light blue for local MST
                global_nodes_list = list(region.nodes)
                for e in local_mst:
                    u_global = global_nodes_list[e.u]
                    v_global = global_nodes_list[e.v]
                    n1 = self.graph.nodes[u_global]
                    n2 = self.graph.nodes[v_global]
                    line = self.scene.addLine(n1.x, n1.y, n2.x, n2.y, pen_local)
                    line.setZValue(-1) # Send to back
                    self.region_items.append(line)
                    
            elif region.subregions:
                # Not a leaf: draw Gateway Inter-Region Link between left/right or top/bottom subregion
                # Just pick one node from each subregion to simulate gateway link
                n_id1 = region.subregions[0].nodes[0] if region.subregions[0].nodes else None
                n_id2 = region.subregions[1].nodes[0] if region.subregions[1].nodes else None
                if n_id1 is not None and n_id2 is not None:
                    n1 = self.graph.nodes[n_id1]
                    n2 = self.graph.nodes[n_id2]
                    pen_gateway = QPen(QColor(255, 150, 0, 200), 5, Qt.PenStyle.DashLine) # Thick orange dash for gateway
                    line = self.scene.addLine(n1.x, n1.y, n2.x, n2.y, pen_gateway)
                    line.setZValue(-1)
                    self.region_items.append(line)

            for sub in region.subregions:
                _draw(sub)
                
        _draw(root_region)

    def play_kruskal_animation(self, logs):
        self.kruskal_logs = logs
        self.kruskal_idx = 0
        
        # Reset all edges to default before animation
        pen_default = QPen(QColor(150, 150, 150), 2)
        for item in self.edge_items:
            item["line"].setPen(pen_default)
            item["text"].setDefaultTextColor(QColor(150, 150, 150))
            
        if not hasattr(self, 'kruskal_anim_timer'):
            self.kruskal_anim_timer = QTimer(self)
            self.kruskal_anim_timer.timeout.connect(self.kruskal_anim_step)
        self.kruskal_anim_timer.start(300) # 300 ms per logic step

    def kruskal_anim_step(self):
        if self.kruskal_idx >= len(self.kruskal_logs):
            self.kruskal_anim_timer.stop()
            self.main_window.lbl_report.setText("Kruskal Step Animation Complete.\nRed = MST Backbone\nDashed Gray = Detected Cycle")
            return
            
        log = self.kruskal_logs[self.kruskal_idx]
        self.kruskal_idx += 1
        
        if log["type"] == "sorted":
            self.main_window.lbl_report.setText("Kruskal: Edges have been sorted by cost. Checking sequentially...")
            return
            
        edge = log["edge"]
        e_item = next((item for item in self.edge_items if item["edge"] == edge), None)
        
        if e_item:
            if log["type"] == "check":
                e_item["line"].setPen(QPen(QColor(255, 204, 0), 4)) # Yellow = evaluation
                self.main_window.lbl_report.setText(f"Kruskal: Evaluating edge {edge.u}-{edge.v}...")
            elif log["type"] == "add":
                e_item["line"].setPen(QPen(QColor(255, 50, 50), 4)) # Red = MST set
                self.main_window.lbl_report.setText(f"Kruskal: Edge {edge.u}-{edge.v} accepted. Added to MST.")
            elif log["type"] == "cycle":
                e_item["line"].setPen(QPen(QColor(200, 200, 200), 1, Qt.PenStyle.DashLine)) # Gray Dashed
                self.main_window.lbl_report.setText(f"Kruskal: Edge {edge.u}-{edge.v} skipped to prevent cycle.")
