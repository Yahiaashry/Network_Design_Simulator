from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QSplitter, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QComboBox, QApplication)
from PyQt6.QtCore import Qt
from models import Graph
from ui.canvas import NetworkCanvas

from algorithms.kruskal import kruskal_mst
from algorithms.dijkstra import dijkstra_routing_tables, get_path
from algorithms.brute_force import brute_force_mst
from algorithms.divide_conquer import partition_network, benchmark_hierarchical_vs_flat

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Internet Network Design Simulator")
        self.resize(1200, 800)
        
        self.graph = Graph()
        self.routing_tables = {}
        
        self.init_ui()
        self.generate_new_graph()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        # Left panel: Canvas
        self.canvas_panel = QWidget()
        canvas_layout = QVBoxLayout(self.canvas_panel)
        
        # Tools bar
        tools_layout = QHBoxLayout()
        self.btn_generate = QPushButton("Generate Graph")
        self.btn_generate.clicked.connect(self.generate_new_graph)
        
        self.btn_kruskal = QPushButton("Run Kruskal (MST)")
        self.btn_kruskal.clicked.connect(self.run_kruskal)
        
        self.btn_brute_force = QPushButton("Brute Force verify")
        self.btn_brute_force.clicked.connect(self.run_brute_force)

        self.btn_anim_kruskal = QPushButton("Animate Kruskal")
        self.btn_anim_kruskal.clicked.connect(self.animate_kruskal)
        
        self.btn_toggle_regions = QPushButton("Toggle Regions")
        self.btn_toggle_regions.clicked.connect(self.toggle_regions)
        self.regions_drawn = False
        
        self.btn_benchmark = QPushButton("Lookup Benchmark")
        self.btn_benchmark.clicked.connect(self.run_lookup_benchmark)

        tools_layout.addWidget(self.btn_generate)
        tools_layout.addWidget(self.btn_kruskal)
        tools_layout.addWidget(self.btn_anim_kruskal)
        tools_layout.addWidget(self.btn_toggle_regions)
        tools_layout.addWidget(self.btn_benchmark)
        tools_layout.addWidget(self.btn_brute_force)
        tools_layout.addStretch()
        
        self.canvas = NetworkCanvas(self)
        
        canvas_layout.addLayout(tools_layout)
        canvas_layout.addWidget(self.canvas)

        # Right panel: Info and Tables
        right_panel = QWidget()
        right_panel.setMaximumWidth(400)
        right_layout = QVBoxLayout(right_panel)
        
        # Routing Table Info
        self.lbl_selected_node = QLabel("Selected Node: None")
        self.table_routing = QTableWidget(0, 3)
        self.table_routing.setHorizontalHeaderLabels(["Destination", "Next Hop", "Latency (ms)"])
        self.table_routing.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        # Animation controls
        anim_layout = QVBoxLayout()
        anim_layout.addWidget(QLabel("Packet Animation"))
        
        selectors_layout = QHBoxLayout()
        self.combo_source = QComboBox()
        self.combo_dest = QComboBox()
        selectors_layout.addWidget(QLabel("Src:"))
        selectors_layout.addWidget(self.combo_source)
        selectors_layout.addWidget(QLabel("Dst:"))
        selectors_layout.addWidget(self.combo_dest)
        
        self.btn_animate = QPushButton("Send Packet")
        self.btn_animate.clicked.connect(self.animate_packet)
        
        anim_layout.addLayout(selectors_layout)
        anim_layout.addWidget(self.btn_animate)
        
        # Reports
        self.lbl_report = QLabel("Report: Ready")
        self.lbl_report.setWordWrap(True)

        right_layout.addWidget(self.lbl_selected_node)
        right_layout.addWidget(self.table_routing)
        right_layout.addLayout(anim_layout)
        right_layout.addWidget(self.lbl_report)
        
        # Add to main
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self.canvas_panel)
        splitter.addWidget(right_panel)
        main_layout.addWidget(splitter)

    def generate_new_graph(self, checked=False):
        n = 8
        self.graph.generate_random(num_nodes=n, width=800, height=600, max_distance=600)
        self.routing_tables = dijkstra_routing_tables(self.graph)
        self.root_region = partition_network(self.graph)
        self.regions_drawn = False
        
        # Update UI comboboxes
        self.combo_source.clear()
        self.combo_dest.clear()
        for i in self.graph.nodes:
            self.combo_source.addItem(str(i))
            self.combo_dest.addItem(str(i))

        self.canvas.set_graph(self.graph)
        self.lbl_report.setText("New graph generated. Dijkstra tables computed.")
        self.table_routing.setRowCount(0)
        self.lbl_selected_node.setText("Selected Node: None")

    def run_kruskal(self):
        mst_edges, total_cost, logs = kruskal_mst(self.graph)
        self.canvas.set_mst(mst_edges)
        self.lbl_report.setText(f"Kruskal MST Cost: {total_cost}")

    def animate_kruskal(self):
        mst_edges, total_cost, logs = kruskal_mst(self.graph)
        self.canvas.play_kruskal_animation(logs)

    def toggle_regions(self):
        self.regions_drawn = not self.regions_drawn
        self.canvas.draw_regions(self.root_region, self.regions_drawn)

    def run_lookup_benchmark(self):
        if not getattr(self, 'root_region', None):
            return
        self.lbl_report.setText("Running benchmarking simulation... Please wait.")
        QApplication.processEvents()
        
        flat_time, hier_time = benchmark_hierarchical_vs_flat(self.graph, self.root_region, self.routing_tables)
        
        report = (
            f"Routing Table Benchmark (x5000 lookups)\n"
            f"Flat Table Runtime: {flat_time:.4f} sec\n"
            f"Hierarchical Subtree traverse: {hier_time:.4f} sec\n"
            f"Note: Deep trees save routing structure memory but incur higher lookup latencies due to inter-gateway traversal."
        )
        self.lbl_report.setText(report)

    def run_brute_force(self):
        if len(self.graph.nodes) > 8:
            self.lbl_report.setText("Graph too large for brute force (max 8 nodes).")
            return
            
        mst_edges, total_cost, _ = kruskal_mst(self.graph)
        self.lbl_report.setText("Running brute force...")
        QApplication.processEvents()
        
        bf_cost, best_tree, trees_eval, time_ms = brute_force_mst(self.graph)
        
        match = "YES" if bf_cost == total_cost else "NO"
        report = (
            f"Kruskal Cost: {total_cost}\n"
            f"Brute Force Cost: {bf_cost}\n"
            f"Match: {match}\n"
            f"Trees evaluated: {trees_eval}\n"
            f"Time: {time_ms:.2f} ms"
        )
        self.lbl_report.setText(report)

    def select_node(self, node_id):
        self.lbl_selected_node.setText(f"Selected Node: {node_id}")
        t = self.routing_tables.get(node_id, {})
        
        self.table_routing.setRowCount(len(t))
        row = 0
        for dest, info in t.items():
            self.table_routing.setItem(row, 0, QTableWidgetItem(str(dest)))
            self.table_routing.setItem(row, 1, QTableWidgetItem(str(info['next_hop'])))
            self.table_routing.setItem(row, 2, QTableWidgetItem(str(round(info['latency'], 2))))
            row += 1

    def animate_packet(self):
        if not self.combo_source.currentText() or not self.combo_dest.currentText():
            return
        src = int(self.combo_source.currentText())
        dst = int(self.combo_dest.currentText())
        
        path = get_path(src, dst, self.routing_tables)
        if path:
            self.canvas.play_animation(path)
            self.lbl_report.setText(f"Routing packet from {src} to {dst}\nPath: {' -> '.join(map(str, path))}")
        else:
            self.lbl_report.setText("No path found!")
