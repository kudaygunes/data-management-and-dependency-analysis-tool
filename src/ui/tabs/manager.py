"""
UI Manager Module - Main GUI Coordinator

This module is the main UI manager that coordinates between different tabs.
It creates the notebook and manages tab switching.

NOTE: This is the main UI coordinator after modularization. All comments from
the original ui.py file have been preserved for documentation and clarity.
"""

import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox

# Import tab classes
from ui.tabs.home import HomeTab
from ui.tabs.create import CreateTab
from ui.tabs.update import UpdateTab
from ui.tabs.delete import DeleteTab

class UIManager:
    """
    Main UI manager that coordinates all tabs.
    
    This class creates the notebook and manages the tab containers.
    It also handles dynamic tab creation (item detail tabs, ingredients tabs).
    
    Attributes:
        app (ttk.Window): The root window object
        controller (Controller): Reference to the controller for handling actions
        notebook (ttk.Notebook): Tab container for organizing different sections
        home_tab (HomeTab): Reference to the Home tab instance
        create_tab (CreateTab): Reference to the Create tab instance
        update_tab (UpdateTab): Reference to the Update tab instance
        delete_tab (DeleteTab): Reference to the Delete tab instance
        labels (dict): Dictionary of display labels (kept for backward compatibility)
        combo_mod, combo_type, combo_name: Dropdown widgets (for backward compatibility)
        entry_name: Text field (for backward compatibility)
    """
    
    def __init__(self, app, controller):
        """
        Initialize the UI Manager.
        
        Args:
            app (ttk.Window): The tkinter window object created in main.py
            controller (Controller): The controller instance (can be None initially,
                                    will be set later from main.py)
        
        NOTE: The controller is set to None initially and connected later.
        This is done to avoid circular references during initialization.
        """
        self.app = app
        self.controller = controller
        # Notebook is the tab container - will hold all tabs (Home, Create, Update, Delete)
        self.notebook = None
        
        # Tab references
        self.home_tab = None
        self.create_tab = None
        self.update_tab = None
        self.delete_tab = None
        
        # Dictionary to store display labels (kept for backward compatibility)
        self.labels = {}

    def setup_ui(self):
        """
        Create and set up all GUI components.
        
        This is the main GUI initialization function. It creates:
        1. Notebook (tab container)
        2. Home Tab: Search for and view items
        3. Create Tab: Add new items to the database
        4. Update Tab: Modify existing items
        5. Delete Tab: Remove items from the database
        
        This function is called once during application startup from main.py.
        
        NOTE: All GUI components are created through tab classes. If you want to add new fields,
        tabs, or buttons, modify the appropriate tab class.
        
        WARNING: Do not call this function multiple times, as it will create
        duplicate components. It should only be called once at startup.
        
        Architecture:
        - Top level: ttk.Notebook (tab container)
        - Second level: Tab classes (HomeTab, CreateTab, etc.)
        - Third level and below: Various widgets (labels, buttons, text fields, etc.)
        """
        
        # ===== CREATE NOTEBOOK (TAB CONTAINER) =====
        # The Notebook is a container that holds multiple tabs
        # Users can switch between tabs by clicking on the tab labels
        self.notebook = ttk.Notebook(self.app)
        self.notebook.pack(fill=BOTH, expand=True, padx=0, pady=0)

        # ===== CREATE TABS =====
        # Initialize each tab with its own class
        self.home_tab = HomeTab(self.notebook, self.controller)
        self.create_tab = CreateTab(self.notebook, self.controller)
        self.update_tab = UpdateTab(self.notebook, self.controller)
        self.delete_tab = DeleteTab(self.notebook, self.controller)
        
        # Add tabs to notebook with appropriate labels and icons
        self.notebook.add(self.home_tab.get_frame(), text="🏠 Home", sticky=NSEW)
        self.notebook.add(self.create_tab.get_frame(), text="➕ Create", sticky=NSEW)
        self.notebook.add(self.update_tab.get_frame(), text="✏️ Update", sticky=NSEW)
        self.notebook.add(self.delete_tab.get_frame(), text="🗑️ Delete", sticky=NSEW)
        
        # ===== BACKWARD COMPATIBILITY =====
        # Expose home tab components for controller compatibility
        # This ensures existing controller code continues to work without modification
        self.labels = self.home_tab.labels
        self.combo_mod = self.home_tab.combo_mod
        self.combo_type = self.home_tab.combo_type
        self.combo_name = self.home_tab.combo_name
        self.entry_name = self.home_tab.entry_name

    def open_tab(self, item_name):
        """
        Open a new tab showing details for an item.
        
        This is called when user clicks on clickable fields like:
        - Crafting Station (to show where items are crafted)
        - Obtained From (to show where items come from)
        - Ingredients (individual ingredient items)
        
        Creates a new tab with:
        - Item name as tab title
        - All item properties displayed
        - Clickable links for related items (to enable navigation)
        - Close button to remove the tab
        - Scrollbar for long content
        
        Process:
        1. Check if a tab for this item already exists (don't create duplicates)
        2. If it exists, switch to that tab
        3. If it doesn't exist, create a new tab with the item's details
        4. Set up clickable fields to allow navigating to related items
        
        Args:
            item_name (str): The name of the item to display
        
        NOTE: Tabs remain open until the user closes them (with the X button).
        This allows users to compare multiple items.
        
        NOTE: The tab title is limited to the item name. Very long names might be truncated.
        
        NOTE: Recursive navigation is possible - clicking ingredients opens tabs for those items.
        If items reference each other in cycles, users could open infinite tabs,
        but this is acceptable behavior (users can just close tabs they don't need).
        
        BUG POTENTIAL: If an item name contains special characters or is very long,
        the tab display might be broken. Consider truncating or escaping the name.
        """
        # ===== CHECK FOR EXISTING TAB =====
        # Look for an already-open tab for this item (don't create duplicates)
        for tab_id in self.notebook.tabs():
            tab_text = self.notebook.tab(tab_id, "text")
            # Check if this tab is for the item we want to open
            if tab_text.endswith(f" {item_name}"):
                # Tab already exists, just switch to it
                self.notebook.select(tab_id)
                return

        # ===== FETCH ITEM DATA =====
        # Get the full item data from the database
        item = self.controller.db.get_item_by_name(item_name)
        if item:
            # ===== CREATE NEW TAB =====
            # Create a new frame for this tab
            tab = ttk.Frame(self.notebook)
            self.notebook.add(tab, text=f"📋 {item_name}", sticky=NSEW)

            # Inner frame for content with padding
            inner_frame = ttk.Frame(tab)
            inner_frame.pack(fill=BOTH, expand=True, padx=20, pady=20)

            # ===== TAB TITLE AND CLOSE BUTTON =====
            # Frame for the title and close button (on same line)
            title_frame = ttk.Frame(inner_frame)
            title_frame.pack(fill=X, pady=(0, 20))

            # Title label
            lbl_title = ttk.Label(title_frame, text=f"📋 {item_name}", font=("Segoe UI", 14, "bold"), foreground="orange")
            lbl_title.pack(side=LEFT)

            # Close button (X) - allows users to close the tab
            btn_close = ttk.Button(title_frame, text="✕", width=3, command=lambda: self.close_tab_by_name(tab))
            btn_close.pack(side=RIGHT)

            # ===== SCROLLABLE CONTENT AREA =====
            # Create a canvas with scrollbar for content that might be very long
            canvas = ttk.Canvas(inner_frame, highlightthickness=0)
            scrollbar = ttk.Scrollbar(inner_frame, orient=VERTICAL, command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas)

            # Configure scrolling when content changes size
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )

            # Add the scrollable frame to the canvas
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            # ===== DISPLAY ITEM PROPERTIES =====
            # For each property of the item, create a label and value display
            for field_name, field_value in item.items():
                # Skip the database ID field (it's not user-relevant)
                if field_name == "id":
                    continue

                # Property name (label)
                ttk.Label(scrollable_frame, text=field_name.capitalize(), font=("Segoe UI", 11, "bold"), foreground="orange").pack(anchor="w", pady=(10, 5))

                # Property value (display)
                lbl_value = ttk.Label(
                    scrollable_frame,
                    text=field_value if field_value else "—",
                    font=("Segoe UI", 10),
                    relief="flat",
                    padding=10,
                    wraplength=900,
                    justify=LEFT
                )
                lbl_value.pack(fill=X, pady=(0, 10))

                # ===== MAKE CERTAIN FIELDS CLICKABLE =====
                # Some fields can be clicked to navigate to related items
                if field_name in ["crafting_station", "obtained_from"]:
                    # These fields reference other items
                    if field_value:
                        lbl_value.config(cursor="hand2")
                        # Make it clickable
                        lbl_value.bind("<Button-1>", lambda e, val=field_value: self.open_tab(val))
                elif field_name == "ingredients" and field_value:
                    # Ingredients are displayed as a list, make them clickable
                    lbl_value.config(cursor="hand2")
                    lbl_value.bind("<Button-1>", lambda e, val=field_value: self.open_ingredients_tab(val))

            # Pack the canvas and scrollbar
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

    def open_ingredients_tab(self, ingredients_text):
        """
        Open a tab displaying a list of ingredients as clickable items.
        
        When user clicks on the Ingredients field, this creates a tab with
        a list of each ingredient as a separate clickable button.
        
        Process:
        1. Parse the ingredients string (comma-separated list)
        2. Create a new tab with buttons for each ingredient
        3. When user clicks an ingredient button, open that item's details
        
        Args:
            ingredients_text (str): Comma-separated list of ingredients.
                                   Example: "Iron Ore x5, Wood x3, Stone x2"
        
        NOTE: The ingredient quantities (e.g., "x5") are shown in the button
        but only the item name is used for navigation.
        
        NOTE: This tab doesn't close automatically - user must close it with
        the X button. This allows comparing ingredients with other items.
        
        BUG POTENTIAL: If an ingredient contains a comma in its name, the parsing
        will break. For now, we assume ingredients don't have commas in their names.
        """
        if not ingredients_text:
            return

        # ===== PARSE INGREDIENTS =====
        # Split the comma-separated list into individual ingredients
        ingredients_list = [item.strip() for item in ingredients_text.split(",")]

        # ===== CREATE NEW TAB =====
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="🧩 Ingredients", sticky=NSEW)

        # Inner frame with padding
        inner_frame = ttk.Frame(tab)
        inner_frame.pack(fill=BOTH, expand=True, padx=20, pady=20)

        # ===== TAB TITLE AND CLOSE BUTTON =====
        title_frame = ttk.Frame(inner_frame)
        title_frame.pack(fill=X, pady=(0, 20))

        # Title
        lbl_title = ttk.Label(title_frame, text="🧩 Ingredients", font=("Segoe UI", 14, "bold"), foreground="orange")
        lbl_title.pack(side=LEFT)

        # Close button
        btn_close = ttk.Button(title_frame, text="✕", width=3, command=lambda: self.close_tab_by_name(tab))
        btn_close.pack(side=RIGHT)

        # ===== INGREDIENTS LIST SECTION =====
        list_section = ttk.Frame(inner_frame)
        list_section.pack(fill=BOTH, expand=True, pady=10)

        # Section title
        ttk.Label(list_section, text="Available Ingredients:", font=("Segoe UI", 11, "bold"), foreground="orange").pack(anchor="w", pady=(0, 10))

        # ===== SCROLLABLE INGREDIENTS LIST =====
        canvas = ttk.Canvas(list_section, highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_section, orient=VERTICAL, command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        # Configure scrolling
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # ===== CREATE INGREDIENT BUTTONS =====
        # For each ingredient, create a clickable button
        for ingredient in ingredients_list:
            # Extract just the item name (without quantity like "x5")
            item_name_only = ingredient.split(" x ")[0].strip()

            # Frame for the button
            btn_frame = ttk.Frame(scrollable_frame)
            btn_frame.pack(fill=X, pady=5)

            # Clickable button for this ingredient
            btn = ttk.Button(
                btn_frame,
                text=f"📌 {item_name_only}",
                # When clicked, open this ingredient item's details tab
                command=lambda ing=item_name_only: self.open_tab(ing),
                width=50
            )
            btn.pack(fill=X)

        # Pack the canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def close_tab_by_name(self, tab):
        """
        Close a tab.
        
        This is called when user clicks the X button on a tab.
        Removes the tab from the notebook (tab container).
        
        Args:
            tab (ttk.Frame): The tab frame to close
        """
        self.notebook.forget(tab)

    def show_error(self, message):
        """
        Show an error message to the user.
        
        This displays a popup dialog with an error message.
        
        Args:
            message (str): The error message to display
        
        NOTE: The messagebox icon shows "❌ Error" for visual clarity.
        """
        messagebox.showinfo("❌ Error", message)