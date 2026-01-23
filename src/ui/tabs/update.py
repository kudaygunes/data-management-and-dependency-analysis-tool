"""
Update Tab Module - Modify Existing Items

This module contains the UpdateTab class which handles:
- Searching for items to update
- Form for modifying item properties
- Updating database and CSV files

NOTE: This is part of the modular UI redesign. All comments from the original
ui.py file have been preserved for documentation and clarity.
"""

import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import os
import pandas as pd

class UpdateTab:
    """
    Update tab for modifying existing items in the database.
    
    Attributes:
        controller (Controller): Reference to the application controller
        entries (dict): Dictionary of text entry fields in the Update tab
        entry_update_name (ttk.Entry): Search field for finding items to update
        frame (ttk.Frame): The main frame of this tab
    """
    
    def __init__(self, parent, controller):
        """
        Initialize the Update tab.
        
        Args:
            parent (ttk.Frame): The parent frame (tab container)
            controller (Controller): The application controller
        
        NOTE: The controller provides access to the database for searching and updating items.
        """
        self.controller = controller
        self.update_entries = {}
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """
        Create all UI components for the Update tab.
        
        This function creates:
        1. Search field for finding items
        2. Form fields for updating item properties
        3. Search and Update buttons
        4. Clear form button
        """
        # Update Form container with padding
        update_content = ttk.Frame(self.frame)
        update_content.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        # Title for update section
        ttk.Label(update_content, text="🔍 Select Item to Update", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=0, pady=(0, 10))
        
        # Item Name search field
        lbl_update_name = ttk.Label(update_content, text="Item Name", font=("Segoe UI", 11, "bold"))
        lbl_update_name.pack(anchor="w", pady=(0, 5))
        self.entry_update_name = ttk.Entry(update_content, width=30, font=("Segoe UI", 11))
        self.entry_update_name.pack(fill=X, pady=(0, 15))
        
        # Search Button - Finds the item and fills the form with its current values
        btn_search_update = ttk.Button(update_content, text="🔍 Search", command=self.search_for_update)
        btn_search_update.pack(fill=X, pady=10)
        
        # Dictionary to store update form fields
        self.update_entries = {}
        
        # ===== CREATE FORM FIELDS FOR UPDATING =====
        # Define what fields users can update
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
        
        # Create form fields for updating
        # Same fields as Create tab, but values are pre-filled from the database
        for field_name, field_key in fields:
            lbl = ttk.Label(update_content, text=field_name, font=("Segoe UI", 10, "bold"))
            lbl.pack(anchor="w", pady=(5, 0))
            entry = ttk.Entry(update_content, width=40, font=("Segoe UI", 10))
            entry.pack(fill=X, pady=(0, 10))
            self.update_entries[field_key] = entry
        
        # Update Button - Saves changes to the item
        btn_update = ttk.Button(update_content, text="✏️ Update Item", command=self.update_item)
        btn_update.pack(fill=X, pady=10)
        
        # Clear Form Button
        btn_clear_update = ttk.Button(update_content, text="🗑️ Clear Form", command=self.clear_form)
        btn_clear_update.pack(fill=X, pady=5)
    
    def search_for_update(self):
        """
        Search for an item and populate the Update form with its data.
        
        When user clicks "Search" button in the Update tab:
        1. Search for the item in the database
        2. If found, fill the form fields with the item's current values
        3. User can then modify these values and click Update
        
        Process:
        - Gets the item name from the search field
        - Uses partial name matching for user-friendly searching
        - Populates all form fields with the found item's data
        
        NOTE: This uses partial name matching, so typing "iron" will find the first
        item containing "iron" in its name.
        
        NOTE: If the item is not found, an error message is shown.
        """
        item_name = self.entry_update_name.get().strip()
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
    
    def update_item(self):
        """
        Update an existing item in the database and CSV file.
        
        When user clicks "Update Item" button:
        1. Collect the updated data from form fields
        2. Update the SQLite database
        3. Update the CSV files (remove from old file if type changed, add to new file)
        4. Show success/error message
        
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
        for key, entry in self.update_entries.items():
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
    
    def clear_form(self):
        """
        Clear all text entry fields in the Update form.
        
        This clears both the search field and all form fields.
        """
        self.entry_update_name.delete(0, 'end')
        for entry in self.update_entries.values():
            entry.delete(0, 'end')
    
    def get_frame(self):
        """
        Return the tab frame.
        
        Returns:
            ttk.Frame: The main frame of this tab
        """
        return self.frame