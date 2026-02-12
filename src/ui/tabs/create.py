"""
Create Tab Module - Add New Items

This module contains the CreateTab class which handles:
- Form for creating new items
- Validation and saving to database
- CSV file management

NOTE: This is part of the modular UI redesign. All comments from the original
ui.py file have been preserved for documentation and clarity.
"""

import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import os
import pandas as pd

class CreateTab:
    """
    Create tab for adding new items to the database.
    
    Attributes:
        controller (Controller): Reference to the application controller
        entries (dict): Dictionary of text entry fields in the Create tab
        frame (ttk.Frame): The main frame of this tab
    """
    
    def __init__(self, parent, controller):
        """
        Initialize the Create tab.
        
        Args:
            parent (ttk.Frame): The parent frame (tab container)
            controller (Controller): The application controller
        
        NOTE: The controller is needed to access the database for saving items.
        """
        self.controller = controller
        self.entries = {}
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """
        Create all UI components for the Create tab.
        
        This function creates:
        1. Form fields for all item properties
        2. Save button for adding items
        3. Clear form button
        
        NOTE: The form fields match the database schema for consistency.
        """
        # Create Form container with padding
        create_content = ttk.Frame(self.frame)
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
        btn_save = ttk.Button(create_content, text="💾 Save Item", command=self.save_item)
        btn_save.pack(fill=X, pady=10)
        
        # Clear Form Button - Clears all fields for another entry
        btn_clear_create = ttk.Button(create_content, text="🗑️ Clear Form", command=self.clear_form)
        btn_clear_create.pack(fill=X, pady=5)
    
    def save_item(self):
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
        for key, entry in self.entries.items():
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

            # ===== GET THE ID OF THE NEWLY CREATED ITEM =====
            # We need the id to add to the CSV file
            item_id = self.controller.db.get_last_insert_id()
            if item_id is None:
                messagebox.showerror("❌ Error", "Failed to get item id from database!")
                return

            # ===== SAVE TO CSV FILE =====
            # Determine which CSV file to save to based on type
            type_map = {
                "Crafting Station": "crafting_stations.csv",
                "Melee": "weapons.csv",
                "Bar": "bars.csv",
                "Ore": "materials.csv",
                "Material": "materials.csv",
                "Furniture": "furnitures.csv",
                "Enemy": "enemies.csv",
                "Herb": "herbs.csv",
                "Potion": "potions.csv",
                "Gems": "gems.csv",
                "Accessories": "accessories.csv"
            }
            csv_file = type_map.get(data.get("type"), "unknown.csv")
            
            # Add the item to the appropriate CSV file with the id
            if self.controller.db.add_item_to_csv(data, csv_file, item_id):
                print(f"Item saved to CSV: {csv_file}")
            else:
                messagebox.showerror("❌ CSV Error", f"Failed to save item to CSV file: {csv_file}")
                return

            # Success message
            messagebox.showinfo("✅ Success", "Item saved successfully!")
        except Exception as e:
            # Error occurred during save
            messagebox.showerror("❌ Error", f"Failed to save item: {str(e)}")
    
    def clear_form(self):
        """
        Clear all text entry fields in the form.
        
        This is used by Create tab to clear the form.
        
        NOTE: This only clears the visual display. It doesn't delete anything from the database.
        """
        for entry in self.entries.values():
            entry.delete(0, 'end')
    
    def get_frame(self):
        """
        Return the tab frame.
        
        Returns:
            ttk.Frame: The main frame of this tab
        """
        return self.frame