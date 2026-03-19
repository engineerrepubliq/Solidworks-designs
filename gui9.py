import customtkinter as ctk
import random
from tkinter import messagebox
from PIL import Image
import os
from datetime import datetime
import serial
import serial.tools.list_ports
from time import sleep

# Set up the main application
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

class ChickenShopApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("C20141416F FORTUNATE TETE")
        self.root.geometry("1200x800")
        
        # Arduino connection
        self.arduino = None
        self.setup_arduino_connection()

        # Admin credentials
        self.admin_credentials = {"username": "fochu", "password": "cfet102"}
        self.is_admin = False
        self.current_order_number = 1  # Starting order number
        
        # Initialize detailed stock data
        self.stock = {
            "1/4 Chicken": {"total": 100, "used": 0, "remaining": 100},
            "Chicken Pieces": {
                "total": 200, 
                "used": 0, 
                "remaining": 200,
                "types": {
                    "Thigh": {"total": 50, "used": 0, "remaining": 50},
                    "Wing": {"total": 50, "used": 0, "remaining": 50},
                    "Breast": {"total": 50, "used": 0, "remaining": 50},
                    "Ribs": {"total": 50, "used": 0, "remaining": 50}
                }
            },
            "Plain Chips": {"total": 150, "used": 0, "remaining": 150},
            "Extra Chips": {"total": 150, "used": 0, "remaining": 150},
            "Bucket": {"total": 50, "used": 0, "remaining": 50}
        }
        
        # Sales history
        self.sales_history = []
        
        # Load images
        self.images = {
            "quarter_chicken": self.load_ctk_image("Quarter_chicken.png", (200, 200)),
            "chicken_pieces": self.load_ctk_image("2 chicken_pieces.jpg", (200, 200)),
            "plain_chips": self.load_ctk_image("Plain_chips.png", (200, 200)),
            "extra_chips": self.load_ctk_image("Extra_chips.png", (200, 200)),
            "bucket": self.load_ctk_image("Bucket.png", (200, 200))
        }
        
        self.cart = []
        self.create_main_interface()
    
    def load_ctk_image(self, filename, size):
        """Helper function to load and resize images as CTkImage"""
        try:
            img_path = os.path.join(os.path.dirname(__file__), filename)
            if os.path.exists(img_path):
                image = Image.open(img_path)
                return ctk.CTkImage(image, size=size)
            else:
                image = Image.new('RGB', size, color='gray')
                return ctk.CTkImage(image, size=size)
        except Exception as e:
            print(f"Error loading image {filename}: {e}")
            image = Image.new('RGB', size, color='gray')
            return ctk.CTkImage(image, size=size)
    
    def create_main_interface(self):
        # Create header frame
        header_frame = ctk.CTkFrame(self.root, height=60, corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        
        # Dark mode toggle button
        self.dark_mode_btn = ctk.CTkButton(
            header_frame,
            text="☀️" if ctk.get_appearance_mode() == "Dark" else "🌙",
            width=50,
            height=50,
            command=self.toggle_dark_mode,
            fg_color="transparent",
            hover=False,
            font=("Arial", 20)
        )
        self.dark_mode_btn.pack(side="left", padx=20)
        
        # Title label in header
        title_label = ctk.CTkLabel(
            header_frame, 
            text="Chicken Shop Order System",
            font=("Arial", 20, "bold")
        )
        title_label.pack(side="left", padx=10)
        
        # Admin button
        admin_btn = ctk.CTkButton(
            header_frame,
            text="Admin",
            command=self.open_admin_login,
            fg_color="orange",
            height=40,
            font=("Arial", 14)
        )
        admin_btn.pack(side="right", padx=20)
        
        # Fullscreen toggle button
        fullscreen_btn = ctk.CTkButton(
            header_frame,
            text="⛶",
            width=50,
            height=50,
            command=self.toggle_fullscreen,
            fg_color="transparent",
            hover=False,
            font=("Arial", 20)
        )
        fullscreen_btn.pack(side="right", padx=10)
        
        # Create main container
        self.main_container = ctk.CTkFrame(self.root, corner_radius=0)
        self.main_container.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Create tab view
        self.tabview = ctk.CTkTabview(self.main_container, corner_radius=0)
        self.tabview.pack(fill="both", expand=True)
        
        # Add tabs
        self.tabview.add("Menu")
        self.tabview.add("Cart")
        self.tabview.add("Checkout")
        
        # Configure tab sizes
        for tab in ["Menu", "Cart", "Checkout"]:
            self.tabview.tab(tab).grid_rowconfigure(0, weight=1)
            self.tabview.tab(tab).grid_columnconfigure(0, weight=1)
        
        # Create menu tab
        self.create_menu_tab()
        
        # Create cart tab
        self.create_cart_tab()
        
        # Create checkout tab
        self.create_checkout_tab()
        
        # Status bar at bottom
        self.status_bar = ctk.CTkLabel(
            self.main_container, 
            text=f"Items in cart: {len(self.cart)}", 
            anchor="w",
            font=("Arial", 14)
        )
        self.status_bar.pack(fill="x", pady=(0, 5), padx=10)
    
    def open_admin_login(self):
        # Create admin login popup
        self.admin_popup = ctk.CTkToplevel(self.root)
        self.admin_popup.title("Admin Login")
        self.admin_popup.geometry("400x300")
        self.admin_popup.grab_set()
        
        # Login form
        login_frame = ctk.CTkFrame(self.admin_popup)
        login_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Title
        title_label = ctk.CTkLabel(
            login_frame, 
            text="Admin Login",
            font=("Arial", 20, "bold")
        )
        title_label.pack(pady=20)
        
        # Username
        username_label = ctk.CTkLabel(login_frame, text="Username:")
        username_label.pack()
        self.username_entry = ctk.CTkEntry(login_frame)
        self.username_entry.pack(pady=5)
        
        # Password
        password_label = ctk.CTkLabel(login_frame, text="Password:")
        password_label.pack()
        self.password_entry = ctk.CTkEntry(login_frame, show="*")
        self.password_entry.pack(pady=5)
        
        # Login button
        login_btn = ctk.CTkButton(
            login_frame,
            text="Login",
            command=self.admin_login,
            fg_color="green",
            height=40,
            font=("Arial", 16)
        )
        login_btn.pack(pady=20)
    
    def admin_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if (username == self.admin_credentials["username"] and 
            password == self.admin_credentials["password"]):
            self.is_admin = True
            self.admin_popup.destroy()
            self.show_admin_panel()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")
    
    def show_admin_panel(self):
        # Create admin panel popup
        self.admin_panel = ctk.CTkToplevel(self.root)
        self.admin_panel.title("Admin Panel")
        self.admin_panel.geometry("1100x750")
        self.admin_panel.grab_set()
        
        # Create tabs
        admin_tabview = ctk.CTkTabview(self.admin_panel)
        admin_tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Add tabs
        admin_tabview.add("Sales History")
        admin_tabview.add("Stock Management")
        
        # Back button frame
        back_frame = ctk.CTkFrame(self.admin_panel)
        back_frame.pack(fill="x", padx=10, pady=5)
        
        # Back button
        back_btn = ctk.CTkButton(
            back_frame,
            text="← Back to Main",
            command=self.admin_panel.destroy,
            height=40,
            font=("Arial", 14),
            fg_color="gray"
        )
        back_btn.pack(side="left", padx=5)
        
        # Sales History Tab
        sales_frame = ctk.CTkScrollableFrame(admin_tabview.tab("Sales History"))
        sales_frame.pack(fill="both", expand=True)
        
        # Sales history title
        sales_title = ctk.CTkLabel(
            sales_frame, 
            text="Sales History",
            font=("Arial", 20, "bold")
        )
        sales_title.pack(pady=10)
        
        # Display sales history
        if not self.sales_history:
            empty_label = ctk.CTkLabel(sales_frame, text="No sales recorded yet")
            empty_label.pack(pady=20)
        else:
            # Header frame
            header_frame = ctk.CTkFrame(sales_frame)
            header_frame.pack(fill="x", pady=5, padx=5)
            
            ctk.CTkLabel(header_frame, text="Order #", font=("Arial", 14, "bold")).pack(side="left", padx=5, expand=True)
            ctk.CTkLabel(header_frame, text="Date/Time", font=("Arial", 14, "bold")).pack(side="left", padx=5, expand=True)
            ctk.CTkLabel(header_frame, text="Item", font=("Arial", 14, "bold")).pack(side="left", padx=5, expand=True)
            ctk.CTkLabel(header_frame, text="Price", font=("Arial", 14, "bold")).pack(side="left", padx=5, expand=True)
            
            for sale in self.sales_history:
                sale_frame = ctk.CTkFrame(sales_frame)
                sale_frame.pack(fill="x", pady=2, padx=5)
                
                ctk.CTkLabel(sale_frame, text=str(sale['order_number'])).pack(side="left", padx=5, expand=True)
                ctk.CTkLabel(sale_frame, text=sale['timestamp']).pack(side="left", padx=5, expand=True)
                ctk.CTkLabel(sale_frame, text=sale['item']).pack(side="left", padx=5, expand=True)
                ctk.CTkLabel(sale_frame, text=f"${sale['price']:.2f}").pack(side="left", padx=5, expand=True)
        
        # Stock Management Tab
        stock_frame = ctk.CTkScrollableFrame(admin_tabview.tab("Stock Management"))
        stock_frame.pack(fill="both", expand=True)
        
        # Stock title
        stock_title = ctk.CTkLabel(
            stock_frame, 
            text="Current Stock Levels",
            font=("Arial", 20, "bold")
        )
        stock_title.pack(pady=10)
        
        # Stock table headers
        headers_frame = ctk.CTkFrame(stock_frame)
        headers_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(headers_frame, text="Item", font=("Arial", 14, "bold")).pack(side="left", padx=5, expand=True)
        ctk.CTkLabel(headers_frame, text="Total", font=("Arial", 14, "bold")).pack(side="left", padx=5, expand=True)
        ctk.CTkLabel(headers_frame, text="Used", font=("Arial", 14, "bold")).pack(side="left", padx=5, expand=True)
        ctk.CTkLabel(headers_frame, text="Remaining", font=("Arial", 14, "bold")).pack(side="left", padx=5, expand=True)
        
        # Display stock levels
        for item, data in self.stock.items():
            if "types" in data:  # Chicken Pieces have subtypes
                # Main item
                item_frame = ctk.CTkFrame(stock_frame)
                item_frame.pack(fill="x", pady=2)
                
                ctk.CTkLabel(item_frame, text=item, font=("Arial", 12, "bold")).pack(side="left", padx=5, expand=True)
                ctk.CTkLabel(item_frame, text=str(data["total"])).pack(side="left", padx=5, expand=True)
                ctk.CTkLabel(item_frame, text=str(data["used"])).pack(side="left", padx=5, expand=True)
                ctk.CTkLabel(item_frame, text=str(data["remaining"])).pack(side="left", padx=5, expand=True)
                
                # Subtypes
                for subtype, subdata in data["types"].items():
                    sub_frame = ctk.CTkFrame(stock_frame)
                    sub_frame.pack(fill="x", pady=1, padx=20)
                    
                    ctk.CTkLabel(sub_frame, text=f"  - {subtype}").pack(side="left", padx=5, expand=True)
                    ctk.CTkLabel(sub_frame, text=str(subdata["total"])).pack(side="left", padx=5, expand=True)
                    ctk.CTkLabel(sub_frame, text=str(subdata["used"])).pack(side="left", padx=5, expand=True)
                    ctk.CTkLabel(sub_frame, text=str(subdata["remaining"])).pack(side="left", padx=5, expand=True)
            else:
                item_frame = ctk.CTkFrame(stock_frame)
                item_frame.pack(fill="x", pady=2)
                
                ctk.CTkLabel(item_frame, text=item).pack(side="left", padx=5, expand=True)
                ctk.CTkLabel(item_frame, text=str(data["total"])).pack(side="left", padx=5, expand=True)
                ctk.CTkLabel(item_frame, text=str(data["used"])).pack(side="left", padx=5, expand=True)
                ctk.CTkLabel(item_frame, text=str(data["remaining"])).pack(side="left", padx=5, expand=True)
        
        # Restock button
        restock_btn = ctk.CTkButton(
            stock_frame,
            text="Restock All Items",
            command=self.restock_all,
            fg_color="green",
            height=40,
            font=("Arial", 16)
        )
        restock_btn.pack(pady=20, fill="x")
    
    def restock_all(self):
        for item, data in self.stock.items():
            if "types" in data:  # Chicken Pieces with subtypes
                data["used"] = 0
                data["remaining"] = data["total"]
                for subtype in data["types"].values():
                    subtype["used"] = 0
                    subtype["remaining"] = subtype["total"]
            else:
                data["used"] = 0
                data["remaining"] = data["total"]
        
        messagebox.showinfo("Restocked", "All items have been restocked to full capacity")
        self.admin_panel.destroy()
        self.show_admin_panel()
    
    def toggle_fullscreen(self):
        self.root.attributes('-fullscreen', not self.root.attributes('-fullscreen'))
    
    def toggle_dark_mode(self):
        current_mode = ctk.get_appearance_mode()
        new_mode = "Light" if current_mode == "Dark" else "Dark"
        ctk.set_appearance_mode(new_mode)
        self.dark_mode_btn.configure(text="🌙" if new_mode == "Dark" else "☀️")
    
    def create_menu_tab(self):
        # Frame for menu items
        menu_frame = ctk.CTkScrollableFrame(self.tabview.tab("Menu"), corner_radius=0)
        menu_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Configure grid layout
        menu_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="columns")
        menu_frame.grid_rowconfigure((0, 1, 2), weight=1)
        
        # Title
        title_label = ctk.CTkLabel(
            menu_frame, 
            text="Chicken Shop Menu", 
            font=("Arial", 28, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=4, pady=20, sticky="n")
        
        # Menu items in a responsive grid
        menu_items = [
            {
                "title": "1/4 Chicken",
                "price": "$3.50",
                "desc": "Quarter chicken with your choice of side",
                "image": self.images["quarter_chicken"],
                "command": lambda: self.add_to_cart("1/4 Chicken", 3.5),
                "stock_key": "1/4 Chicken"
            },
            {
                "title": "2 Chicken Pieces",
                "price": "$2.50",
                "desc": "Two pieces of chicken (select your preferred cuts)",
                "image": self.images["chicken_pieces"],
                "command": lambda: self.open_pieces_selection(2),
                "stock_key": "Chicken Pieces"
            },
            {
                "title": "1 Chicken Piece",
                "price": "$1.00",
                "desc": "Single piece of chicken (select your preferred cut)",
                "image": self.images["chicken_pieces"],
                "command": lambda: self.open_pieces_selection(1),
                "stock_key": "Chicken Pieces"
            },
            {
                "title": "Plain Chips",
                "price": "$1.20",
                "desc": "Classic fried potato chips",
                "image": self.images["plain_chips"],
                "command": lambda: self.add_to_cart("Plain Chips", 1.20),
                "stock_key": "Plain Chips"
            },
            {
                "title": "Extra Chips",
                "price": "$0.75",
                "desc": "Large portion of our famous chips",
                "image": self.images["extra_chips"],
                "command": lambda: self.add_to_cart("Extra Chips", 0.750),
                "stock_key": "Extra Chips"
            },
            {
                "title": "Bucket",
                "price": "$11.00",
                "desc": "Family bucket with your choice of pieces",
                "image": self.images["bucket"],
                "command": self.open_bucket_options,
                "stock_key": "Bucket"
            }
        ]
        
        # Dynamically create menu items based on screen size
        for i, item in enumerate(menu_items):
            row = (i // 4) + 1  # 4 columns
            col = i % 4
            self.create_menu_item(menu_frame, item, row, col)
        
        # View cart button
        view_cart_btn = ctk.CTkButton(
            menu_frame,
            text="View Cart",
            command=lambda: self.tabview.set("Cart"),
            fg_color="green",
            height=50,
            font=("Arial", 16)
        )
        view_cart_btn.grid(
            row=(len(menu_items) // 4 + 2), 
            column=0, 
            columnspan=4, 
            pady=20, 
            padx=20, 
            sticky="nsew"
        )
    
    # ... (keep all previous code until the create_menu_item method)

    def create_menu_item(self, parent, item, row, col):
        """Helper function to create consistent menu items with images"""
        stock_info = self.stock[item["stock_key"]]
        
        # Calculate available stock display text
        if "types" in stock_info:  # Chicken Pieces with subtypes
            remaining = stock_info["remaining"]
            used = stock_info["used"]
            total = stock_info["total"]
            stock_text = f"Available: ({total} - {used}) = {remaining}"
        else:
            remaining = stock_info["remaining"]
            used = stock_info["used"]
            total = stock_info["total"]
            stock_text = f"Available: ({total} - {used}) = {remaining}"

        item_frame = ctk.CTkFrame(parent, height=300)
        item_frame.grid(
            row=row, 
            column=col, 
            padx=15, 
            pady=15, 
            sticky="nsew"
        )

        # Configure grid weights
        item_frame.grid_rowconfigure((0, 1, 2, 3, 4), weight=1)
        item_frame.grid_columnconfigure(0, weight=1)

        # Image - larger and centered
        image_label = ctk.CTkLabel(
            item_frame, 
            image=item["image"], 
            text="",
            corner_radius=10
        )
        image_label.grid(row=0, column=0, pady=(10, 5), sticky="nsew")

        # Title frame
        title_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        title_frame.grid(row=1, column=0, sticky="nsew")

        # Title and price
        title_label = ctk.CTkLabel(
            title_frame, 
            text=item["title"], 
            font=("Arial", 16, "bold"), 
            anchor="w"
        )
        title_label.pack(side="left", padx=5)

        price_label = ctk.CTkLabel(
            title_frame, 
            text=item["price"], 
            font=("Arial", 16), 
            anchor="e"
        )
        price_label.pack(side="right", padx=5)

        # Description - with wrapping
        desc_label = ctk.CTkLabel(
            item_frame, 
            text=item["desc"], 
            anchor="w", 
            wraplength=250,
            justify="left"
        )
        desc_label.grid(row=2, column=0, pady=(0, 10), sticky="nsew")

        # Stock indicator - now shows the calculation
        stock_label = ctk.CTkLabel(
            item_frame,
            text=stock_text,
            font=("Arial", 12),
            text_color="green" if remaining > 0 else "red"
        )
        stock_label.grid(row=3, column=0, pady=(0, 5))

        # Add to cart button - full width
        add_btn = ctk.CTkButton(
            item_frame,
            text="Add to Cart" if remaining > 0 else "Out of Stock",
            command=item["command"] if remaining > 0 else None,
            height=40,
            font=("Arial", 14),
            state="normal" if remaining > 0 else "disabled"
        )
        add_btn.grid(row=4, column=0, pady=(0, 10), padx=10, sticky="nsew")

# ... (keep the rest of the code the same)
    
    def open_pieces_selection(self, quantity):
        # Check stock first
        if self.stock["Chicken Pieces"]["remaining"] < quantity:
            messagebox.showwarning("Out of Stock", "Not enough chicken pieces available")
            return
            
        # Create popup window for piece selection
        popup = ctk.CTkToplevel(self.root)
        popup.title(f"Select {quantity} Chicken Piece(s)")
        popup.geometry("500x400")
        popup.grab_set()  # Make it modal
        
        label = ctk.CTkLabel(
            popup, 
            text=f"Select {quantity} piece(s):",
            font=("Arial", 16)
        )
        label.pack(pady=20)
        
        # Piece type selection
        piece_types = []
        types = ["Thigh", "Wing", "Breast", "Ribs"]
        
        for i in range(quantity):
            frame = ctk.CTkFrame(popup)
            frame.pack(pady=10, padx=20, fill="x")
            
            label = ctk.CTkLabel(frame, text=f"Piece {i+1}:", font=("Arial", 14))
            label.pack(side="left", padx=10)
            
            combo = ctk.CTkComboBox(
                frame, 
                values=types,
                font=("Arial", 14),
                dropdown_font=("Arial", 14),
                width=150
            )
            combo.pack(side="left", padx=10)
            combo.set(types[0])  # default to first option
            piece_types.append(combo)
        
        # Add to cart button
        def add_selected_pieces():
            pieces = [combo.get() for combo in piece_types]
            description = f"{quantity} Chicken Pieces (" + ", ".join(pieces) + ")"
            price = 3.00 * quantity  # $3 per piece
            
            # Update stock
            self.stock["Chicken Pieces"]["used"] += quantity
            self.stock["Chicken Pieces"]["remaining"] -= quantity
            
            # Update individual piece counts
            for piece in pieces:
                self.stock["Chicken Pieces"]["types"][piece]["used"] += 1
                self.stock["Chicken Pieces"]["types"][piece]["remaining"] -= 1
            
            self.add_to_cart(description, price)
            popup.destroy()
        
        add_btn = ctk.CTkButton(
            popup,
            text="Add to Cart",
            command=add_selected_pieces,
            fg_color="green",
            height=40,
            font=("Arial", 16)
        )
        add_btn.pack(pady=20, padx=20)
    
    def open_bucket_options(self):
        # Check stock first
        if self.stock["Bucket"]["remaining"] <= 0:
            messagebox.showwarning("Out of Stock", "Buckets are currently unavailable")
            return
            
        # Create popup window for bucket options
        popup = ctk.CTkToplevel(self.root)
        popup.title("Bucket Options")
        popup.geometry("500x400")
        popup.grab_set()  # Make it modal
        
        label = ctk.CTkLabel(
            popup, 
            text="Bucket Options ($15.00):",
            font=("Arial", 16)
        )
        label.pack(pady=20)
        
        # Button style
        btn_style = {
            "height": 50,
            "font": ("Arial", 16),
            "fg_color": "green"
        }
        
        # Random pieces button
        random_btn = ctk.CTkButton(
            popup,
            text="Random Pieces",
            command=lambda: [self.process_bucket_order("Bucket (Random Pieces)"), popup.destroy()],
            **btn_style
        )
        random_btn.pack(pady=10, padx=50, fill="x")
        
        # Wings only button
        wings_btn = ctk.CTkButton(
            popup,
            text="Wings Only",
            command=lambda: [self.process_bucket_order("Bucket (Wings Only)"), popup.destroy()],
            **btn_style
        )
        wings_btn.pack(pady=10, padx=50, fill="x")
        
        # Thigh only button
        thigh_btn = ctk.CTkButton(
            popup,
            text="Thigh Only",
            command=lambda: [self.process_bucket_order("Bucket (Thigh Only)"), popup.destroy()],
            **btn_style
        )
        thigh_btn.pack(pady=10, padx=50, fill="x")
    
    def process_bucket_order(self, description):
        # Update stock
        self.stock["Bucket"]["used"] += 1
        self.stock["Bucket"]["remaining"] -= 1
        
        # Add to cart
        self.add_to_cart(description, 6.00)
    
    def create_cart_tab(self):
        # Frame for cart items
        self.cart_frame = ctk.CTkScrollableFrame(self.tabview.tab("Cart"), corner_radius=0)
        self.cart_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Title
        cart_title = ctk.CTkLabel(
            self.cart_frame, 
            text="Your Cart", 
            font=("Arial", 28, "bold")
        )
        cart_title.pack(pady=20)
        
        # Container for cart items
        self.cart_items_container = ctk.CTkFrame(self.cart_frame, fg_color="transparent")
        self.cart_items_container.pack(fill="both", expand=True, padx=20)
        
        # Checkout button
        checkout_btn = ctk.CTkButton(
            self.cart_frame,
            text="Proceed to Checkout",
            command=lambda: [self.update_checkout_tab(), self.tabview.set("Checkout")],
            fg_color="green",
            height=50,
            font=("Arial", 16)
        )
        checkout_btn.pack(pady=20, padx=20, fill="x")
        
        # Back to menu button
        back_btn = ctk.CTkButton(
            self.cart_frame,
            text="Back to Menu",
            command=lambda: self.tabview.set("Menu"),
            height=40,
            font=("Arial", 14)
        )
        back_btn.pack(pady=5, padx=20, fill="x")
    
    def create_checkout_tab(self):
        # Frame for checkout
        self.checkout_frame = ctk.CTkScrollableFrame(self.tabview.tab("Checkout"), corner_radius=0)
        self.checkout_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Title
        checkout_title = ctk.CTkLabel(
            self.checkout_frame, 
            text="Checkout", 
            font=("Arial", 28, "bold")
        )
        checkout_title.pack(pady=20)
        
        # Receipt display
        self.receipt_text = ctk.CTkTextbox(
            self.checkout_frame, 
            font=("Courier", 16),
            wrap="word",
            padx=20,
            pady=20
        )
        self.receipt_text.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Buttons frame
        buttons_frame = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        buttons_frame.pack(pady=20, padx=20, fill="x")
        
        # Print button (simulated)
        print_btn = ctk.CTkButton(
            buttons_frame,
            text="Print Receipt",
            command=lambda: messagebox.showinfo("Print", "Receipt sent to printer!"),
            fg_color="blue",
            height=50,
            font=("Arial", 16)
        )
        print_btn.pack(side="left", padx=10, expand=True, fill="x")
        
        # New order button
        new_order_btn = ctk.CTkButton(
            buttons_frame,
            text="Start New Order",
            command=self.start_new_order,
            fg_color="green",
            height=50,
            font=("Arial", 16)
        )
        new_order_btn.pack(side="left", padx=10, expand=True, fill="x")
    
    def add_to_cart(self, item, price):
        # Record sale with timestamp and order number
        self.sales_history.append({
            "order_number": self.current_order_number,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "item": item,
            "price": price
        })
        
        self.cart.append({"item": item, "price": price})
        self.update_cart_display()
        messagebox.showinfo("Added to Cart", f"{item} added to your cart!")
    
    def update_cart_display(self):
        # Update status bar
        self.status_bar.configure(text=f"Items in cart: {len(self.cart)}")
        
        # Clear current cart display
        for widget in self.cart_items_container.winfo_children():
            widget.destroy()
        
        if not self.cart:
            empty_label = ctk.CTkLabel(
                self.cart_items_container, 
                text="Your cart is empty",
                font=("Arial", 16)
            )
            empty_label.pack(pady=50)
        else:
            total = 0
            for i, item in enumerate(self.cart, 1):
                item_frame = ctk.CTkFrame(self.cart_items_container)
                item_frame.pack(fill="x", pady=5)
                
                item_label = ctk.CTkLabel(
                    item_frame, 
                    text=f"{i}. {item['item']}",
                    font=("Arial", 14)
                )
                item_label.pack(side="left", padx=10)
                
                price_label = ctk.CTkLabel(
                    item_frame, 
                    text=f"${item['price']:.2f}",
                    font=("Arial", 14, "bold")
                )
                price_label.pack(side="right", padx=10)
                
                # Remove button
                remove_btn = ctk.CTkButton(
                    item_frame,
                    text="X",
                    width=30,
                    command=lambda idx=i-1: self.remove_from_cart(idx),
                    fg_color="red",
                    font=("Arial", 12, "bold")
                )
                remove_btn.pack(side="right", padx=5)
                
                total += item['price']
            
            # Total row
            total_frame = ctk.CTkFrame(self.cart_items_container, fg_color="gray20")
            total_frame.pack(fill="x", pady=10)
            
            total_label = ctk.CTkLabel(
                total_frame, 
                text="Total:", 
                font=("Arial", 16, "bold")
            )
            total_label.pack(side="left", padx=10)
            
            total_price_label = ctk.CTkLabel(
                total_frame, 
                text=f"${total:.2f}", 
                font=("Arial", 16, "bold")
            )
            total_price_label.pack(side="right", padx=10)
    
    def remove_from_cart(self, index):
        if 0 <= index < len(self.cart):
            removed_item = self.cart.pop(index)
            
            # Find and remove the corresponding sale record
            for i, sale in enumerate(self.sales_history):
                if (sale["item"] == removed_item["item"] and 
                    sale["price"] == removed_item["price"]):
                    self.sales_history.pop(i)
                    break
            
            # Update stock 
            if "1/4 Chicken" in removed_item["item"]:
                self.stock["1/4 Chicken"]["used"] -= 1
                self.stock["1/4 Chicken"]["remaining"] += 1
            elif "Chicken Pieces" in removed_item["item"]:
                # Count how many pieces were in this order
                quantity = 1
                if removed_item["item"].startswith("2"):
                    quantity = 2
                self.stock["Chicken Pieces"]["used"] -= quantity
                self.stock["Chicken Pieces"]["remaining"] += quantity
            elif "Plain Chips" in removed_item["item"]:
                self.stock["Plain Chips"]["used"] -= 1
                self.stock["Plain Chips"]["remaining"] += 1
            elif "Extra Chips" in removed_item["item"]:
                self.stock["Extra Chips"]["used"] -= 1
                self.stock["Extra Chips"]["remaining"] += 1
            elif "Bucket" in removed_item["item"]:
                self.stock["Bucket"]["used"] -= 1
                self.stock["Bucket"]["remaining"] += 1
            
            messagebox.showinfo("Removed", f"{removed_item['item']} removed from cart")
            self.update_cart_display()
    
    def setup_arduino_connection(self):
        """Initialize connection to Arduino"""
        try:
            # Try to automatically find Arduino
            arduino_ports = [
                p.device
                for p in serial.tools.list_ports.comports()
                if 'Arduino' in p.description or 'CH340' in p.description
            ]
            
            if not arduino_ports:
                print("Arduino not found - receipt printing disabled")
                return
                
            self.arduino = serial.Serial(arduino_ports[0], 9600, timeout=1)
            sleep(2)  # Wait for connection to establish
            print("Arduino connected successfully")
        except Exception as e:
            print(f"Error connecting to Arduino: {e}")
            self.arduino = None
    
    def send_to_arduino(self, text):
        """Send text to Arduino if connected"""
        if not self.arduino:
            messagebox.showwarning("Printer Offline", 
                                 "Arduino printer not connected - receipt not sent")
            return False
            
        try:
            # Convert text to bytes and send
            self.arduino.write(text.encode('utf-8'))
            sleep(0.1)  # Small delay between commands
            return True
        except Exception as e:
            print(f"Error sending to Arduino: {e}")
            return False

    def update_checkout_tab(self):
        # Generate receipt with order number
        receipt = f"=== CHICKEN SHOP RECEIPT ===\n"
        receipt += f"Order #: {self.current_order_number}\n"
        receipt += f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        total = 0
        for item in self.cart:
            receipt += f"{item['item']:.<40} ${item['price']:.2f}\n"
            total += item['price']
        
        receipt += f"\n{'TOTAL':.<40} ${total:.2f}\n"
        receipt += "\nMugare kure nemoto mudzoke zvakare!"
        
        # Update receipt text
        self.receipt_text.configure(state="normal")
        self.receipt_text.delete("1.0", "end")
        self.receipt_text.insert("1.0", receipt)
        self.receipt_text.configure(state="disabled")

         # Send to Arduino
        self.send_to_arduino(receipt)
                  
    def start_new_order(self):
        # Increment order number for next order
        self.current_order_number += 1
        
        self.cart.clear()
        self.update_cart_display()
        self.tabview.set("Menu")
        messagebox.showinfo("New Order", "New order started!")

    def run(self):
        self.root.mainloop()

# Run the application
if __name__ == "__main__":
    app = ChickenShopApp()
    app.run()
