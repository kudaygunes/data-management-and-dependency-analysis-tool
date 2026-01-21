"""
UI Manager Module - Graphical User Interface Creation and Management

This module handles:
- Creating all GUI components (windows, buttons, text fields, tabs, etc.)
- Responding to user interactions (button clicks, text entries, etc.)
- Displaying data to the user
- Managing multiple tabs for browsing and editing items

Key Concepts:
- tkinter: Python library for creating desktop GUIs
- ttkbootstrap: Modern-themed version of tkinter with better-looking components
- Tabs: The interface is organized into tabs (Home, Create, Update, Delete)
- Event Binding: When users interact with GUI elements, functions are called to handle those interactions

Architecture:
- UIManager is the main class that creates and manages all GUI elements
- When a user interacts with the GUI, UIManager calls methods in the Controller
- The Controller processes the action and calls UIManager to update the display

NOTE: This file handles ONLY the presentation layer. Business logic is in controller.py.
When you want to change how data is displayed, modify this file.

NOTE: When adding new fields to items, remember to add them to the GUI forms in setup_ui().
"""

import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import os
import pandas as pd

class UIManager:
    """
    Manages all GUI components and user interface interactions.
    
    This class is responsible for:
    - Creating the window and all GUI elements
    - Handling user input from buttons, text fields, and dropdowns
    - Displaying data in labels and text fields
    - Managing multiple tabs
    
    Attributes:
        app (ttk.Window): The root window object
        controller (Controller): Reference to the controller for handling actions
        notebook (ttk.Notebook): Tab container for organizing different sections
        combo_mod, combo_type, combo_name: Dropdown widgets for filtering items
        entry_name: Text field for manual item name entry
        labels (dict): Dictionary of display labels for showing item information
        entries (dict): Dictionary of text fields in the Create tab
        update_entries (dict): Dictionary of text fields in the Update tab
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
        # Dropdown menus for the Home tab
        self.combo_mod = None
        self.combo_type = None
        self.combo_name = None
        # Text entry field for manual search
        self.entry_name = None
        # Dictionary to store display labels (for showing item details)
        self.labels = {}

    def setup_ui(self):
        """
        Create and set up all GUI components.
        
        This is the main GUI initialization function. It creates:
        1. Home Tab: Search for and view items
        2. Create Tab: Add new items to the database
        3. Update Tab: Modify existing items
        4. Delete Tab: Remove items from the database
        
        This function is called once during application startup from main.py.
        
        NOTE: All GUI components are created here. If you want to add new fields,
        tabs, or buttons, modify this function.
        
        WARNING: Do not call this function multiple times, as it will create
        duplicate components. It should only be called once at startup.
        
        Architecture:
        - Top level: ttk.Notebook (tab container)
        - Second level: ttk.Frame (one per tab)
        - Third level and below: Various widgets (labels, buttons, text fields, etc.)
        """
        
        # ===== CREATE NOTEBOOK (TAB CONTAINER) =====
        # The Notebook is a container that holds multiple tabs
        # Users can switch between tabs by clicking on the tab labels
        self.notebook = ttk.Notebook(self.app)
        self.notebook.pack(fill=BOTH, expand=True, padx=0, pady=0)

        # ===== HOME TAB - Search and Browse Items =====
        # This tab allows users to search for items and view their details
        main_frame = ttk.Frame(self.notebook)
        self.notebook.add(main_frame, text="🏠 Home", sticky=NSEW)

        # Main content frame with padding (margins around content)
        # BOTH means expand in both X and Y directions
        # padx/pady are horizontal/vertical padding
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=BOTH, expand=True, padx=20, pady=20)

        # ===== SEARCH SECTION =====
        # This section contains the search controls and filters
        search_section = ttk.Frame(content_frame)
        search_section.pack(fill=X, pady=(0, 20))

        # Search title - provides visual hierarchy
        ttk.Label(search_section, text="🔍 Search Item", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=0, pady=(0, 10))

        # ===== DROPDOWN FILTER SECTION =====
        # Users can filter items by Mod → Type → Item Name (cascading dropdowns)
        dropdown_frame = ttk.Frame(search_section)
        dropdown_frame.pack(fill=X, pady=(10, 10))

        # MOD DROPDOWN
        # Step 1 in filtering: Users select which mod they want to search in
        lbl_mod_dropdown = ttk.Label(dropdown_frame, text="Mod", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_mod_dropdown.grid(row=0, column=0, padx=5, sticky="w")
        # state="readonly" means users can only select from predefined values, not type custom text
        self.combo_mod = ttk.Combobox(dropdown_frame, state="readonly", width=20, font=("Segoe UI", 10))
        self.combo_mod.grid(row=1, column=0, padx=5, pady=5)

        # ITEM TYPE DROPDOWN
        # Step 2 in filtering: Users select what type of item they want
        # This dropdown is populated based on the selected mod
        lbl_type_dropdown = ttk.Label(dropdown_frame, text="Item Type", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_type_dropdown.grid(row=0, column=1, padx=5, sticky="w")
        self.combo_type = ttk.Combobox(dropdown_frame, state="readonly", width=20, font=("Segoe UI", 10))
        self.combo_type.grid(row=1, column=1, padx=5, pady=5)

        # ITEM NAME DROPDOWN
        # Step 3 in filtering: Users select the specific item they want to view
        # This dropdown is populated based on the selected mod and type
        lbl_name_dropdown = ttk.Label(dropdown_frame, text="Name", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_name_dropdown.grid(row=0, column=2, padx=5, sticky="w")
        self.combo_name = ttk.Combobox(dropdown_frame, state="readonly", width=20, font=("Segoe UI", 10))
        self.combo_name.grid(row=1, column=2, padx=5, pady=5)

        # ===== MANUAL SEARCH FIELD =====
        # Alternative to dropdown filtering: users can type an item name directly
        # Useful when you know the approximate name but don't want to navigate dropdowns
        lbl_name = ttk.Label(search_section, text="Item Name", font=("Segoe UI", 11, "bold"), foreground="orange")
        lbl_name.pack(anchor="w", pady=(0, 5))
        # width=30 means approximately 30 characters can be displayed
        self.entry_name = ttk.Entry(search_section, width=30, font=("Segoe UI", 11))
        self.entry_name.pack(fill=X, pady=(0, 15))

        # Search Button - Triggers search when user types an item name
        btn_search = ttk.Button(search_section, text="🔍 Get Info", command=self.on_search_click)
        btn_search.pack(fill=X, pady=10)

        # Clear Form Button - Clears all fields and resets the display
        btn_clear_home = ttk.Button(search_section, text="🗑️ Clear Form", command=self.clear_form_home)
        btn_clear_home.pack(fill=X, pady=5)

        # ===== RESULTS SECTION =====
        # This section displays the details of the selected item
        results_section = ttk.Frame(content_frame)
        results_section.pack(fill=BOTH, expand=True)

        # Results title
        ttk.Label(results_section, text="📊 Item Details", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=0, pady=(0, 10))

        # results_grid is used as an alias for easier reference
        results_grid = results_section

        # ===== DISPLAY FIELDS FOR ITEM DETAILS =====
        # Each field displays one piece of information about the selected item
        # The label dictionary stores references to all these display fields
        # so they can be updated when a new item is selected
        
        # TYPE - What category this item belongs to (e.g., "Melee", "Material")
        lbl_type = ttk.Label(results_grid, text="Type", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_type.pack(anchor="w", pady=(10, 5))
        self.labels["type"] = ttk.Label(results_grid, text="—", font=("Segoe UI", 10), relief="flat", padding=8)
        self.labels["type"].pack(fill=X, pady=(0, 15))

        # SUB-TYPE - More specific category
        lbl_sub_type = ttk.Label(results_grid, text="Sub-Type", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_sub_type.pack(anchor="w", pady=(0, 5))
        self.labels["sub_type"] = ttk.Label(results_grid, text="—", font=("Segoe UI", 10), relief="flat", padding=8)
        self.labels["sub_type"].pack(fill=X, pady=(0, 15))

        # CONDITION - Special requirements or notes
        lbl_cond = ttk.Label(results_grid, text="Condition", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_cond.pack(anchor="w", pady=(0, 5))
        self.labels["condition"] = ttk.Label(results_grid, text="—", font=("Segoe UI", 10), relief="flat", padding=8)
        self.labels["condition"].pack(fill=X, pady=(0, 15))

        # CRAFTING STATION - Where the item is crafted
        # This is CLICKABLE - clicking it will show details about the crafting station
        lbl_craft = ttk.Label(results_grid, text="Crafting Station", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_craft.pack(anchor="w", pady=(0, 5))
        self.labels["crafting_station"] = ttk.Label(results_grid, text="—", font=("Segoe UI", 10), relief="flat", padding=8, cursor="hand2")
        self.labels["crafting_station"].pack(fill=X, pady=(0, 15))

        # INGREDIENTS - What's needed to craft this item
        # This is CLICKABLE - clicking it will show a list of ingredients
        lbl_ing = ttk.Label(results_grid, text="Ingredients", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_ing.pack(anchor="w", pady=(0, 5))
        self.labels["ingredients"] = ttk.Label(results_grid, text="—", font=("Segoe UI", 10), relief="flat", padding=8, cursor="hand2", wraplength=800, justify=LEFT)
        self.labels["ingredients"].pack(fill=X, pady=(0, 15))

        # OBTAINED FROM - How to get this item (enemies, chests, etc.)
        # This is CLICKABLE - clicking it will show details about the source
        lbl_obt = ttk.Label(results_grid, text="Obtained From", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_obt.pack(anchor="w", pady=(0, 5))
        self.labels["obtained_from"] = ttk.Label(results_grid, text="—", font=("Segoe UI", 10), relief="flat", padding=8, cursor="hand2", wraplength=800, justify=LEFT)
        self.labels["obtained_from"].pack(fill=X, pady=(0, 15))

        # BEST MODIFIER - For weapons, what modifier is best
        lbl_best = ttk.Label(results_grid, text="Best Modifier", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_best.pack(anchor="w", pady=(0, 5))
        self.labels["best_modifier"] = ttk.Label(results_grid, text="—", font=("Segoe UI", 10), relief="flat", padding=8)
        self.labels["best_modifier"].pack(fill=X, pady=(0, 15))

        # MOD - Which mod this item comes from
        lbl_mod = ttk.Label(results_grid, text="Mod", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_mod.pack(anchor="w", pady=(0, 5))
        self.labels["mod"] = ttk.Label(results_grid, text="—", font=("Segoe UI", 10), relief="flat", padding=8)
        self.labels["mod"].pack(fill=X, pady=(0, 0))

        # DESCRIPTION - Detailed text description
        lbl_desc = ttk.Label(results_grid, text="Description", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_desc.pack(anchor="w", pady=(0, 5))
        self.labels["description"] = ttk.Label(results_grid, text="—", font=("Segoe UI", 10), relief="flat", padding=8, wraplength=900, justify=tk.LEFT)
        self.labels["description"].pack(fill=X, pady=(0, 0))

        # ===== DROPDOWN EVENT HANDLERS =====
        # These bind() calls set up what happens when users select items from dropdowns
        # When user selects a Mod: update the Type dropdown
        self.combo_mod.bind("<<ComboboxSelected>>", lambda e: self.controller.update_type_dropdown(self.combo_mod.get(), self.combo_type, self.combo_name))
        # When user selects a Type: update the Name dropdown
        self.combo_type.bind("<<ComboboxSelected>>", lambda e: self.controller.update_name_dropdown(self.combo_mod.get(), self.combo_type.get(), self.combo_name))
        # When user selects a Name: display that item's details
        self.combo_name.bind("<<ComboboxSelected>>", lambda e: self.controller.on_name_selected(self.combo_name.get(), self.entry_name, self.labels))

        # ===== CREATE TAB =====
        # This tab allows users to add new items to the database
        create_frame = ttk.Frame(self.notebook)
        self.notebook.add(create_frame, text="➕ Create", sticky=NSEW)

        # Create Form container with padding
        create_content = ttk.Frame(create_frame)
        create_content.pack(fill=BOTH, expand=True, padx=20, pady=20)

        # ===== CREATE FORM FIELDS =====
        # Define what fields users need to fill in when creating a new item
        # Each tuple is (display_label, database_column_name)
        fields = [
            ("Name", "name"),
            ("Type", "type"),
            ("Sub-Type", "sub_type"),
            ("Crafting Station", "crafting_station"),
            ("Ingredients", "ingredients"),
            ("Obtained From", "obtained_from"),
            ("Condition", "condition"),
            ("Best Modifier", "best_modifier"),
            ("Mod", "mod"),
            ("Description", "description")
        ]

        # Dictionary to store references to text entry fields
        self.entries = {}

        # Create a label and text field for each item property
        for field_name, field_key in fields:
            # Create label
            lbl = ttk.Label(create_content, text=field_name, font=("Segoe UI", 10, "bold"))
            lbl.pack(anchor="w", pady=(5, 0))
            # Create text entry field
            entry = ttk.Entry(create_content, width=40, font=("Segoe UI", 10))
            entry.pack(fill=X, pady=(0, 10))
            # Store reference for later use
            self.entries[field_key] = entry

        # Save Button - Saves the new item to database and CSV
        btn_save = ttk.Button(create_content, text="💾 Save Item", command=lambda: self.save_item(self.entries))
        btn_save.pack(fill=X, pady=10)

        # Clear Form Button - Clears all fields for another entry
        btn_clear_create = ttk.Button(create_content, text="🗑️ Clear Form", command=lambda: self.clear_form(self.entries))
        btn_clear_create.pack(fill=X, pady=5)

        # ===== UPDATE TAB =====
        # This tab allows users to modify existing items
        update_frame = ttk.Frame(self.notebook)
        self.notebook.add(update_frame, text="✏️ Update", sticky=NSEW)

        # Update Form container with padding
        update_content = ttk.Frame(update_frame)
        update_content.pack(fill=BOTH, expand=True, padx=20, pady=20)

        # Title for update section
        ttk.Label(update_content, text="🔍 Select Item to Update", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=0, pady=(0, 10))

        # Item Name search field
        lbl_update_name = ttk.Label(update_content, text="Item Name", font=("Segoe UI", 11, "bold"))
        lbl_update_name.pack(anchor="w", pady=(0, 5))
        self.entry_update_name = ttk.Entry(update_content, width=30, font=("Segoe UI", 11))
        self.entry_update_name.pack(fill=X, pady=(0, 15))

        # Search Button - Finds the item and fills the form with its current values
        btn_search_update = ttk.Button(update_content, text="🔍 Search", command=lambda: self.search_for_update(self.entry_update_name.get()))
        btn_search_update.pack(fill=X, pady=10)

        # Dictionary to store update form fields
        self.update_entries = {}

        # Create form fields for updating
        # Same fields as Create tab, but values are pre-filled from the database
        for field_name, field_key in fields:
            lbl = ttk.Label(update_content, text=field_name, font=("Segoe UI", 10, "bold"))
            lbl.pack(anchor="w", pady=(5, 0))
            entry = ttk.Entry(update_content, width=40, font=("Segoe UI", 10))
            entry.pack(fill=X, pady=(0, 10))
            self.update_entries[field_key] = entry

        # Update Button - Saves changes to the item
        btn_update = ttk.Button(update_content, text="✏️ Update Item", command=lambda: self.update_item(self.update_entries))
        btn_update.pack(fill=X, pady=10)

        # Clear Form Button
        btn_clear_update = ttk.Button(update_content, text="🗑️ Clear Form", command=lambda: self.clear_form(self.update_entries))
        btn_clear_update.pack(fill=X, pady=5)

        # ===== DELETE TAB =====
        # This tab allows users to remove items from the database
        delete_frame = ttk.Frame(self.notebook)
        self.notebook.add(delete_frame, text="🗑️ Delete", sticky=NSEW)

        # Delete Form container with padding
        delete_content = ttk.Frame(delete_frame)
        delete_content.pack(fill=BOTH, expand=True, padx=20, pady=20)

        # Title for delete section
        ttk.Label(delete_content, text="🗑️ Select Item to Delete", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=0, pady=(0, 10))

        # Item Name search field
        lbl_delete_name = ttk.Label(delete_content, text="Item Name", font=("Segoe UI", 11, "bold"))
        lbl_delete_name.pack(anchor="w", pady=(0, 5))
        self.entry_delete_name = ttk.Entry(delete_content, width=30, font=("Segoe UI", 11))
        self.entry_delete_name.pack(fill=X, pady=(0, 15))

        # Search Button - Finds the item to be deleted
        btn_search_delete = ttk.Button(delete_content, text="🔍 Search", command=lambda: self.search_for_delete(self.entry_delete_name.get()))
        btn_search_delete.pack(fill=X, pady=10)

        # Delete Button - Permanently removes the item (with confirmation)
        btn_delete = ttk.Button(delete_content, text="🗑️ Delete Item", command=lambda: self.confirm_delete(self.entry_delete_name.get()))
        btn_delete.pack(fill=X, pady=10)

    # ===== HOME TAB FUNCTIONS =====

    def on_search_click(self):
        """
        Handle the Search button click in the Home tab.
        
        When user clicks "Get Info" button after typing an item name,
        this function is called to search for and display that item.
        
        Process:
        1. Get the text the user typed in the entry field
        2. Remove leading/trailing whitespace with strip()
        3. Pass the search to the controller
        4. Controller will display the item or show an error
        
        NOTE: If the entry field is empty, nothing happens (silent return).
        
        NOTE: This is a partial search - typing "iron" will find "Iron Sword",
        "Iron Ore", etc. If multiple items match, the first one is returned.
        """
        item_name = self.entry_name.get().strip()
        if not item_name:
            # User left the field empty, just return
            return
        # Pass the search to the controller
        self.controller.get_item_info(item_name, self.entry_name, self.labels)

    def clear_form_home(self):
        """
        Clear the search form and results in the Home tab.
        
        This clears both:
        - The text entry field where the user types
        - All the result display labels
        
        This is called when the user clicks "Clear Form" button.
        """
        # Clear the text entry field
        self.entry_name.delete(0, 'end')
        # Clear all result display labels
        self.controller.clear_labels(self.labels)

    # ===== CREATE TAB FUNCTIONS =====

    def save_item(self, entries):
        """
        Save a newly created item to the database and CSV file.
        
        This function is called when user clicks the "Save Item" button in the Create tab.
        
        Process:
        1. Collect data from all form fields
        2. Validate that required fields (Name, Type, Mod) are not empty
        3. Check if the item already exists in the database
        4. Insert the item into the SQLite database
        5. Add the item to the appropriate CSV file
        6. Show success/error message
        
        Args:
            entries (dict): Dictionary of text entry widgets containing form data
        
        Data Validation:
        - Name: Required (empty names are rejected)
        - Type: Required (helps determine which CSV file to save to)
        - Mod: Required (distinguishes items from different mods)
        
        CSV File Mapping:
        - The Type field determines which CSV file the item is saved to
        - For example, "Melee" items go to melee.csv
        - Unknown types go to unknown.csv
        
        NOTE: Duplicate item names are rejected to prevent database conflicts.
        
        NOTE: The CSV file is created in the data/ folder relative to the project root.
        If the folder doesn't exist, it will be created automatically.
        
        BUG POTENTIAL: If CSV file writing fails (permission error, disk full, etc.),
        the item will be saved to the database but not to the CSV. When the app
        restarts, the item will still be in the database but won't be in the CSV file.
        """
        print("Save item clicked.")
        # Collect all form data into a dictionary
        data = {}
        for key, entry in entries.items():
            value = entry.get().strip()
            data[key] = value
            print(f"Field: {key}, Value: {value}")

        # ===== VALIDATION =====
        # Check that required fields are filled
        if not data.get("name"):
            print("Name is empty, showing error.")
            messagebox.showerror("❌ Error", "Name cannot be empty!")
            return
        elif not data.get("type"):
            print("Type is empty, showing error.")
            messagebox.showerror("❌ Error", "Type cannot be empty!")
            return
        elif not data.get("mod"):
            print("Mod is empty, showing error.")
            messagebox.showerror("❌ Error", "Mod cannot be empty!")
            return
        
        # ===== DETERMINE CSV FILE =====
        # Map the item type to the appropriate CSV file
        type_map = {
            "Crafting Station": "crafting_stations.csv",
            "Melee": "melee.csv",
            "Bar": "bars.csv",
            "Ore": "materials.csv",
            "Material": "materials.csv",
            "Furniture": "furnitures.csv"
        }

        csv_file = type_map.get(data.get("type"), "unknown.csv")
        csv_path = f"../data/{csv_file}"

        # ===== CHECK FOR DUPLICATES =====
        # Make sure this item doesn't already exist in the database
        existing = self.controller.db.execute_query("SELECT 1 FROM items WHERE name = ?", (data.get("name"),))
        if existing:
            print("Item already exists in database.")
            messagebox.showerror("❌ Error", "This item is already present!")
            return

        # ===== SAVE TO DATABASE =====
        # Insert the new item into the SQLite database
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        query = f"INSERT INTO items ({columns}) VALUES ({placeholders})"

        try:
            print(f"Executing query: {query}")
            print(f"With values: {tuple(data.values())}")
            # Execute the insert query
            self.controller.db.cursor.execute(query, tuple(data.values()))
            self.controller.db.conn.commit()
            print("Item saved successfully to database.")

            # ===== SAVE TO CSV FILE =====
            # Add the item to the appropriate CSV file
            os.makedirs(os.path.dirname(csv_path), exist_ok=True)

            if not os.path.exists(csv_path):
                # CSV file doesn't exist, create it with headers
                print(f"Creating new CSV file: {csv_path}")
                with open(csv_path, "w", encoding="utf-8") as f:
                    f.write(",".join(data.keys()) + "\n")
            # Append the new item to the CSV file
            with open(csv_path, "a", encoding="utf-8") as f:
                f.write(",".join(data.values()) + "\n")
                f.flush()
                os.fsync(f.fileno())
                print(f"Item saved to CSV: {csv_file} -> {data.values()}")

            # Success message
            messagebox.showinfo("✅ Success", "Item saved successfully!")
        except Exception as e:
            # Error occurred during save
            messagebox.showerror("❌ Error", f"Failed to save item: {str(e)}")

    def clear_form(self, entries):
        """
        Clear all text entry fields in a form.
        
        This is used by both Create and Update tabs to clear their forms.
        
        Args:
            entries (dict): Dictionary of text entry widgets to clear
        
        NOTE: This only clears the visual display. It doesn't delete anything from the database.
        """
        for entry in entries.values():
            entry.delete(0, 'end')

    # ===== UPDATE TAB FUNCTIONS =====

    def search_for_update(self, item_name):
        """
        Search for an item and populate the Update form with its data.
        
        When user clicks "Search" button in the Update tab:
        1. Search for the item in the database
        2. If found, fill the form fields with the item's current values
        3. User can then modify these values and click Update
        
        Args:
            item_name (str): The item name to search for (user input)
        
        NOTE: This uses partial name matching, so typing "iron" will find the first
        item containing "iron" in its name.
        
        NOTE: If the item is not found, an error message is shown.
        """
        if not item_name:
            # Nothing to search for
            return

        # Search for the item by partial name match
        item = self.controller.db.get_item_by_partial_name(item_name)
        if item:
            # Item found, populate the form with its data
            # First, clear all fields to ensure proper reset
            for entry in self.update_entries.values():
                entry.delete(0, 'end')

            # Then populate with the item's current data
            for key, entry in self.update_entries.items():
                entry.insert(0, item.get(key, ""))
        else:
            # Item not found
            messagebox.showerror("❌ Error", "Item not found!")

    def update_item(self, update_entries):
        """
        Update an existing item in the database and CSV file.
        
        When user clicks "Update Item" button:
        1. Collect the updated data from form fields
        2. Update the SQLite database
        3. Update the CSV files (remove from old file if type changed, add to new file)
        4. Show success/error message
        
        Args:
            update_entries (dict): Dictionary of text entry widgets with updated data
        
        Process:
        - The update is based on item name (name field is the key)
        - If the type changed, the item is moved to a different CSV file
        - Old CSV file is updated to remove the item
        - New CSV file is updated to add the item
        
        NOTE: If the item name is changed, the old record in the database isn't truly deleted,
        but a new record with the new name is created. This could lead to orphaned records.
        Consider adding logic to handle name changes properly.
        
        BUG POTENTIAL: If CSV file operations fail partially (e.g., remove succeeds but add fails),
        the data could be inconsistent between database and CSV files.
        
        Testing Note: When modifying CSV handling, test these scenarios:
        1. Update item without changing type
        2. Update item and change type (should move between CSV files)
        3. Update item while CSV file is missing
        """
        # Collect updated data from form fields
        data = {}
        for key, entry in update_entries.items():
            data[key] = entry.get().strip()

        # ===== UPDATE DATABASE =====
        # Build SQL UPDATE query
        set_clause = ", ".join([f"{k} = ?" for k in data.keys()])
        query = f"UPDATE items SET {set_clause} WHERE name = ?"

        try:
            # Execute the update query
            self.controller.db.cursor.execute(query, list(data.values()) + [data["name"]])
            self.controller.db.conn.commit()

            # ===== MAP TYPES TO CSV FILES =====
            type_map = {
                "Crafting Station": "crafting_stations.csv",
                "Melee": "melee.csv",
                "Bar": "bars.csv",
                "Ore": "materials.csv",
                "Material": "materials.csv",
                "Furniture": "furnitures.csv",
                "Enemy": "enemies.csv"
            }
            
            # Get the original item to check if type changed
            old_item = self.controller.db.get_item_by_name(data["name"])
            if not old_item:
                messagebox.showerror("❌ Error", "Original item not found!")
                return

            # Determine old and new CSV file paths
            old_type = old_item.get("type", "")
            old_csv_file = type_map.get(old_type, "unknown.csv")
            old_csv_path = f"../data/{old_csv_file}"

            new_csv_file = type_map.get(data.get("type"), "unknown.csv")
            new_csv_path = f"../data/{new_csv_file}"

            # ===== UPDATE CSV FILES =====
            # If type changed, remove item from old CSV and add to new CSV
            if old_csv_file != new_csv_file:
                # Remove from old CSV file
                if os.path.exists(old_csv_path):
                    try:
                        df = pd.read_csv(old_csv_path)
                        df = df[df["name"] != data["name"]]
                        df.to_csv(old_csv_path, index=False)
                    except Exception as e:
                        messagebox.showerror("❌ Error", f"Failed to delete from CSV: {str(e)}")

            # Add/update in new CSV file
            os.makedirs(os.path.dirname(new_csv_path), exist_ok=True)

            if not os.path.exists(new_csv_path):
                # Create new CSV file with headers
                with open(new_csv_path, "w", encoding="utf-8") as f:
                    f.write(",".join(data.keys()) + "\n")
            # Append to CSV file
            with open(new_csv_path, "a", encoding="utf-8") as f:
                f.write(",".join(data.values()) + "\n")
                f.flush()
                os.fsync(f.fileno())

            # Success message
            messagebox.showinfo("✅ Success", "Item updated successfully!")
        except Exception as e:
            # Error occurred
            messagebox.showerror("❌ Error", f"Failed to update item: {str(e)}")

    # ===== DELETE TAB FUNCTIONS =====

    def search_for_delete(self, item_name):
        """
        Search for an item to delete and show a confirmation.
        
        When user clicks "Search" button in the Delete tab:
        1. Search for the item in the database
        2. If found, populate the entry field with the exact name
        3. Show a confirmation message
        
        Args:
            item_name (str): The item name to search for
        
        NOTE: This uses partial name matching to help users find items.
        """
        if not item_name:
            return

        # Search for the item
        item = self.controller.db.get_item_by_partial_name(item_name)
        if item:
            # Item found, populate the entry field with the exact name
            self.entry_delete_name.delete(0, 'end')
            self.entry_delete_name.insert(0, item.get("name", ""))
            # Show confirmation that item was found
            messagebox.showinfo("✅ Found", f"Item found: {item.get('name', '')}")
        else:
            # Item not found
            messagebox.showerror("❌ Error", "Item not found!")

    def confirm_delete(self, item_name):
        """
        Delete an item from the database and CSV files (with user confirmation).
        
        When user clicks "Delete Item" button:
        1. Ask for confirmation (to prevent accidental deletion)
        2. If confirmed, remove from SQLite database
        3. Remove from all CSV files
        4. Show success/error message
        
        Args:
            item_name (str): The name of the item to delete
        
        Process:
        - A confirmation dialog is shown (users must click "Yes" to confirm)
        - The item is removed from the SQLite database
        - The item is searched for and removed from all CSV files
        
        NOTE: This is a PERMANENT operation. Deleted items cannot be recovered
        unless the backup/source CSV files are restored.
        
        BUG POTENTIAL: If an item doesn't exist in the expected CSV file,
        but exists in the database, it won't be found and removed from CSVs.
        After restart, the database won't have it but it could still be in a CSV file.
        
        Testing Note: Test these scenarios:
        1. Delete an existing item (verify it's removed from DB and CSVs)
        2. Attempt to delete a non-existent item
        3. Attempt to delete while CSV files are missing
        """
        if not item_name:
            return

        # Ask user to confirm deletion
        result = messagebox.askquestion("❓ Confirm", f"Are you sure you want to delete {item_name}?")
        if result == "yes":
            # User confirmed, proceed with deletion
            
            # ===== DELETE FROM DATABASE =====
            self.controller.db.cursor.execute("DELETE FROM items WHERE name = ?", (item_name,))
            self.controller.db.conn.commit()

            # ===== DELETE FROM CSV FILES =====
            # Search all CSV files for this item and remove it
            # We search all files because we're not sure which one it's in
            for csv_file in ["melee.csv", "furnitures.csv", "materials.csv", "bars.csv", "crafting_stations.csv", "enemies.csv"]:
                csv_path = f"../data/{csv_file}"
                if os.path.exists(csv_path):
                    try:
                        # Read the CSV file
                        df = pd.read_csv(csv_path)
                        # Remove rows where name matches
                        df = df[df["name"] != item_name]
                        # Write the file back (now without the deleted item)
                        df.to_csv(csv_path, index=False)
                    except Exception as e:
                        # Error occurred, show message but continue deleting from other files
                        messagebox.showerror("❌ Error", f"Failed to delete from {csv_file}: {str(e)}")

            # Success message
            messagebox.showinfo("✅ Success", f"{item_name} has been deleted!")
        else:
            # User cancelled
            messagebox.showinfo("❌ Cancelled", "Deletion cancelled.")

    # ===== GENERAL/SHARED FUNCTIONS =====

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
