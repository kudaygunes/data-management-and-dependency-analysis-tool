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

LOGGING SYSTEM IMPLEMENTATION:
This application uses Python's built-in logging module for comprehensive logging.
The logging system is configured on application startup and provides:
- Timestamped log entries for chronological tracking
- Multiple log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Separate log files for each day (automatic date-based naming)
- Both console and file output for real-time monitoring and historical records
- Structured log format with module name and log level identification

Log files are stored in the 'logs' directory with the format: terraria_app_YYYY-MM-DD.log
Old log files are preserved for debugging historical issues. The log directory
is created automatically if it doesn't exist.

Log levels in this application are used as follows:
- DEBUG: Detailed debugging information (variable values, function calls, etc.)
- INFO: General application flow (module initialization, user actions, etc.)
- WARNING: Non-critical issues that don't prevent normal operation
- ERROR: Problems that prevent a specific operation from completing
- CRITICAL: Severe errors that may cause application termination

During development, set log level to DEBUG. In production, use INFO or WARNING.
"""

import tkinter as tk
import ttkbootstrap as ttk
from db import DatabaseManager
from controller import Controller
from ui.tabs.manager import UIManager
import os
import logging
from datetime import datetime

def setup_logging():
    """
    Configure the application-wide logging system.
    
    This function sets up:
    1. Log level configuration (DEBUG for development, INFO/WARNING for production)
    2. Log format with timestamps, module names, and log levels
    3. Output to both console (for real-time monitoring) and log file (for historical records)
    4. Date-based log file naming for organized log management
    5. Automatic creation of log directory if it doesn't exist
    
    The logging system is initialized before any other application components
    to ensure all startup events are captured.
    
    Returns:
        logging.Logger: The root logger instance for the application
    
    NOTE: The log level is set to DEBUG for development. Change to INFO or WARNING
    for production deployment to reduce log volume.
    """
    # Create logs directory if it doesn't exist
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"Created log directory: {log_dir}")
    
    # Create date-based log filename
    date_str = datetime.now().strftime("%Y-%m-%d")
    log_file = os.path.join(log_dir, f"terraria_app_{date_str}.log")
    
    # Configure logging format
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # Configure logging with both console and file handlers
    # Set the root logger to capture all log messages
    logging.basicConfig(
        level=logging.DEBUG,  # Set to DEBUG for development, INFO for production
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(),  # Console output
            logging.FileHandler(log_file, encoding='utf-8')  # File output
        ]
    )
    
    # Get the root logger
    logger = logging.getLogger()
    
    # Log application startup banner
    logger.info("=" * 60)
    logger.info("Terraria Crafting Database Application Starting")
    logger.info(f"Log file: {log_file}")
    logger.info(f"Log level: {logging.getLevelName(logger.getEffectiveLevel())}")
    logger.info("=" * 60)
    
    return logger

def main():
    """
    Main function - Entry point of the Terraria Crafting Database application.
    
    This function performs the following steps:
    1. Sets up the logging system for the entire application
    2. Creates a GUI window using ttkbootstrap (modern themed tkinter)
    3. Initializes the database manager and loads CSV files from the data folder
    4. Creates the UI manager to handle the graphical interface
    5. Creates the controller to handle user interactions
    6. Sets up the UI components
    7. Loads initial data into dropdown menus
    8. Starts the main event loop
    
    NOTE: The window size is set to 1000x1300. Adjust this if you want a different
    initial window size.
    
    NOTE: Errors during CSV loading will be logged but won't crash the application.
    Missing CSV files will generate WARNING level log messages.
    
    LOGGING: All major application events are logged at appropriate levels:
    - Application startup and shutdown: INFO
    - Database operations: INFO (success) or ERROR (failure)
    - UI initialization: INFO
    - User interactions: INFO
    - Errors and exceptions: ERROR
    """
    # Step 1: Setup logging system (must be done first to capture all events)
    logger = setup_logging()
    logger.info("Application startup sequence initiated")
    
    # Step 2: Initialize the GUI window
    try:
        # Initialize the GUI window using ttkbootstrap for a modern, themed appearance
        # The "darkly" theme provides a dark mode interface (other themes available in ttkbootstrap)
        logger.info("Initializing GUI window with ttkbootstrap 'darkly' theme")
        app = ttk.Window(themename="darkly")
        app.title("Terraria Crafting Database")
        app.geometry("1000x1300")  # Width x Height in pixels
        logger.info(f"GUI window created: {app.geometry()}")
    except Exception as e:
        logger.critical(f"Failed to initialize GUI window: {str(e)}")
        print(f"CRITICAL ERROR: Failed to initialize GUI: {str(e)}")
        return
    
    # Find the project root directory (location of src/ folder)
    # This is used to create relative paths to the data/ folder
    PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
    logger.debug(f"Project root directory: {PROJECT_ROOT}")
    
    # Step 3: Initialize the database manager
    logger.info("Initializing DatabaseManager")
    try:
        db_manager = DatabaseManager()
        logger.info("DatabaseManager initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize DatabaseManager: {str(e)}")
        messagebox.showerror("Database Error", f"Cannot initialize database: {str(e)}")
        return
    
    # List of CSV files to load - these files should be in the data/ folder
    # IMPORTANT: If you add new CSV files in the data/ folder, add their path here
    # The application will automatically create database tables for new files
    csv_files = [
        os.path.join(PROJECT_ROOT, "..", "data", "weapons.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "furnitures.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "materials.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "bars.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "crafting_stations.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "enemies.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "herbs.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "potions.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "gems.csv"),
        os.path.join(PROJECT_ROOT, "..", "data", "accessories.csv"),
    ]
    
    # Log CSV file list for debugging
    logger.debug(f"CSV files to load: {csv_files}")
    
    # Step 4: Load all CSV files into the database
    logger.info("Starting CSV data loading process")
    loaded_count = 0
    for csv_file in csv_files:
        if os.path.exists(csv_file):
            logger.debug(f"Found CSV file: {csv_file}")
        else:
            logger.warning(f"CSV file not found (will be skipped): {csv_file}")
    
    try:
        # Load all CSV files into the database
        # This function will:
        # - Check if each file exists
        # - Read the CSV data using pandas
        # - Add new columns to the items table if needed
        # - Insert all rows into the database (skipping duplicates)
        loaded_count = db_manager.load_data(csv_files)
        logger.info(f"Data loading completed: {loaded_count} CSV files loaded successfully")
    except Exception as e:
        logger.error(f"Error during CSV data loading: {str(e)}")
        # Continue application startup despite CSV loading errors
    
    # Step 5: Create the UI Manager
    logger.info("Initializing UIManager")
    try:
        # The controller is set to None initially and will be connected after instantiation
        ui_manager = UIManager(app, None)
        logger.info("UIManager initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize UIManager: {str(e)}")
        messagebox.showerror("UI Error", f"Cannot create user interface: {str(e)}")
        return
    
    # Step 6: Create the Controller
    logger.info("Initializing Controller")
    try:
        # Create the Controller - handles communication between UI and Database
        controller = Controller(db_manager, ui_manager)
        logger.info("Controller initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Controller: {str(e)}")
        messagebox.showerror("Controller Error", f"Cannot initialize application controller: {str(e)}")
        return
    
    # Connect the controller to the UI manager
    # This allows the UI to call controller methods when the user interacts with the interface
    logger.debug("Connecting controller to UIManager")
    ui_manager.controller = controller
    
    # Step 7: Set up all UI components
    logger.info("Setting up UI components")
    try:
        ui_manager.setup_ui()
        logger.info("UI setup completed successfully")
    except Exception as e:
        logger.error(f"Error during UI setup: {str(e)}")
        messagebox.showerror("UI Setup Error", f"Cannot setup user interface: {str(e)}")
        return
    
    # Step 8: Load initial data into the dropdown menus
    logger.info("Loading initial data into dropdown menus")
    try:
        controller.load_dropdowns(ui_manager.combo_mod, ui_manager.combo_type, ui_manager.combo_name)
        logger.info("Dropdown menus populated successfully")
    except Exception as e:
        logger.error(f"Error loading dropdown data: {str(e)}")
        # Continue despite dropdown loading errors
    
    # Step 9: Log application readiness
    logger.info("=" * 60)
    logger.info("Application initialization completed successfully")
    logger.info("Ready for user interaction")
    logger.info("=" * 60)
    
    # Step 10: Start the main event loop
    logger.info("Starting main application event loop")
    try:
        # The application will now wait for user interactions and respond accordingly
        app.mainloop()
        logger.info("Application event loop ended - Application shutdown")
    except Exception as e:
        logger.critical(f"Unexpected error in main event loop: {str(e)}")
    finally:
        # Log application shutdown
        logger.info("Terraria Crafting Database application terminated")

if __name__ == "__main__":
    # This check ensures main() only runs when the script is executed directly,
    # not when it's imported as a module by another script
    
    # Add try-except block to catch and log any startup errors
    try:
        main()
    except Exception as e:
        # This catch-all exception handler ensures startup errors are logged
        # even if logging isn't fully initialized yet
        print(f"FATAL ERROR during application startup: {str(e)}")
        
        # Try to log the error if logging is partially initialized
        try:
            logging.critical(f"Fatal startup error: {str(e)}")
        except:
            pass  # Ignore if logging isn't available
        
        # Re-raise the exception for debugging
        raise