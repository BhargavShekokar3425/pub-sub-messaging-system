#!/usr/bin/env python3

import tkinter as tk
from tkinter import Canvas, Label, Button, Text, Scrollbar, Frame
import threading
import time
from datetime import datetime
from collections import deque

class PubSubVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Pub-Sub Messaging System Visualizer")
        self.root.geometry("1400x900")
        self.root.configure(bg='#f0f0f0')
        
        # Define colors
        self.color_publisher = '#FF6B6B'
        self.color_subscriber = '#4ECDC4'
        self.color_broker = '#FFE66D'
        self.color_topic_sports = '#95E1D3'
        self.color_topic_tech = '#F38181'
        self.color_topic_weather = '#AA96DA'
        
        # Message queue
        self.message_queue = deque(maxlen=100)
        self.lock = threading.Lock()
        
        # Create UI
        self.create_ui()
        
        # Start simulation
        self.message_counter = 0
        self.pub_counter = [0, 0]  # PUB1, PUB2 counters
        self.start_simulation()
    
    def create_ui(self):
        # Main container
        main_frame = Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = Label(main_frame, text="Pub-Sub Messaging System", 
                           font=("Arial", 20, "bold"), bg='#f0f0f0')
        title_label.pack(pady=10)
        
        # Canvas for visualization
        canvas_frame = Frame(main_frame, bg='white', relief=tk.SUNKEN, bd=2)
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.canvas = Canvas(canvas_frame, bg='white', width=900, height=500)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Draw initial system
        self.draw_system()
        
        # Message log area
        log_frame = Frame(main_frame)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        log_title = Label(log_frame, text="Message Log", 
                         font=("Arial", 12, "bold"), bg='#f0f0f0')
        log_title.pack(anchor='w')
        
        # Text widget with scrollbar
        scrollbar = Scrollbar(log_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text = Text(log_frame, height=8, yscrollcommand=scrollbar.set,
                            font=("Courier", 9), bg='#f5f5f5')
        self.log_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.log_text.yview)
        
        # Control buttons
        btn_frame = Frame(main_frame, bg='#f0f0f0')
        btn_frame.pack(fill=tk.X, pady=10)
        
        self.start_btn = Button(btn_frame, text="Start Simulation", 
                               command=self.start_simulation, bg='#4ECDC4', fg='white')
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.pause_btn = Button(btn_frame, text="Pause", 
                               command=self.toggle_pause, bg='#FFB347', fg='white')
        self.pause_btn.pack(side=tk.LEFT, padx=5)
        
        self.reset_btn = Button(btn_frame, text="Reset", 
                               command=self.reset_simulation, bg='#FF6B6B', fg='white')
        self.reset_btn.pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = Label(main_frame, text="Status: Ready", 
                                 font=("Arial", 10), bg='#f0f0f0', fg='#333')
        self.status_label.pack(anchor='w')
    
    def draw_system(self):
        self.canvas.delete("all")
        
        # Draw publishers on the left
        pub_y = 100
        self.pub_positions = {}
        
        for i, pub in enumerate(['PUB1', 'PUB2']):
            y = pub_y + i * 150
            self.pub_positions[pub] = (100, y)
            # Draw publisher box
            self.canvas.create_rectangle(50, y-30, 150, y+30, 
                                         fill=self.color_publisher, outline='black', width=2)
            self.canvas.create_text(100, y, text=pub, font=("Arial", 11, "bold"), fill='white')
            
            # Draw topics for this publisher
            if pub == 'PUB1':
                topics = ['sports', 'weather']
            else:
                topics = ['technology']
            
            topic_x = 180
            for j, topic in enumerate(topics):
                tx = topic_x + j * 90
                self.canvas.create_rectangle(tx-30, y-15, tx+60, y+15,
                                            fill=self.get_topic_color(topic), 
                                            outline='gray', width=1)
                self.canvas.create_text(tx+15, y, text=topic, 
                                       font=("Arial", 8), fill='white')
        
        # Draw broker in the center
        broker_x, broker_y = 700, 250
        self.broker_pos = (broker_x, broker_y)
        
        # Broker circle
        self.canvas.create_oval(broker_x-50, broker_y-50, broker_x+50, broker_y+50,
                               fill=self.color_broker, outline='black', width=3)
        self.canvas.create_text(broker_x, broker_y-10, text="BROKER", 
                               font=("Arial", 10, "bold"))
        self.canvas.create_text(broker_x, broker_y+10, text="SERVER", 
                               font=("Arial", 10, "bold"))
        
        # Draw subscribers on the right
        sub_y = 80
        self.sub_positions = {}
        subscriptions = {
            'SUB1': ['sports', 'weather'],
            'SUB2': ['technology'],
            'SUB3': ['sports', 'technology']
        }
        
        for i, (sub, subs_topics) in enumerate(subscriptions.items()):
            y = sub_y + i * 150
            self.sub_positions[sub] = (1150, y)
            
            # Draw subscriber box
            self.canvas.create_rectangle(1100, y-30, 1200, y+30,
                                        fill=self.color_subscriber, outline='black', width=2)
            self.canvas.create_text(1150, y, text=sub, font=("Arial", 11, "bold"), fill='white')
            
            # Draw subscribed topics
            topic_x = 850
            for j, topic in enumerate(subs_topics):
                tx = topic_x + j * 90
                self.canvas.create_rectangle(tx-30, y-15, tx+60, y+15,
                                            fill=self.get_topic_color(topic),
                                            outline='gray', width=1)
                self.canvas.create_text(tx+15, y, text=topic,
                                       font=("Arial", 8), fill='white')
        
        # Draw connection lines
        for pub in self.pub_positions:
            pub_x, pub_y = self.pub_positions[pub]
            self.canvas.create_line(pub_x+100, pub_y, broker_x-50, broker_y,
                                   fill='#666', width=2, dash=(4, 4))
        
        for sub in self.sub_positions:
            sub_x, sub_y = self.sub_positions[sub]
            self.canvas.create_line(broker_x+50, broker_y, sub_x-50, sub_y,
                                   fill='#666', width=2, dash=(4, 4))
        
        # Draw title
        self.canvas.create_text(700, 20, text="Publisher → Broker → Subscriber Flow",
                               font=("Arial", 12, "bold"), fill='#333')
    
    def get_topic_color(self, topic):
        if topic == 'sports':
            return self.color_topic_sports
        elif topic == 'technology':
            return self.color_topic_tech
        elif topic == 'weather':
            return self.color_topic_weather
        return '#CCCCCC'
    
    def add_log_message(self, message):
        with self.lock:
            self.message_queue.append(message)
        self.update_log_display()
    
    def update_log_display(self):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        
        with self.lock:
            for msg in self.message_queue:
                self.log_text.insert(tk.END, msg + '\n')
        
        self.log_text.config(state=tk.DISABLED)
        self.log_text.see(tk.END)
    
    def animate_message(self, sender_type, sender_name, topic, message, recipients):
        """Animate a message from sender to recipients"""
        if sender_type == 'pub':
            start_pos = self.pub_positions.get(sender_name)
            broker_pos = self.broker_pos
        else:
            start_pos = self.broker_pos
            return  # Broker to subscribers animation
        
        if start_pos is None:
            return
        
        # Draw message path
        for step in range(20):
            self.canvas.after(30 * step)  # Stagger the animation
    
    def simulate_message_flow(self):
        """Simulate the pub-sub message flow"""
        messages = [
            ('PUB1', 'sports', 'vkohli', ['SUB1', 'SUB3']),
            ('PUB1', 'weather', 'rainy', ['SUB1']),
            ('PUB2', 'technology', 'cricket', ['SUB2', 'SUB3']),
        ]
        
        pub_list = ['PUB1', 'PUB2']
        pub_index = 0
        
        while self.running:
            # Alternate between PUB1 and PUB2
            pub_name = pub_list[pub_index % 2]
            
            if pub_name == 'PUB1':
                # PUB1 publishes sports and weather
                self.message_counter += 1
                self.pub_counter[0] += 1
                
                # Publish to sports
                timestamp = datetime.now().strftime("%H:%M:%S")
                log_msg = f"[{timestamp}] PUB1 published to sports: 'vkohli'"
                self.add_log_message(log_msg)
                
                # Broker forwards to SUB1, SUB3
                time.sleep(0.5)
                log_msg = f"  ├─ Broker forwarded to SUB1 (subscribed)"
                self.add_log_message(log_msg)
                log_msg = f"  └─ Broker forwarded to SUB3 (subscribed)"
                self.add_log_message(log_msg)
                
                # Publish to weather
                time.sleep(2)
                timestamp = datetime.now().strftime("%H:%M:%S")
                log_msg = f"[{timestamp}] PUB1 published to weather: 'rainy'"
                self.add_log_message(log_msg)
                
                time.sleep(0.5)
                log_msg = f"  └─ Broker forwarded to SUB1 (subscribed)"
                self.add_log_message(log_msg)
                
            else:  # PUB2
                # PUB2 publishes technology
                self.message_counter += 1
                self.pub_counter[1] += 1
                
                timestamp = datetime.now().strftime("%H:%M:%S")
                log_msg = f"[{timestamp}] PUB2 published to technology: 'cricket'"
                self.add_log_message(log_msg)
                
                time.sleep(0.5)
                log_msg = f"  ├─ Broker forwarded to SUB2 (subscribed)"
                self.add_log_message(log_msg)
                log_msg = f"  └─ Broker forwarded to SUB3 (subscribed)"
                self.add_log_message(log_msg)
            
            # Update status
            status = f"Status: Running... (Messages: {self.message_counter} | PUB1: {self.pub_counter[0]} | PUB2: {self.pub_counter[1]})"
            self.status_label.config(text=status)
            
            # Wait 5 seconds before next message
            for _ in range(50):  # 50 * 0.1 = 5 seconds
                if not self.running:
                    break
                time.sleep(0.1)
            
            pub_index += 1
    
    def start_simulation(self):
        if not hasattr(self, 'running') or not self.running:
            self.running = True
            self.message_queue.clear()
            self.message_counter = 0
            self.pub_counter = [0, 0]
            
            self.add_log_message("=" * 60)
            self.add_log_message("SIMULATION STARTED")
            self.add_log_message("=" * 60)
            self.add_log_message("")
            self.add_log_message("Subscriptions:")
            self.add_log_message("  SUB1: sports, weather")
            self.add_log_message("  SUB2: technology")
            self.add_log_message("  SUB3: sports, technology")
            self.add_log_message("")
            self.add_log_message("Publishing Permissions:")
            self.add_log_message("  PUB1: sports, weather")
            self.add_log_message("  PUB2: technology")
            self.add_log_message("")
            self.add_log_message("Starting message flow...")
            self.add_log_message("")
            
            self.start_btn.config(state=tk.DISABLED)
            
            # Start simulation in a separate thread
            sim_thread = threading.Thread(target=self.simulate_message_flow, daemon=True)
            sim_thread.start()
    
    def toggle_pause(self):
        if hasattr(self, 'running'):
            self.running = not self.running
            if self.running:
                self.pause_btn.config(text="Pause")
                self.add_log_message("")
                self.add_log_message(">>> Simulation Resumed <<<")
                self.add_log_message("")
            else:
                self.pause_btn.config(text="Resume")
                self.add_log_message("")
                self.add_log_message(">>> Simulation Paused <<<")
                self.add_log_message("")
    
    def reset_simulation(self):
        self.running = False
        self.message_queue.clear()
        self.message_counter = 0
        self.pub_counter = [0, 0]
        self.update_log_display()
        self.status_label.config(text="Status: Ready")
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(text="Pause")
        self.add_log_message(">>> Simulation Reset <<<")

def main():
    root = tk.Tk()
    app = PubSubVisualizer(root)
    root.mainloop()

if __name__ == "__main__":
    main()
