"""
Delete Tab Module - Remove Items from Database

This module contains the DeleteTab class which handles:
- Searching for items to delete
- Confirmation dialogs for safety
- Removing items from database and CSV files

NOTE: This is part of the modular UI redesign. All comments from the original
ui.py file have been preserved for documentation and clarity.
"""

import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import os
import pandas as pd

class DeleteTab:
    """
    Delete tab for removing items from the database.
    
    Attributes:
        controller (Controller): Reference to the application controller
        entry_delete_name (ttk.Entry): Search field for finding items to delete
        frame (ttk.Frame): The main frame of this tab
    """
    
    def __init__(self, parent, controller):
        """
        Initialize the Delete tab.
        
        Args:
            parent (ttk.Frame): The parent frame (tab container)
            controller (Controller): The application controller
        
        NOTE: The controller provides access to the database for searching and deleting items.
        """
        self.controller = controller
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """
        Create all UI components for the Delete tab.
        
        This function creates:
        1. Search field for finding items
        2. Search and Delete buttons
        3. Confirmation dialog for safety
        """
        # Delete Form container with padding
        delete_content = ttk.Frame(self.frame)
        delete_content.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        # Title for delete section
        ttk.Label(delete_content, text="🗑️ Select Item to Delete", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=0, pady=(0, 10))
        
        # Item Name search field
        lbl_delete_name = ttk.Label(delete_content, text="Item Name", font=("Segoe UI", 11, "bold"))
        lbl_delete_name.pack(anchor="w", pady=(0, 5))
        self.entry_delete_name = ttk.Entry(delete_content, width=30, font=("Segoe UI", 11))
        self.entry_delete_name.pack(fill=X, pady=(0, 15))
        
        # Search Button - Finds the item to be deleted
        btn_search_delete = ttk.Button(delete_content, text="🔍 Search", command=self.search_for_delete)
        btn_search_delete.pack(fill=X, pady=10)
        
        # Delete Button - Permanently removes the item (with confirmation)
        btn_delete = ttk.Button(delete_content, text="🗑️ Delete Item", command=self.confirm_delete)
        btn_delete.pack(fill=X, pady=10)
    
    def search_for_delete(self):
        """
        Search for an item to delete and show a confirmation.
        
        When user clicks "Search" button in the Delete tab:
        1. Search for the item in the database
        2. If found, populate the entry field with the exact name
        3. Show a confirmation message
        
        Process:
        - Gets the item name from the search field
        - Uses partial name matching to help users find items
        - Shows a confirmation that the item was found
        
        NOTE: This uses partial name matching to help users find items.
        """
        item_name = self.entry_delete_name.get().strip()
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
    
    def confirm_delete(self):
        """
        Delete an item from the database and CSV files (with user confirmation).
        
        When user clicks "Delete Item" button:
        1. Ask for confirmation (to prevent accidental deletion)
        2. If confirmed, remove from SQLite database
        3. Remove from all CSV files
        4. Show success/error message
        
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
        item_name = self.entry_delete_name.get().strip()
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
            # Clear the search field after successful deletion
            self.entry_delete_name.delete(0, 'end')
        else:
            # User cancelled
            messagebox.showinfo("❌ Cancelled", "Deletion cancelled.")
    
    def get_frame(self):
        """
        Return the tab frame.
        
        Returns:
            ttk.Frame: The main frame of this tab
        """
        return self.frame