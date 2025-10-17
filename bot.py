import tkinter as tk
from tkinter import ttk, messagebox
import json
import time
import threading
import random

# pairs + positions
DATA_FILE = "equities.json"

def fetch_mock_api(symbol):
    return {
        "price": 100
    }
    
def mock_chatgpt_res(message):
    return f"Response to: {message}"


class TradingBotGui:
    def __init__(self, root):
        self.root = root
        self.root.title("Trading Bot")
        self.equities = self.load_equities()
        self.system_running = False
        
        self.form_frame = tk.Frame(root)
        self.form_frame.pack(pady=16)
        
        # form to add a new equity
        tk.Label(self.form_frame, text="Symbol:").grid(row=0,column=0)
        self.symbol_entry = tk.Entry(self.form_frame).grid(row=0, column=1)
        # self.symbol_entry.grid(row=0,column=1)
        
        tk.Label(self.form_frame, text="Levels:").grid(row=1,column=0)
        self.levels_entry = tk.Entry(self.form_frame).grid(row=1,column=1)
        
        tk.Label(self.form_frame, text="Drawdown%:").grid(row=2,column=0)
        self.drawdown_entry = tk.Entry(self.form_frame).grid(row=2, column=1)
        
        self.add_button = tk.Button(self.form_frame, text="Add Equity", command=self.add_equity).grid(row=3, column=0)
        
        # Table for traded equities
        self.tree = ttk.Treeview(root, columns=("Symbol", "Position", "Entry Price", "Levels", "Status"), show="headings")
        for col in ["Symbol", "Position", "Entry Price", "Levels", "Status"]:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(pady=16)
        
        # Controls
        self.toggle_system_button = tk.Button(root, text="Toggle Selected System", command=self.toggle_system)
        self.toggle_system_button.pack(pady=6)
        
        self.remove_button = tk.Button(root, text="Remove Selected Equity:", command = self.remove_selected_equity)
        self.remove_button.pack(pady=6)
        
        # AI Component
        self.chat_frame = tk.Frame(root)
        self.chat_frame.pack(pady=10)
        
        self.chat_input = tk.Entry(self.chat_frame, width=60).grid(row=0,column=0,padx=6)
        
        self.send_button = tk.Button(self.chat_frame, text="Send", command=self.send_message).grid(row=1, column=0)
        
        self.chat_output = tk.Text(root, height=6, width=60, state=tk.DISABLED)
        self.chat_output.pack()
        
        # Load saved data
        self.refresh_table()
        
        # Auto-refresh
        self.running = True
        self.auto_update_thread = threading.Thread(target=self.auto_update, daemon=True)
        self.auto_update_thread.start()
        
    def add_equity(self):
        symbol = self.symbol_entry.get().upper()
        levels = self.levels_entry.get()
        drawdown = self.drawdown_entry.get()
        
        if not symbol or not levels.isdigit() or not drawdown.replace('.','',1).isdigit():
            messagebox.showerror("Error", "Invalid Input")
            
        levels = int(levels)
        drawdown = float(drawdown) / 100
        entry_price = fetch_mock_api(symbol)['price']
        
        level_prices = {i + 1 : round(entry_price * (1-drawdown*(i+1),2)) for i in range(levels)}
        
        self.equities[symbol] = {
            "position": 0,
            "entry_price": entry_price,
            "levels": level_prices,
            "status": "Off"
        }
        self.save_equities()
        self.refresh_table()