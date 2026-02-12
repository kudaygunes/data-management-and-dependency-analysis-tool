"""
Database Manager Module - Handles all database operations for Terraria Crafting Database

This module manages:
- SQLite database connection and initialization
- Loading data from CSV files into the database
- Querying items from the database
- Supporting dynamic CSV expansion (new files are automatically integrated)

Key Concepts:
- SQLite: A lightweight, file-based database that doesn't require a server
- The 'items' table stores all Terraria items with their properties
- CSV files are loaded incrementally - new columns are added automatically
- Duplicate items are ignored to prevent data conflicts

NOTE: If you add new CSV files with new columns, the database will automatically
create those columns when the data is loaded. This supports the expanding nature
of this project.
"""

import sqlite3
import pandas as pd
import os

class DatabaseManager:
    """
    Manages all database operations for the Terraria Crafting Database.
    
    This class handles:
    - Creating and connecting to SQLite database
    - Loading CSV files and inserting data
    - Querying data for items, types, mods, etc.
    - Managing database connections
    
    Attributes:
        conn: SQLite database connection object
        cursor: SQLite cursor for executing queries
    """
    
    def __init__(self, db_path="terraria_crafting.db"):
        """
        Initialize the database manager and create/connect to the database.
        
        Args:
            db_path (str): Path to the SQLite database file. If it doesn't exist,
                          it will be created automatically. Default is 'terraria_crafting.db'
                          in the current working directory.
        
        NOTE: If the database file is corrupted, delete it and restart the application
        to rebuild it from CSV files.
        """
        print(f"Connecting to database: {db_path}")
        # Create a connection to the database file (creates it if it doesn't exist)
        self.conn = sqlite3.connect(db_path)
        # Create a cursor object to execute SQL queries
        self.cursor = self.conn.cursor()
        # Create the items table structure
        self.create_table()

    def create_table(self):
        """
        Create the 'items' table in the database if it doesn't already exist.
        
        The table structure includes columns for all known item properties:
        - id: Unique identifier for each item (auto-increment primary key)
        - name: Item name (unique to prevent duplicates)
        - type: Category of item (e.g., "Weapon", "Material", "Furniture")
        - sub_type: Subcategory of item
        - crafting_station: Where the item is crafted
        - ingredients: Items needed to craft this item (comma-separated)
        - obtained_from: How to obtain the item (enemies, chests, etc.)
        - condition: Special conditions for obtaining/using the item
        - best_modifier: Best modifier for this item (for weapons)
        - mod: Which mod this item belongs to
        - description: Detailed description of the item
        
        NOTE: If you add new CSV files with new columns, they will be added to this
        table dynamically using ALTER TABLE in the load_data() method.
        
        NOTE: The UNIQUE ON CONFLICT IGNORE constraint on 'name' means duplicate
        items will be silently skipped during insertion.
        """
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE ON CONFLICT IGNORE,
            type TEXT,
            sub_type TEXT,
            crafting_station TEXT,
            ingredients TEXT,
            obtained_from TEXT,
            condition TEXT,
            best_modifier TEXT,
            mod TEXT,
            description TEXT
        );
        """)
         # ===== CREATE ESSENTIAL INDEXES =====
        
        # Most important: Composite index for dropdown filtering
        self.cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_name_type 
            ON items (name, type);
        """)
        # Commit the changes to make them permanent
        self.conn.commit()

    def load_data(self, csv_files):
        """
        Load data from CSV files into the database.
        
        This function:
        1. Reads each CSV file using pandas
        2. Removes the 'id' column if it exists (database will create its own)
        3. Adds new columns to the items table if they don't exist (dynamic expansion)
        4. Inserts all rows into the database, skipping duplicates
        
        Args:
            csv_files (list): List of file paths to CSV files to load.
                            Example: ["data/weapons.csv", "data/materials.csv"]
        
        NOTE: Missing CSV files are silently skipped (no error is raised).
        
        NOTE: If a CSV file has new columns not in the database, they will be
        automatically added to the items table. This supports the expanding
        nature of the project.
        
        NOTE: Duplicate items (same name) are ignored to prevent data conflicts.
        
        WARNING: If you change the data type of a column in the CSV, you may need
        to manually modify or delete the database file to rebuild it.
        """
        for file in csv_files:
            # Check if the file exists before trying to load it
            if os.path.exists(file):
                print(f"Loading CSV file: {file}")
                # Read the CSV file into a pandas DataFrame
                df = pd.read_csv(file)
                # Remove the 'id' column if it exists (database generates its own IDs)
                df = df.drop(columns=["id"], errors="ignore")

                # Add new columns to the database table if they don't already exist
                # This allows the database to grow as new data files are added
                for col in df.columns:
                    try:
                        # Try to add the column (will do nothing if it already exists)
                        self.cursor.execute(f"ALTER TABLE items ADD COLUMN {col} TEXT;")
                    except sqlite3.OperationalError:
                        # Column already exists, continue to next column
                        pass

                # Insert all rows from the CSV file into the database
                # Using manual INSERT instead of pandas to_sql for better control
                for _, row in df.iterrows():
                    # Create placeholders for SQL query (?, ?, ?, etc.)
                    placeholders = ", ".join(["?"] * len(row))
                    # Get column names from the DataFrame
                    columns = ", ".join(row.index)
                    # Build the INSERT query with IGNORE to skip duplicates
                    query = f"INSERT OR IGNORE INTO items ({columns}) VALUES ({placeholders})"
                    # Execute the query with row data as parameters
                    self.cursor.execute(query, tuple(row))
                
                # Commit all changes to the database
                self.conn.commit()
                print(f"Loaded {len(df)} rows from {file}")
            else:
                # File not found, print warning but continue with other files
                print(f"Warning: CSV file not found: {file}")

    def execute_query(self, query, params=None):
        """
        Execute a SQL query and return all results.
        
        This is a helper function for executing custom SQL queries.
        
        Args:
            query (str): SQL query to execute. Use '?' for parameter placeholders.
                        Example: "SELECT * FROM items WHERE mod = ?"
            params (tuple): Parameters to substitute into the query.
                           Example: ("Calamity",)
        
        Returns:
            list: List of tuples containing query results. Each tuple represents one row.
        
        NOTE: This function is used internally by other methods.
        
        WARNING: Be careful with user input in queries to avoid SQL injection.
        Always use parameterized queries (?) instead of string formatting.
        
        Example:
            # CORRECT - uses parameters
            result = db.execute_query("SELECT * FROM items WHERE name = ?", ("Iron Sword",))
            
            # WRONG - vulnerable to SQL injection
            result = db.execute_query(f"SELECT * FROM items WHERE name = '{user_input}'")
        """
        if params:
            # Execute query with parameters (safe from SQL injection)
            self.cursor.execute(query, params)
        else:
            # Execute query without parameters
            self.cursor.execute(query)
        # Return all results as a list of tuples
        return self.cursor.fetchall()

    def get_distinct_values(self, column_name, filter_column=None, filter_value=None):
        """
        Get a list of unique (distinct) values from a column in the database.
        
        This is used to populate dropdown menus with available options.
        
        Args:
            column_name (str): Name of the column to get distinct values from.
                             Example: "mod", "type", "crafting_station"
            filter_column (str, optional): Column to filter by. If provided, only returns
                                          values from rows matching the filter.
                                          Example: "mod"
            filter_value (str, optional): Value to filter by. Must be provided if filter_column is provided.
                                         Example: "Calamity"
        
        Returns:
            list: Sorted list of unique values (strings). NULL/None values are excluded.
        
        NOTE: Results are automatically sorted alphabetically.
        
        NOTE: None/NULL values in the database are automatically excluded from results.
        
        Example:
            # Get all mods
            mods = db.get_distinct_values("mod")
            
            # Get all item types for a specific mod
            types = db.get_distinct_values("type", "mod", "Calamity")
        """
        if filter_column and filter_value:
            # Query with filter - get distinct values where a specific column equals a value
            query = f"SELECT DISTINCT {column_name} FROM items WHERE {filter_column} = ? AND {column_name} IS NOT NULL ORDER BY {column_name}"
            # Execute query with the filter value as parameter
            result = [row[0] for row in self.execute_query(query, (filter_value,))]
        else:
            # Query without filter - get all distinct values from the column
            query = f"SELECT DISTINCT {column_name} FROM items WHERE {column_name} IS NOT NULL ORDER BY {column_name}"
            # Execute query and extract first column from each row
            result = [row[0] for row in self.execute_query(query)]
        
        print(f"Distinct {column_name} values: {result}")
        return result

    def get_item_by_name(self, item_name):
        """
        Get a single item from the database by exact name match.
        
        This performs a case-insensitive search for exact matches.
        
        Args:
            item_name (str): Exact name of the item to search for.
                           Example: "Iron Sword"
        
        Returns:
            dict: Dictionary containing all columns as keys and their values.
                 Example: {"id": 1, "name": "Iron Sword", "type": "Melee", ...}
                 Returns None if item is not found.
        
        NOTE: The search is case-insensitive (uppercase and lowercase are treated the same).
        
        NOTE: Returns only the first match if somehow duplicates exist in the database.
        
        Example:
            item = db.get_item_by_name("Iron Sword")
            if item:
                print(f"Type: {item['type']}")
                print(f"Crafting Station: {item['crafting_station']}")
        """
        # Query for exact name match (case-insensitive)
        query = "SELECT * FROM items WHERE LOWER(name) = LOWER(?) LIMIT 1"
        # Execute query and get first result
        row = self.execute_query(query, (item_name,))
        
        if row:
            # Get column names from the cursor description
            # (this tells us which column is which)
            columns = [description[0] for description in self.cursor.description]
            # Convert tuple row into a dictionary for easier access
            return dict(zip(columns, row[0]))
        
        # No item found
        return None

    def get_item_by_partial_name(self, item_name):
        """
        Get a single item from the database by partial name match (contains search).
        
        This searches for items where the name contains the search term.
        
        Args:
            item_name (str): Partial name to search for. The database will return
                           items that contain this string anywhere in their name.
                           Example: "iron" will match "Iron Sword", "Iron Ore", "Ironskin Potion"
        
        Returns:
            dict: Dictionary containing all columns as keys and their values.
                 Returns the first match found.
                 Returns None if no items match.
        
        NOTE: The search is case-insensitive.
        
        NOTE: Only returns the first match. If you want all matches, use execute_query
        with a custom LIKE query.
        
        NOTE: This is useful for user-friendly searching where users might not remember
        exact item names.
        
        Example:
            # Search for "iron"
            item = db.get_item_by_partial_name("iron")
            # Might return "Iron Sword", "Iron Pickaxe", or "Iron Ore"
            # depending on which comes first in the database
        """
        # Query for items where name contains the search term (case-insensitive)
        query = "SELECT * FROM items WHERE LOWER(name) LIKE LOWER(?) LIMIT 1"
        print(f"Searching for: {item_name}")
        
        # Execute query with wildcards (% matches any characters)
        row = self.execute_query(query, (f"%{item_name}%",))
        print(f"Query result: {row}")
        
        if row:
            # Get column names from cursor
            columns = [description[0] for description in self.cursor.description]
            # Convert tuple to dictionary
            result = dict(zip(columns, row[0]))
            print(f"Found item: {result}")
            return result
        
        print("No item found.")
        return None

    def get_items_by_mod_and_type(self, mod, item_type):
        """
        Get a list of item names filtered by mod and type.
        
        This is used to populate the item name dropdown based on selected mod and type.
        
        Args:
            mod (str): Name of the mod to filter by. Example: "Vanilla", "Calamity"
            item_type (str): Type of items to filter by. Example: "Melee", "Material"
        
        Returns:
            list: Sorted list of item names that match both the mod and type.
                 Example: ["Iron Sword", "Copper Sword", "Wooden Sword"]
                 Returns empty list if no items match.
        
        NOTE: Results are automatically sorted alphabetically.
        
        NOTE: This query is case-sensitive for mod and type values.
        
        Example:
            items = db.get_items_by_mod_and_type("Calamity", "Melee")
            # Returns all melee weapons from the Calamity mod
        """
        # Query for items matching both mod and type
        query = "SELECT name FROM items WHERE mod = ? AND type = ? ORDER BY name"
        # Execute query and extract names from results
        result = [row[0] for row in self.execute_query(query, (mod, item_type))]
        print(f"Items for mod={mod}, type={item_type}: {result}")
        return result

    def get_last_insert_id(self):
        """
        Get the id of the last inserted item in the database.
        
        Returns:
            int: The id of the last inserted row, or None if no insert has occurred
        """
        try:
            return self.cursor.lastrowid
        except Exception as e:
            print(f"Error getting last insert id: {str(e)}")
            return None

    def add_item_to_csv(self, data, csv_file, item_id=None):
        """
        Add a new item to a CSV file.
        
        Args:
            data (dict): Dictionary containing item data with keys matching CSV columns
            csv_file (str): CSV file name (e.g., "materials.csv")
            item_id (int): The id of the item (optional, but should be included)
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            csv_path = os.path.join("data", csv_file)
            os.makedirs(os.path.dirname(csv_path), exist_ok=True)
            
            # Create a copy of data with id prepended if provided
            csv_data = data.copy()
            if item_id is not None:
                # Insert id at the beginning
                csv_data = {"id": item_id, **csv_data}
            
            if not os.path.exists(csv_path):
                # Create new CSV file with headers
                with open(csv_path, "w", encoding="utf-8") as f:
                    f.write(",".join(csv_data.keys()) + "\n")
            
            # Append the item to the CSV file
            with open(csv_path, "a", encoding="utf-8") as f:
                f.write(",".join(str(v) for v in csv_data.values()) + "\n")
                f.flush()
                os.fsync(f.fileno())
            
            print(f"Item added to CSV: {csv_file}")
            return True
        except Exception as e:
            print(f"Error adding item to CSV: {str(e)}")
            return False

    def update_item_in_csv(self, item_name, data, csv_file, item_id=None):
        """
        Update an existing item in a CSV file by replacing the row.
        
        Args:
            item_name (str): The name of the item to update
            data (dict): Dictionary containing updated item data
            csv_file (str): CSV file name (e.g., "materials.csv")
            item_id (int): The id of the item (optional, but should be included)
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            csv_path = os.path.join("data", csv_file)
            
            if not os.path.exists(csv_path):
                # File doesn't exist, create it with the new item
                return self.add_item_to_csv(data, csv_file, item_id)
            
            # Read the CSV file
            df = pd.read_csv(csv_path)
            
            # Remove the old row with the same name
            df = df[df["name"] != item_name]
            
            # Create updated row with id if provided
            updated_data = data.copy()
            if item_id is not None:
                updated_data = {"id": item_id, **updated_data}
            else:
                # If no id provided, try to get it from the original data
                # In case of name change
                if "id" not in updated_data and len(df) > 0:
                    updated_data = {"id": df.iloc[-1]["id"] + 1, **updated_data}
            
            # Add the updated row
            df = pd.concat([df, pd.DataFrame([updated_data])], ignore_index=True)
            
            # Write back to CSV
            df.to_csv(csv_path, index=False, encoding="utf-8")
            
            print(f"Item updated in CSV: {csv_file}")
            return True
        except Exception as e:
            print(f"Error updating item in CSV: {str(e)}")
            return False

    def remove_item_from_csv(self, item_name, csv_file):
        """
        Remove an item from a CSV file.
        
        Args:
            item_name (str): The name of the item to remove
            csv_file (str): CSV file name (e.g., "materials.csv")
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            csv_path = os.path.join("data", csv_file)
            
            if not os.path.exists(csv_path):
                return True  # File doesn't exist, nothing to remove
            
            # Read the CSV file
            df = pd.read_csv(csv_path)
            
            # Remove rows where name matches
            df = df[df["name"] != item_name]
            
            # Write back to CSV
            df.to_csv(csv_path, index=False, encoding="utf-8")
            
            print(f"Item removed from CSV: {csv_file}")
            return True
        except Exception as e:
            print(f"Error removing item from CSV: {str(e)}")
            return False

    def close(self):
        """
        Close the database connection.
        
        This should be called when shutting down the application to ensure
        all data is properly saved and resources are freed.
        
        NOTE: In tkinter applications, this is typically not necessary because
        the database connection is automatically closed when the program exits.
        
        NOTE: If you add this to the application shutdown code, make sure to
        call it AFTER all database queries are complete.
        
        Example:
            db = DatabaseManager()
            # ... use database ...
            db.close()  # Clean up when done
        """
        # Close the database connection
        self.conn.close()
        print("Database connection closed.")