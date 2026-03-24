import tkinter as tk
from tkinter import Canvas, Label, Button, Text, Scrollbar, Frame, LabelFrame
import threading
import time
from datetime import datetime
from collections import deque
import math

class PubSubVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Pub-Sub Messaging System - Live Visualizer")
        self.root.geometry("1600x1000")
        self.root.configure(bg='#1a1a1a')
        
        # ==================== COLORS ====================
        self.color_publisher = '#FF6B6B'
        self.color_subscriber = '#4ECDC4'
        self.color_broker = '#FFE66D'
        self.color_topic_sports = '#95E1D3'
        self.color_topic_tech = '#F38181'
        self.color_topic_weather = '#AA96DA'
        self.color_bg = '#1a1a1a'
        self.color_panel = '#2a2a2a'
        self.color_text = '#E0E0E0'
        
        # Log colors
        self.color_publish = '#FF9999'
        self.color_route = '#FFD700'
        self.color_deliver = '#90EE90'
        self.color_error = '#FF6B6B'
        self.color_info = '#87CEEB'
        
        # ==================== DATA STRUCTURES ====================
        self.message_queue = deque(maxlen=150)
        self.event_queue = deque(maxlen=50)
        self.lock = threading.Lock()
        self.running = False
        self.paused = False
        
        # Statistics
        self.stats = {
            'total_messages': 0,
            'pub1_messages': 0,
            'pub2_messages': 0,
            'delivered_count': 0,
            'start_time': None,
            'topics_used': set()
        }
        
        # Subscriptions and permissions
        self.subscriptions = {
            'SUB1': ['sports', 'weather'],
            'SUB2': ['technology'],
            'SUB3': ['sports', 'technology']
        }
        
        self.pub_permissions = {
            'PUB1': ['sports', 'weather'],
            'PUB2': ['technology']
        }
        
        # Create UI
        self.create_ui()
        
    def create_ui(self):
        """Create the main UI layout"""
        # ==================== MAIN CONTAINER ====================
        main_frame = Frame(self.root, bg=self.color_bg)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        # ==================== HEADER ====================
        header_frame = Frame(main_frame, bg='#0a0a0a', height=60)
        header_frame.pack(fill=tk.X, pady=(0, 8))
        header_frame.pack_propagate(False)
        
        title = Label(header_frame, text="━━━ Pub-Sub Messaging System Live Monitor ━━━", 
                     font=("Arial", 18, "bold"), bg='#0a0a0a', fg='#FFD700')
        title.pack(pady=10)
        
        # ==================== CONTENT LAYOUT ====================
        content_frame = Frame(main_frame, bg=self.color_bg)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left side: Canvas visualization
        left_frame = Frame(content_frame, bg=self.color_bg)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 4))
        
        # Right side: Logs and Stats
        right_frame = Frame(content_frame, bg=self.color_bg)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(4, 0))
        
        # ==================== CANVAS SECTION ====================
        canvas_label = Label(left_frame, text="System Architecture & Message Flow", 
                            font=("Arial", 11, "bold"), bg=self.color_bg, fg=self.color_text)
        canvas_label.pack(anchor='w', pady=(0, 4))
        
        canvas_frame = LabelFrame(left_frame, bg=self.color_panel, fg=self.color_text, 
                                  text="", relief=tk.RIDGE, bd=2)
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 4))
        
        self.canvas = Canvas(canvas_frame, bg='#0f0f0f', width=750, height=550, 
                           highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        self.draw_system()
        
        # ==================== STATS SECTION ====================
        stats_label = Label(left_frame, text="Live Statistics", 
                           font=("Arial", 11, "bold"), bg=self.color_bg, fg=self.color_text)
        stats_label.pack(anchor='w', pady=(8, 4))
        
        stats_frame = LabelFrame(left_frame, bg=self.color_panel, fg=self.color_text, 
                                text="", relief=tk.RIDGE, bd=2)
        stats_frame.pack(fill=tk.X)
        
        # Stats grid
        self.stat_labels = {}
        stats_data = [
            ('Total Messages', 'total_messages', '#FFE66D'),
            ('PUB1 Messages', 'pub1_messages', '#FF6B6B'),
            ('PUB2 Messages', 'pub2_messages', '#F38181'),
            ('Delivered', 'delivered_count', '#90EE90'),
        ]
        
        for i, (label_text, key, color) in enumerate(stats_data):
            row_frame = Frame(stats_frame, bg=self.color_panel)
            row_frame.pack(fill=tk.X, padx=8, pady=6)
            
            label = Label(row_frame, text=label_text + ":", 
                         font=("Arial", 10, "bold"), bg=self.color_panel, fg=self.color_text,
                         width=20, anchor='w')
            label.pack(side=tk.LEFT)
            
            value_label = Label(row_frame, text="0", 
                               font=("Arial", 12, "bold"), bg=self.color_panel, fg=color)
            value_label.pack(side=tk.RIGHT, padx=10)
            self.stat_labels[key] = value_label
        
        # ==================== RIGHT SIDE: LOGS AND EVENTS ====================
        
        # Events section
        events_label = Label(right_frame, text="Live Events", 
                            font=("Arial", 11, "bold"), bg=self.color_bg, fg=self.color_text)
        events_label.pack(anchor='w', pady=(0, 4))
        
        events_frame = LabelFrame(right_frame, bg=self.color_panel, fg=self.color_text,
                                 text="", relief=tk.RIDGE, bd=2)
        events_frame.pack(fill=tk.BOTH, expand=False, pady=(0, 4), ipady=4)
        
        events_scroll = Scrollbar(events_frame)
        events_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.events_text = Text(events_frame, height=8, width=60,
                               yscrollcommand=events_scroll.set,
                               font=("Courier", 9), bg='#0f0f0f', fg=self.color_text,
                               insertbackground=self.color_text)
        self.events_text.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        events_scroll.config(command=self.events_text.yview)
        
        # Message log section
        log_label = Label(right_frame, text="Message Log", 
                         font=("Arial", 11, "bold"), bg=self.color_bg, fg=self.color_text)
        log_label.pack(anchor='w', pady=(8, 4))
        
        log_frame_widget = LabelFrame(right_frame, bg=self.color_panel, fg=self.color_text,
                                      text="", relief=tk.RIDGE, bd=2)
        log_frame_widget.pack(fill=tk.BOTH, expand=True, pady=(0, 4))
        
        log_scroll = Scrollbar(log_frame_widget)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text = Text(log_frame_widget, height=12,
                            yscrollcommand=log_scroll.set,
                            font=("Courier", 9), bg='#0f0f0f', fg=self.color_text,
                            insertbackground=self.color_text)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        log_scroll.config(command=self.log_text.yview)
        
        # Configure text tags for colors
        self.log_text.tag_config('publish', foreground=self.color_publish)
        self.log_text.tag_config('route', foreground=self.color_route)
        self.log_text.tag_config('deliver', foreground=self.color_deliver)
        self.log_text.tag_config('error', foreground=self.color_error)
        self.log_text.tag_config('info', foreground=self.color_info)
        self.log_text.tag_config('timestamp', foreground='#888888')
        
        # ==================== CONTROL PANEL ====================
        control_frame = Frame(main_frame, bg=self.color_panel, relief=tk.RIDGE, bd=2)
        control_frame.pack(fill=tk.X, pady=8, ipady=6)
        
        button_frame = Frame(control_frame, bg=self.color_panel)
        button_frame.pack(side=tk.LEFT, padx=10)
        
        self.start_btn = Button(button_frame, text="▶ Start", 
                               command=self.start_simulation, 
                               bg='#4ECDC4', fg='white', 
                               font=("Arial", 10, "bold"), padx=15, pady=5)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.pause_btn = Button(button_frame, text="⏸ Pause", 
                               command=self.toggle_pause,
                               bg='#FFB347', fg='white',
                               font=("Arial", 10, "bold"), padx=15, pady=5)
        self.pause_btn.pack(side=tk.LEFT, padx=5)
        
        self.reset_btn = Button(button_frame, text="⟲ Reset", 
                               command=self.reset_simulation,
                               bg='#FF6B6B', fg='white',
                               font=("Arial", 10, "bold"), padx=15, pady=5)
        self.reset_btn.pack(side=tk.LEFT, padx=5)
        
        # Status display
        status_frame = Frame(control_frame, bg=self.color_panel)
        status_frame.pack(side=tk.RIGHT, padx=10)
        
        self.status_label = Label(status_frame, text="Status: Ready", 
                                 font=("Arial", 10, "bold"), bg=self.color_panel, 
                                 fg='#90EE90')
        self.status_label.pack()
        
        self.uptime_label = Label(status_frame, text="Uptime: 00:00", 
                                 font=("Arial", 9), bg=self.color_panel, 
                                 fg='#87CEEB')
        self.uptime_label.pack()
    
    def draw_system(self):
        """Draw the system architecture"""
        self.canvas.delete("all")
        
        # Background
        self.canvas.create_rectangle(0, 0, 750, 550, fill='#0f0f0f', outline='#333')
        
        # Title
        self.canvas.create_text(375, 20, text="Message Flow Architecture", 
                               font=("Arial", 12, "bold"), fill=self.color_text)
        
        # Publishers
        pub_y_start = 80
        self.pub_positions = {}
        for i, pub in enumerate(['PUB1', 'PUB2']):
            y = pub_y_start + i * 150
            self.pub_positions[pub] = (80, y)
            
            # Publisher box
            self.canvas.create_rectangle(30, y-35, 130, y+35,
                                        fill=self.color_publisher, outline='#FF4444', width=2)
            self.canvas.create_text(80, y, text=pub, font=("Arial", 11, "bold"), fill='white')
            
            # Topics
            topics = self.pub_permissions[pub]
            for j, topic in enumerate(topics):
                topic_y = y - 20 + j * 20
                self.canvas.create_text(180, topic_y, text=f"→ {topic}", 
                                       font=("Arial", 8), fill=self.get_topic_color(topic),
                                       anchor='w')
        
        # Broker
        broker_x, broker_y = 375, 200
        self.broker_pos = (broker_x, broker_y)
        
        # Broker circle with glow
        self.canvas.create_oval(broker_x-70, broker_y-70, broker_x+70, broker_y+70,
                               fill=self.color_broker, outline='#FFD700', width=3)
        self.canvas.create_text(broker_x, broker_y-20, text="BROKER", 
                               font=("Arial", 11, "bold"), fill='#333')
        self.canvas.create_text(broker_x, broker_y+5, text="PORT: 5000", 
                               font=("Arial", 9), fill='#333')
        self.canvas.create_text(broker_x, broker_y+25, text="poll() - Event-Driven", 
                               font=("Arial", 8, "italic"), fill='#333')
        
        # Subscribers
        sub_y_start = 70
        self.sub_positions = {}
        for i, (sub, topics) in enumerate(self.subscriptions.items()):
            y = sub_y_start + i * 150
            self.sub_positions[sub] = (670, y)
            
            # Subscriber box
            self.canvas.create_rectangle(620, y-35, 720, y+35,
                                        fill=self.color_subscriber, outline='#44DDDD', width=2)
            self.canvas.create_text(670, y, text=sub, font=("Arial", 11, "bold"), fill='white')
            
            # Subscriptions
            for j, topic in enumerate(topics):
                topic_y = y - 20 + j * 20
                self.canvas.create_text(550, topic_y, text=f"{topic} →", 
                                       font=("Arial", 8), fill=self.get_topic_color(topic),
                                       anchor='e')
        
        # Connection lines
        for pub in self.pub_positions:
            pub_x, pub_y = self.pub_positions[pub]
            self.canvas.create_line(pub_x+130, pub_y, broker_x-70, broker_y,
                                   fill='#555', width=2, dash=(5, 5))
        
        for sub in self.sub_positions:
            sub_x, sub_y = self.sub_positions[sub]
            self.canvas.create_line(broker_x+70, broker_y, sub_x-50, sub_y,
                                   fill='#555', width=2, dash=(5, 5))
    
    def get_topic_color(self, topic):
        """Get color for a topic"""
        colors = {
            'sports': self.color_topic_sports,
            'technology': self.color_topic_tech,
            'weather': self.color_topic_weather
        }
        return colors.get(topic, '#999999')
    
    def add_log_message(self, message, tag='info'):
        """Add a message to the log with color coding"""
        with self.lock:
            self.message_queue.append((message, tag))
        self.update_log_display()
    
    def add_event(self, event_text):
        """Add an event to the events log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        with self.lock:
            self.event_queue.append(f"[{timestamp}] {event_text}")
        self.update_events_display()
    
    def update_log_display(self):
        """Update the log text widget"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        
        with self.lock:
            for msg, tag in self.message_queue:
                if msg.startswith('['):
                    # Extract timestamp
                    bracket_idx = msg.find(']')
                    if bracket_idx > 0:
                        ts = msg[:bracket_idx+1]
                        rest = msg[bracket_idx+1:]
                        self.log_text.insert(tk.END, ts, 'timestamp')
                        self.log_text.insert(tk.END, rest + '\n', tag)
                    else:
                        self.log_text.insert(tk.END, msg + '\n', tag)
                else:
                    self.log_text.insert(tk.END, msg + '\n', tag)
        
        self.log_text.config(state=tk.DISABLED)
        self.log_text.see(tk.END)
    
    def update_events_display(self):
        """Update the events text widget"""
        self.events_text.config(state=tk.NORMAL)
        self.events_text.delete(1.0, tk.END)
        
        with self.lock:
            for event in self.event_queue:
                self.events_text.insert(tk.END, event + '\n', 'info')
        
        self.events_text.config(state=tk.DISABLED)
        self.events_text.see(tk.END)
    
    def update_stats_display(self):
        """Update the statistics display"""
        self.stat_labels['total_messages'].config(
            text=str(self.stats['total_messages']))
        self.stat_labels['pub1_messages'].config(
            text=str(self.stats['pub1_messages']))
        self.stat_labels['pub2_messages'].config(
            text=str(self.stats['pub2_messages']))
        self.stat_labels['delivered_count'].config(
            text=str(self.stats['delivered_count']))
    
    def animate_message_travel(self, start_pos, end_pos, topic, message_text, duration=1.0):
        """Animate a message block traveling between two points"""
        start_x, start_y = start_pos
        end_x, end_y = end_pos
        steps = 20
        color = self.get_topic_color(topic)
        
        for step in range(steps):
            if not self.running or self.paused:
                break
                
            # Calculate interpolation
            progress = step / steps
            current_x = start_x + (end_x - start_x) * progress
            current_y = start_y + (end_y - start_y) * progress
            
            # Draw message block
            self.canvas.delete("message_block")
            
            # Animated box with glow
            box_size = 20
            self.canvas.create_rectangle(
                current_x - box_size, current_y - 12,
                current_x + box_size, current_y + 12,
                fill=color, outline='white', width=2, tags="message_block"
            )
            
            # Message preview
            preview = message_text[:8] + ".." if len(message_text) > 10 else message_text
            self.canvas.create_text(
                current_x, current_y, text=preview,
                font=("Arial", 7, "bold"), fill='white', tags="message_block"
            )
            
            self.root.update()
            time.sleep(duration / steps)
    
    def highlight_node(self, node_name, duration=0.5):
        """Highlight a node in the architecture diagram"""
        if node_name in self.pub_positions:
            x, y = self.pub_positions[node_name]
            color = self.color_publisher
        elif node_name == "BROKER":
            x, y = self.broker_pos
            color = self.color_broker
        elif node_name in self.sub_positions:
            x, y = self.sub_positions[node_name]
            color = self.color_subscriber
        else:
            return
        
        # Create pulsing highlight
        for pulse in range(3):
            self.canvas.delete("highlight")
            
            # Outer glow
            glow_radius = 80 + pulse * 10
            self.canvas.create_oval(
                x - glow_radius, y - glow_radius,
                x + glow_radius, y + glow_radius,
                outline=color, width=2, tags="highlight"
            )
            
            self.root.update()
            time.sleep(duration / 3)
    
    def show_routing_path(self, source, destinations, topic):
        """Show animated routing path from source through broker to destinations"""
        color = self.get_topic_color(topic)
        
        # Highlight source
        self.highlight_node(source, 0.3)
        
        # Show path to broker
        if source in self.pub_positions:
            source_pos = self.pub_positions[source]
            self.animate_message_travel(source_pos, self.broker_pos, topic, f"{source}→{topic}", 0.6)
        
        # Highlight broker
        self.highlight_node("BROKER", 0.3)
        
        # Show paths to each destination
        for dest in destinations:
            if dest in self.sub_positions:
                dest_pos = self.sub_positions[dest]
                self.animate_message_travel(self.broker_pos, dest_pos, topic, f"→{topic}", 0.6)
                self.highlight_node(dest, 0.3)
    
    def simulate_message_flow(self):
        """Simulate the complete pub-sub message flow"""
        message_scenarios = [
            ('PUB1', 'sports', 'Cricket Match: India vs Australia', ['SUB1', 'SUB3']),
            ('PUB1', 'weather', 'Monsoon Alert: Heavy Rainfall', ['SUB1']),
            ('PUB2', 'technology', 'New Python 3.12 Release', ['SUB2', 'SUB3']),
            ('PUB1', 'sports', 'Football: World Cup Final Tonight', ['SUB1', 'SUB3']),
            ('PUB2', 'technology', 'AI Model Breakthrough', ['SUB2', 'SUB3']),
        ]
        
        cycle = 0
        while self.running:
            # Wait if paused
            while self.paused and self.running:
                time.sleep(0.1)
            
            if not self.running:
                break
            
            # Get message scenario
            scenario = message_scenarios[cycle % len(message_scenarios)]
            pub, topic, msg_content, recipients = scenario
            
            # ==================== PUBLISH PHASE ====================
            self.add_event(f"📤 {pub} publishing to '{topic}'")
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.add_log_message(
                f"[{timestamp}] 📤 PUBLISH: {pub} → {topic}",
                'publish'
            )
            self.add_log_message(
                f"        Message: \"{msg_content}\"",
                'publish'
            )
            
            self.stats['total_messages'] += 1
            if pub == 'PUB1':
                self.stats['pub1_messages'] += 1
            else:
                self.stats['pub2_messages'] += 1
            self.stats['topics_used'].add(topic)
            
            self.update_stats_display()
            
            # Animate publisher highlighting and message travel to broker
            if pub in self.pub_positions:
                source_pos = self.pub_positions[pub]
                self.animate_message_travel(source_pos, self.broker_pos, topic, 
                                          f"{pub}→{topic}", 0.7)
            
            time.sleep(0.2)
            
            # ==================== BROKER VALIDATION ====================
            self.add_event(f"🔍 Broker validating permissions...")
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.add_log_message(
                f"[{timestamp}] 🔍 BROKER: Received message from {pub}",
                'route'
            )
            self.add_log_message(
                f"        Validating: {pub} → {topic}",
                'route'
            )
            
            # Highlight broker with pulsing effect
            self.highlight_node("BROKER", 0.4)
            
            # ==================== ROUTING PHASE ====================
            self.add_log_message(
                f"        ✓ Permission valid - {pub} can publish to '{topic}'",
                'route'
            )
            self.add_log_message(
                f"        Finding subscribers for '{topic}'...",
                'route'
            )
            
            time.sleep(0.3)
            
            # ==================== DELIVERY PHASE ====================
            self.add_event(f"📭 Routing to {len(recipients)} subscriber(s)...")
            
            for i, recipient in enumerate(recipients, 1):
                timestamp = datetime.now().strftime("%H:%M:%S")
                
                self.add_log_message(
                    f"[{timestamp}] ✉️  DELIVER: → {recipient}",
                    'deliver'
                )
                self.add_log_message(
                    f"        Topic: '{topic}' | Message: \"{msg_content}\"",
                    'deliver'
                )
                
                # Animate message traveling to subscriber
                if recipient in self.sub_positions:
                    dest_pos = self.sub_positions[recipient]
                    self.animate_message_travel(self.broker_pos, dest_pos, topic, 
                                              f"→{recipient}", 0.6)
                    
                    # Highlight subscriber receiving message
                    self.highlight_node(recipient, 0.3)
                
                self.stats['delivered_count'] += 1
                self.update_stats_display()
                
                if i < len(recipients):
                    self.add_log_message("        ---", 'deliver')
                
                time.sleep(0.2)
            
            # ==================== CYCLE COMPLETE ====================
            self.add_event(f"✅ Message cycle complete!")
            self.add_log_message(
                f"        Delivered to {len(recipients)} subscriber(s) ✓",
                'deliver'
            )
            self.add_log_message("", 'info')
            
            # Clean up animation elements
            self.canvas.delete("message_block", "highlight")
            self.draw_system()
            
            # Update status
            elapsed = time.time() - self.stats['start_time'] if self.stats['start_time'] else 0
            minutes = int(elapsed) // 60
            seconds = int(elapsed) % 60
            status = f"Status: Running... | Messages Processed: {self.stats['total_messages']} | Topics: {', '.join(sorted(self.stats['topics_used']))}"
            self.status_label.config(text=status)
            self.uptime_label.config(text=f"Uptime: {minutes:02d}:{seconds:02d}")
            
            # Wait before next message
            for _ in range(30):  # 30 * 0.2 = 6 seconds
                if not self.running:
                    break
                time.sleep(0.2)
            
            cycle += 1
    
    def start_simulation(self):
        """Start the simulation"""
        if not self.running:
            self.running = True
            self.paused = False
            self.message_queue.clear()
            self.event_queue.clear()
            
            # Reset stats
            self.stats = {
                'total_messages': 0,
                'pub1_messages': 0,
                'pub2_messages': 0,
                'delivered_count': 0,
                'start_time': time.time(),
                'topics_used': set()
            }
            
            # Initial logs
            self.add_log_message("", 'info')
            self.add_log_message("=" * 65, 'info')
            self.add_log_message("🚀 PUB-SUB SIMULATION STARTED", 'info')
            self.add_log_message("=" * 65, 'info')
            
            self.add_log_message("", 'info')
            self.add_log_message("📋 System Configuration:", 'info')
            
            self.add_log_message("", 'info')
            self.add_log_message("  Publishers & Permissions:", 'info')
            for pub, topics in self.pub_permissions.items():
                self.add_log_message(f"    • {pub}: {', '.join(topics)}", 'info')
            
            self.add_log_message("", 'info')
            self.add_log_message("  Subscribers & Subscriptions:", 'info')
            for sub, topics in self.subscriptions.items():
                self.add_log_message(f"    • {sub}: {', '.join(topics)}", 'info')
            
            self.add_log_message("", 'info')
            self.add_log_message("─" * 65, 'info')
            self.add_log_message("", 'info')
            
            self.add_event("System initialized")
            self.add_event("Ready to process messages")
            
            self.start_btn.config(state=tk.DISABLED)
            self.pause_btn.config(state=tk.NORMAL)
            
            # Start simulation thread
            sim_thread = threading.Thread(target=self.simulate_message_flow, daemon=True)
            sim_thread.start()
    
    def toggle_pause(self):
        """Pause/Resume the simulation"""
        if self.running:
            self.paused = not self.paused
            if self.paused:
                self.pause_btn.config(text="▶ Resume")
                self.add_event("⏸ Simulation PAUSED")
                self.status_label.config(fg='#FFB347', text="Status: Paused")
            else:
                self.pause_btn.config(text="⏸ Pause")
                self.add_event("▶ Simulation RESUMED")
                self.status_label.config(fg='#90EE90', text="Status: Running")
            
            self.add_log_message("", 'info')
    
    def reset_simulation(self):
        """Reset the simulation"""
        self.running = False
        self.paused = False
        self.message_queue.clear()
        self.event_queue.clear()
        
        self.stats = {
            'total_messages': 0,
            'pub1_messages': 0,
            'pub2_messages': 0,
            'delivered_count': 0,
            'start_time': None,
            'topics_used': set()
        }
        
        self.update_log_display()
        self.update_events_display()
        self.update_stats_display()
        
        self.status_label.config(fg='#90EE90', text="Status: Ready")
        self.uptime_label.config(text="Uptime: 00:00")
        
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.NORMAL, text="⏸ Pause")
        
        # Add reset message
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.add_log_message(f"[{timestamp}] 🔄 Simulation RESET", 'info')
        self.add_log_message("", 'info')
        self.add_event("Simulation reset - Ready to start")

def main():
    root = tk.Tk()
    app = PubSubVisualizer(root)
    root.mainloop()

if __name__ == "__main__":
    main()
