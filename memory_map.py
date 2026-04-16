import customtkinter as ctk
import tkinter as tk

class MemoryPartition:
    """Represents a strictly Fixed Partition in memory."""
    def __init__(self, p_id: int, size: int):
        self.id = p_id
        self.size = size        # Total maximum size of this boundary
        self.is_free = True
        self.process_id = None
        self.used = 0           # Space actively used by the assigned process

class FixedPartitionManager:
    """Manages Fixed Partitioning allocation targeting Internal Fragmentation awareness."""
    def __init__(self, total_memory: int):
        self.total_memory = total_memory
        self.partitions = []
        self.process_map = {}
        self.partition_counter = 1

    def add_partition(self, size: int) -> bool:
        current_allocated = sum(p.size for p in self.partitions)
        if current_allocated + size > self.total_memory:
            return False
        
        self.partitions.append(MemoryPartition(self.partition_counter, size))
        self.partition_counter += 1
        return True

    def allocate(self, process_id: str, size: int, algorithm: str) -> bool:
        if process_id in self.process_map:
            return False

        target_index = -1
        
        if algorithm == "First-Fit":
            for i, p in enumerate(self.partitions):
                if p.is_free and p.size >= size:
                    target_index = i
                    break
                    
        elif algorithm == "Best-Fit":
            min_diff = float('inf')
            for i, p in enumerate(self.partitions):
                if p.is_free and p.size >= size:
                    diff = p.size - size
                    if diff < min_diff:
                        min_diff = diff
                        target_index = i
                        
        elif algorithm == "Worst-Fit":
            max_diff = -1
            for i, p in enumerate(self.partitions):
                if p.is_free and p.size >= size:
                    diff = p.size - size
                    if diff > max_diff:
                        max_diff = diff
                        target_index = i

        if target_index != -1:
            # Assigning the process to the chosen fixed partition
            target_partition = self.partitions[target_index]
            target_partition.is_free = False
            target_partition.process_id = process_id
            target_partition.used = size
            self.process_map[process_id] = target_index
            return True
            
        return False

    def deallocate(self, process_id: str):
        if process_id not in self.process_map:
            return
        
        target_index = self.process_map[process_id]
        partition = self.partitions[target_index]
        partition.is_free = True
        partition.process_id = None
        partition.used = 0
        del self.process_map[process_id]
        # Notice: NO COALESCING OCCURS in Fixed Partitioning!

