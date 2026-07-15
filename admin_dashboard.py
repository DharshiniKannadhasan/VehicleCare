import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import Error

# --- CONFIGURATION MATCHING YOUR FLASK APP ---
db_config = {
    'host': 'localhost',
    'user': 'root',         # Change to your MySQL username
    'password': '123456789', # Change to your MySQL password
    'database': 'vehicle_care_db'
}

class AdminDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Vehicle Care - Secure Server Admin Dashboard")
        self.root.geometry("1100x650")
        self.root.configure(bg="#f4f6f9")
        
        # Style layout setup
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#e1e4e8")
        self.style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        
        # Header title layout (Fixed: using padx/pady instead of padding)
        header_frame = tk.Frame(self.root, bg="#007bff")
        header_frame.pack(fill="x", padx=0, pady=0)
        
        title_lbl = tk.Label(
            header_frame, 
            text="💻 Local Server Administration Console", 
            font=("Segoe UI", 16, "bold"), 
            fg="white", 
            bg="#007bff"
        )
        title_lbl.pack(side="left", padx=20, pady=15)
        
        refresh_btn = tk.Button(
            header_frame, 
            text="🔄 Refresh Data", 
            command=self.fetch_all_data, 
            font=("Segoe UI", 10, "bold"), 
            bg="#28a745", 
            fg="white", 
            relief="flat", 
            padx=15, 
            pady=5, 
            cursor="hand2"
        )
        refresh_btn.pack(side="right", padx=20, pady=15)

        # Tabbed Layout container
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Tab 1: Bookings Management (Fixed background configuration string)
        self.bookings_tab = tk.Frame(notebook, bg="white")
        notebook.add(self.bookings_tab, text="  📅 Service Bookings  ")
        self.setup_bookings_view()
        
        # Tab 2: Users Management (Fixed background configuration string)
        self.users_tab = tk.Frame(notebook, bg="white")
        notebook.add(self.users_tab, text="  👥 Registered Users  ")
        self.setup_users_view()
        
        # Initial database read
        self.fetch_all_data()

    def get_db_connection(self):
        try:
            return mysql.connector.connect(**db_config)
        except Error as e:
            messagebox.showerror("Database Connection Error", f"Could not connect to local MySQL instance:\n{e}")
            return None

    def setup_bookings_view(self):
        # Treeview grid for bookings
        columns = ("id", "name", "email", "phone", "vehicle", "service", "date", "time", "created")
        self.bookings_grid = ttk.Treeview(self.bookings_tab, columns=columns, show="headings")
        
        # Grid Headers Setup
        headings = {
            "id": ("ID", 40), "name": ("Customer Name", 140), "email": ("Email Address", 160),
            "phone": ("Phone Number", 110), "vehicle": ("Vehicle Info", 150),
            "service": ("Service Requested", 120), "date": ("Scheduled Date", 100),
            "time": ("Time Slot", 90), "created": ("Logged Timestamp", 140)
        }
        for col, (text, width) in headings.items():
            self.bookings_grid.heading(col, text=text, anchor="w")
            self.bookings_grid.column(col, width=width, anchor="w")
            
        # Scrollbars
        scroll_y = ttk.Scrollbar(self.bookings_tab, orient="vertical", command=self.bookings_grid.yview)
        scroll_x = ttk.Scrollbar(self.bookings_tab, orient="horizontal", command=self.bookings_grid.xview)
        self.bookings_grid.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self.bookings_grid.pack(fill="both", expand=True)

    def setup_users_view(self):
        # Treeview grid for users
        columns = ("id", "name", "email", "created")
        self.users_grid = ttk.Treeview(self.users_tab, columns=columns, show="headings")
        
        headings = {
            "id": ("User ID", 60), "name": ("Full Name", 200),
            "email": ("Registered Email", 250), "created": ("Account Creation Date", 200)
        }
        for col, (text, width) in headings.items():
            self.users_grid.heading(col, text=text, anchor="w")
            self.users_grid.column(col, width=width, anchor="w")
            
        scroll_y = ttk.Scrollbar(self.users_tab, orient="vertical", command=self.users_grid.yview)
        self.users_grid.configure(yscrollcommand=scroll_y.set)
        
        scroll_y.pack(side="right", fill="y")
        self.users_grid.pack(fill="both", expand=True)

    def fetch_all_data(self):
        conn = self.get_db_connection()
        if not conn:
            return
            
        try:
            cursor = conn.cursor()
            
            # Clear old grid rows
            for item in self.bookings_grid.get_children(): self.bookings_grid.delete(item)
            for item in self.users_grid.get_children(): self.users_grid.delete(item)
            
            # 1. Load Bookings
            cursor.execute("SELECT id, fullName, email, phone, vehicle, serviceType, preferredDate, preferredTime, created_at FROM bookings ORDER BY preferredDate DESC")
            for row in cursor.fetchall():
                formatted_row = list(row)
                formatted_row[6] = row[6].strftime('%Y-%m-%d') if row[6] else ''
                formatted_row[8] = row[8].strftime('%Y-%m-%d %H:%M:%S') if row[8] else ''
                self.bookings_grid.insert("", "end", values=formatted_row)
                
            # 2. Load Users
            cursor.execute("SELECT id, fullName, email, created_at FROM users ORDER BY created_at DESC")
            for row in cursor.fetchall():
                formatted_row = list(row)
                formatted_row[3] = row[3].strftime('%Y-%m-%d %H:%M:%S') if row[3] else ''
                self.users_grid.insert("", "end", values=formatted_row)
                
        except Error as e:
            messagebox.showerror("Database Query Error", f"Failed fetching tracking rows:\n{e}")
        finally:
            cursor.close()
            conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = AdminDashboard(root)
    root.mainloop()