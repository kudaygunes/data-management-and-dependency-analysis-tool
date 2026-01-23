"""
Terraria Crafting Database - Main Application Entry Point

This is the starting point of the application. It initializes the GUI window, loads the database,
and coordinates between the database, UI, and controller components.

Architecture:
- UIManager: Handles all graphical interface creation and user interactions
- DatabaseManager: Manages all database operations and CSV file handling
- Controller: Acts as the bridge between UI and Database, handling business logic

The application follows the Model-View-Controller (MVC) pattern:
- Model: DatabaseManager (manages data)
- View: UIManager (displays data to user)
- Controller: Controller (handles user interactions and updates)

NOTE: When adding new CSV files, make sure to add them to the csv_files list below
to ensure they are loaded when the application starts.
"""

import tkinter as tk
import ttkbootstrap as ttk
from db import DatabaseManager
from controller import Controller
from ui.tabs.manager import UIManager
import os

def main():
    """
    Main function - Entry point of the Terraria Crafting Database application.
    
    This function performs the following steps:
    1. Creates a GUI window using ttkbootstrap (modern themed tkinter)
    2. Initializes the database manager and loads CSV files from the data folder
    3. Creates the UI manager to handle the graphical interface
    4. Creates the controller to handle user interactions
    5. Sets up the UI components
    6. Loads initial data into dropdown menus
    7. Starts the main event loop
    
    NOTE: The window size is set to 1000x1300. Adjust this if you want a different
    initial window size.
    
    NOTE: Errors during CSV loading will silently skip missing files. Ensure CSV files
    exist in the data/ folder or the application may have incomplete data.
    """
    print("Starting app...")
    
    # Initialize the GUI window using ttkbootstrap for a modern, themed appearance
    # The "darkly" theme provides a dark mode interface (other themes available in ttkbootstrap)
    app = ttk.Window(themename="darkly")
    app.title("Terraria Crafting Database")
    app.geometry("1000x1300")  # Width x Height in pixels

    # Find the project root directory (location of src/ folder)
    # This is used to create relative paths to the data/ folder
    PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

    # Initialize the database manager
    # This creates or connects to terraria_crafting.db (SQLite database)
    db_manager = DatabaseManager()

    # List of CSV files to load - these files should be in the data/ folder
    # IMPORTANT: If you add new CSV files in the data/ folder, add their path here
    # The application will automatically create database tables for new files
    csv_files = [
        os.path.join(PROJECT_ROOT, "..", "data", "melee.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "furnitures.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "materials.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "bars.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "crafting_stations.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "enemies.csv"),
    ]
    
    print("Loading data...")
    # Load all CSV files into the database
    # This function will:
    # - Check if each file exists
    # - Read the CSV data using pandas
    # - Add new columns to the items table if needed
    # - Insert all rows into the database (skipping duplicates)
    db_manager.load_data(csv_files)

    # Create the UI Manager - responsible for creating and managing the graphical interface
    # The controller is set to None initially and will be connected after instantiation
    ui_manager = UIManager(app, None)

    # Create the Controller - handles communication between UI and Database
    controller = Controller(db_manager, ui_manager)

    # Connect the controller to the UI manager
    # This allows the UI to call controller methods when the user interacts with the interface
    ui_manager.controller = controller

    # Set up all UI components (tabs, buttons, text fields, etc.)
    ui_manager.setup_ui()

    # Load initial data into the dropdown menus (Mod, Type, Name)
    print("Loading dropdowns...")
    controller.load_dropdowns(ui_manager.combo_mod, ui_manager.combo_type, ui_manager.combo_name)

    # Start the main event loop
    # The application will now wait for user interactions and respond accordingly
    print("App running...")
    app.mainloop()

if __name__ == "__main__":
    # This check ensures main() only runs when the script is executed directly,
    # not when it's imported as a module by another script
    main()