class FixedPartitionVisualizer(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Fixed Partitioning & Internal Fragmentation Simulator")
        self.geometry("1100x650")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.total_memory = 1000 
        self.manager = FixedPartitionManager(self.total_memory)
        self.process_counter = 1
        
        self._build_interface()
        self._draw_memory_map()

    def _build_interface(self):
        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.pack(pady=20, padx=20, fill="x")
        
        # --- Row 0: Define Fixed Partitions ---
        self.part_entry = ctk.CTkEntry(self.control_frame, placeholder_text="Partition Size (e.g. 200)", font=("Arial", 14), width=200)
        self.part_entry.grid(row=0, column=0, padx=10, pady=10)
        
        self.part_btn = ctk.CTkButton(self.control_frame, text="Add Fixed Partition", font=("Arial", 14, "bold"), fg_color="#F39C12", hover_color="#D68910", command=self.handle_add_partition)
        self.part_btn.grid(row=0, column=1, padx=10, pady=10)
        
        # --- Row 1: Allocation Tools ---
        self.algo_var = ctk.StringVar(value="First-Fit")
        self.algo_menu = ctk.CTkOptionMenu(self.control_frame, values=["First-Fit", "Best-Fit", "Worst-Fit"], variable=self.algo_var, font=("Arial", 14))
        self.algo_menu.grid(row=1, column=0, padx=10, pady=10)

        self.size_entry = ctk.CTkEntry(self.control_frame, placeholder_text="Process Size (e.g. 150)", font=("Arial", 14), width=200)
        self.size_entry.grid(row=1, column=1, padx=10, pady=10)
        
        self.allocate_btn = ctk.CTkButton(self.control_frame, text="Allocate Process", font=("Arial", 14, "bold"), command=self.handle_allocate)
        self.allocate_btn.grid(row=1, column=2, padx=10, pady=10)
        
        # --- Row 2: Deallocation Tools ---
        self.dealloc_entry = ctk.CTkEntry(self.control_frame, placeholder_text="Process ID (e.g. P1)", font=("Arial", 14), width=200)
        self.dealloc_entry.grid(row=2, column=1, padx=10, pady=10)
        
        self.dealloc_btn = ctk.CTkButton(self.control_frame, text="Deallocate", font=("Arial", 14, "bold"), fg_color="#C0392B", hover_color="#922B21", command=self.handle_deallocate)
        self.dealloc_btn.grid(row=2, column=2, padx=10, pady=10)

        # Legend Panel
        self.legend_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.legend_frame.pack(pady=5, padx=20, fill="x")
        
        ctk.CTkLabel(self.legend_frame, text="LEGEND:  ", font=("Arial", 14, "bold")).pack(side="left")
        
        self._add_legend_item("LightGray (#D0D3D4)", "Empty Free Partition")
        self._add_legend_item("Green (#2ECC71)", "Allocated Data Space")
        self._add_legend_item("Red (#E74C3C)", "Internal Fragmentation (Wasted Space)")
        self._add_legend_item("Dark Gray (#34495E)", "Unpartitioned Raw Memory")

        # Canvas Setup
        self.canvas_frame = ctk.CTkFrame(self)
        self.canvas_frame.pack(pady=5, padx=20, fill="both", expand=True)
        self.canvas = tk.Canvas(self.canvas_frame, height=180, bg="#2b2b2b", highlightthickness=0)
        self.canvas.pack(pady=20, padx=20, fill="x")

        # Status Label
        self.status_label = ctk.CTkLabel(self, text="Status: Add fixed partitions to initialize system.", font=("Arial", 16, "bold"), text_color="#AAB7B8")
        self.status_label.pack(pady=5)
        
        # Metrics Label
        self.metrics_label = ctk.CTkLabel(self, text="Total Internal Fragmentation: 0 Units", font=("Arial", 14))
        self.metrics_label.pack(pady=5)

    def _add_legend_item(self, color_name, text):
        hex_map = {"LightGray (#D0D3D4)": "#D0D3D4", "Green (#2ECC71)": "#2ECC71", "Red (#E74C3C)": "#E74C3C", "Dark Gray (#34495E)": "#34495E"}
        box = tk.Canvas(self.legend_frame, width=20, height=20, bg=hex_map[color_name], highlightthickness=1, highlightbackground="black")
        box.pack(side="left", padx=(10, 5))
        ctk.CTkLabel(self.legend_frame, text=text, font=("Arial", 12)).pack(side="left", padx=(0, 15))

    def handle_add_partition(self):
        try:
            size = int(self.part_entry.get())
            if size <= 0: raise ValueError
        except:
            self.status_label.configure(text="Input Error: Enter positive integer for partition size.", text_color="#F1C40F")
            return
            
        if self.manager.add_partition(size):
            self.status_label.configure(text=f"Partition Added: Block of size {size} strictly defined.", text_color="#F39C12")
        else:
            self.status_label.configure(text="Error: Not enough unpartitioned 1000-unit memory left!", text_color="#E74C3C")
            
        self.part_entry.delete(0, tk.END)
        self._update_metrics()

    def handle_allocate(self):
        # We cannot allocate if there are no partitions yet!
        if len(self.manager.partitions) == 0:
            self.status_label.configure(text="Error: You must add Fixed Partitions first!", text_color="#F1C40F")
            return
            
        try:
            size = int(self.size_entry.get())
            if size <= 0: raise ValueError
        except:
            self.status_label.configure(text="Input Error: Valid positive integer for process size.", text_color="#F1C40F")
            return

        pid = f"P{self.process_counter}"
        algorithm = self.algo_var.get()
        
        if self.manager.allocate(pid, size, algorithm):
            self.status_label.configure(text=f"Success: {pid} granted {size} units inside a partition.", text_color="#2ECC71")
            self.process_counter += 1
        else:
            self.status_label.configure(text=f"Failed: {pid} blocked! No FREE partition large enough.", text_color="#E67E22")
                
        self.size_entry.delete(0, tk.END)
        self._update_metrics()

    def handle_deallocate(self):
        pid = self.dealloc_entry.get().strip().upper()
        if pid not in self.manager.process_map:
            self.status_label.configure(text=f"Error: Process {pid} doesn't exist.", text_color="#F1C40F")
            return
            
        self.manager.deallocate(pid)
        self.status_label.configure(text=f"Success: {pid} released its partition.", text_color="#3498DB")
        self.dealloc_entry.delete(0, tk.END)
        self._update_metrics()

    def _update_metrics(self):
        # Calculate exactly how much internal fragmentation exists across all partitions
        int_frag = sum((p.size - p.used) for p in self.manager.partitions if not p.is_free)
        self.metrics_label.configure(text=f"Total Internal Fragmentation (Wasted Space within Used Blocks): {int_frag} Units")
        self._draw_memory_map()

    def _draw_memory_map(self):
        self.canvas.delete("all") 
        self.update_idletasks()
        
        canvas_width = self.canvas.winfo_width()
        if canvas_width <= 1: canvas_width = 1000 
        canvas_height = self.canvas.winfo_height()
            
        current_x = 0.0 
        scale_factor = canvas_width / self.total_memory
        
        for p in self.manager.partitions:
            total_px = p.size * scale_factor
            
            if p.is_free:
                # Fully Free Partition (Light Gray)
                self.canvas.create_rectangle(current_x, 0, current_x + total_px, canvas_height, fill="#D0D3D4", outline="black", width=2)
                if total_px > 45:
                    self.canvas.create_text(current_x + total_px/2, canvas_height/2, text=f"Partition {p.id}\n(Free: {p.size})", fill="black", font=("Arial", 12, "bold"), justify="center")
            else:
                # Allocated partition -> Split visually to show Internal Fragmentation
                used_px = p.used * scale_factor
                frag_px = total_px - used_px
                
                # Active Data Space (Green)
                self.canvas.create_rectangle(current_x, 0, current_x + used_px, canvas_height, fill="#2ECC71", outline="")
                if used_px > 35:
                    self.canvas.create_text(current_x + used_px/2, canvas_height/2, text=f"{p.process_id}\n({p.used})", fill="black", font=("Arial", 11, "bold"), justify="center")
                
                # Internal Fragmentation (Red striped/solid block)
                if frag_px > 0:
                    frag_start = current_x + used_px
                    self.canvas.create_rectangle(frag_start, 0, frag_start + frag_px, canvas_height, fill="#E74C3C", outline="")
                    if frag_px > 35:
                        self.canvas.create_text(frag_start + frag_px/2, canvas_height/2, text=f"Wasted\n({p.size-p.used})", fill="white", font=("Arial", 9, "bold"), justify="center")
            
            # Thick black outline encompassing the WHOLE FIXED PARTITION
            self.canvas.create_rectangle(current_x, 0, current_x + total_px, canvas_height, fill="", outline="black", width=3)
            current_x += total_px
            
        # Draw the remaining Unpartitioned memory at the end (Dark Gray)
        unpartitioned = self.total_memory - sum(p.size for p in self.manager.partitions)
        if unpartitioned > 0:
            unp_px = unpartitioned * scale_factor
            self.canvas.create_rectangle(current_x, 0, canvas_width, canvas_height, fill="#34495E", outline="black", width=3)
            if unp_px > 60:
                self.canvas.create_text(current_x + unp_px/2, canvas_height/2, text=f"Unpartitioned Space\n({unpartitioned} units left)", fill="white", font=("Arial", 12, "bold"), justify="center")

if __name__ == "__main__":
    app = FixedPartitionVisualizer()
    app.mainloop()
