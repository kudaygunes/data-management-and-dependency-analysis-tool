"""
Home Tab Module - Search and Browse Items

This module contains the HomeTab class which handles:
- Search functionality (dropdowns and manual search)
- Displaying item details
- Clickable labels for navigation
- Clear form functionality

NOTE: This is part of the modular UI redesign. All comments from the original
ui.py file have been preserved for documentation and clarity.

LOG SYSTEM IMPLEMENTATION:
This module uses Python's built-in logging module for structured logging.
The logging system provides the following benefits over simple print statements:
1. Timestamped log entries for chronological tracking
2. Multiple log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
3. Configurable output destinations (console, file, etc.)
4. Structured message formatting
5. Thread-safe logging operations
6. Runtime log level configuration without code changes

Log levels are used as follows:
- DEBUG: Detailed information for debugging (e.g., variable values, function entry/exit)
- INFO: General information about application flow (e.g., user actions completed successfully)
- WARNING: Indicates a potential problem or unexpected situation (e.g., item not found)
- ERROR: Reports an error that prevented a function from completing
- CRITICAL: A serious error that may cause the application to crash

For development, set log level to DEBUG. For production, set to INFO or WARNING.
"""

import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import logging

# Get logger instance for this module
# Each module should have its own logger named after the module
logger = logging.getLogger(__name__)

class HomeTab:
    """
    Home tab for searching and viewing items.
    
    This class encapsulates all functionality for the Home tab.
    
    Attributes:
        controller (Controller): Reference to the application controller
        labels (dict): Dictionary of display labels for showing item information
        combo_mod (ttk.Combobox): Dropdown widget for mod selection
        combo_type (ttk.Combobox): Dropdown widget for type selection
        combo_name (ttk.Combobox): Dropdown widget for item name selection
        entry_name (ttk.Entry): Text field for manual item name entry
        frame (ttk.Frame): The main frame of this tab
    """
    
    def __init__(self, parent, controller):
        """
        Initialize the Home tab.
        
        Args:
            parent (ttk.Frame): The parent frame (tab container)
            controller (Controller): The application controller
        
        NOTE: The controller is needed to handle user interactions and
        coordinate with the database.
        
        LOG: This initialization is logged at INFO level as it's a significant
        application event (a major UI component being created).
        """
        self.controller = controller
        self.labels = {}
        
        # Log the initialization of the HomeTab
        logger.info("Initializing HomeTab - Creating main tab container and UI components")
        
        # Create main frame
        self.frame = ttk.Frame(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """
        Create all UI components for the Home tab.
        
        This function creates:
        1. Search section with dropdown filters
        2. Manual search field
        3. Results display section
        4. Event handlers for dropdown interactions
        
        NOTE: All padding, fonts, and colors are preserved from the original design.
        
        LOG: UI setup is logged at DEBUG level since it's a detailed internal process.
        Major UI sections are logged separately for better debugging.
        """
        # Log the start of UI setup process
        logger.debug("Starting UI setup for HomeTab - Creating layout and widgets")
        
        # Main content frame with padding (margins around content)
        # BOTH means expand in both X and Y directions
        # padx/pady are horizontal/vertical padding
        content_frame = ttk.Frame(self.frame)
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
        logger.debug("Created Mod dropdown widget - Users can filter by game modification")
        
        # ITEM TYPE DROPDOWN
        # Step 2 in filtering: Users select what type of item they want
        # This dropdown is populated based on the selected mod
        lbl_type_dropdown = ttk.Label(dropdown_frame, text="Item Type", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_type_dropdown.grid(row=0, column=1, padx=5, sticky="w")
        self.combo_type = ttk.Combobox(dropdown_frame, state="readonly", width=20, font=("Segoe UI", 10))
        self.combo_type.grid(row=1, column=1, padx=5, pady=5)
        logger.debug("Created Type dropdown widget - Secondary filter based on selected mod")
        
        # ITEM NAME DROPDOWN
        # Step 3 in filtering: Users select the specific item they want to view
        # This dropdown is populated based on the selected mod and type
        lbl_name_dropdown = ttk.Label(dropdown_frame, text="Name", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_name_dropdown.grid(row=0, column=2, padx=5, sticky="w")
        self.combo_name = ttk.Combobox(dropdown_frame, state="readonly", width=20, font=("Segoe UI", 10))
        self.combo_name.grid(row=1, column=2, padx=5, pady=5)
        logger.debug("Created Name dropdown widget - Final selection of specific item")
        
        # ===== MANUAL SEARCH FIELD =====
        # Alternative to dropdown filtering: users can type an item name directly
        # Useful when you know the approximate name but don't want to navigate dropdowns
        lbl_name = ttk.Label(search_section, text="Item Name", font=("Segoe UI", 11, "bold"), foreground="orange")
        lbl_name.pack(anchor="w", pady=(0, 5))
        # width=30 means approximately 30 characters can be displayed
        self.entry_name = ttk.Entry(search_section, width=30, font=("Segoe UI", 11))
        self.entry_name.pack(fill=X, pady=(0, 15))
        logger.debug("Created manual search entry field - Alternative search method")
        
        # Search Button - Triggers search when user types an item name
        btn_search = ttk.Button(search_section, text="🔍 Get Info", command=self.on_search_click)
        btn_search.pack(fill=X, pady=10)
        logger.debug("Created Search button - Triggers manual search operation")
        
        # Clear Form Button - Clears all fields and resets the display
        btn_clear_home = ttk.Button(search_section, text="🗑️ Clear Form", command=self.clear_form_home)
        btn_clear_home.pack(fill=X, pady=5)
        logger.debug("Created Clear Form button - Resets search interface")
        
        # ===== RESULTS SECTION =====
        # This section displays the details of the selected item
        results_section = ttk.Frame(content_frame)
        results_section.pack(fill=BOTH, expand=True)
        
        # Results title
        ttk.Label(results_section, text="📊 Item Details", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=0, pady=(0, 10))
        
        # Create all display labels
        self.create_display_labels(results_section)
        
        # ===== EVENT HANDLERS =====
        self.setup_event_handlers()
        
        # Log successful completion of UI setup
        logger.info("HomeTab UI setup completed successfully - All widgets created and configured")
    
    def create_display_labels(self, parent):
        """
        Create all the display labels for item details.
        
        Args:
            parent (ttk.Frame): The parent frame to add labels to
        
        NOTE: Each field displays one piece of information about the selected item.
        The labels dictionary stores references to all these display fields
        so they can be updated when a new item is selected.
        
        LOG: Label creation is logged at DEBUG level as it's a detailed internal process.
        The count of created labels is logged for verification.
        """
        # Log the start of label creation process
        logger.debug("Creating display labels for item details section")
        
        # TYPE - What category this item belongs to (e.g., "Melee", "Material")
        lbl_type = ttk.Label(parent, text="Type", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_type.pack(anchor="w", pady=(10, 5))
        self.labels["type"] = ttk.Label(parent, text="—", font=("Segoe UI", 10), relief="flat", padding=8)
        self.labels["type"].pack(fill=X, pady=(0, 15))
        logger.debug("Created Type display label - Shows item category")
        
        # SUB-TYPE - More specific category
        lbl_sub_type = ttk.Label(parent, text="Sub-Type", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_sub_type.pack(anchor="w", pady=(0, 5))
        self.labels["sub_type"] = ttk.Label(parent, text="—", font=("Segoe UI", 10), relief="flat", padding=8)
        self.labels["sub_type"].pack(fill=X, pady=(0, 15))
        logger.debug("Created Sub-Type display label - Shows item sub-category")
        
        # CONDITION - Special requirements or notes
        lbl_cond = ttk.Label(parent, text="Condition", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_cond.pack(anchor="w", pady=(0, 5))
        self.labels["condition"] = ttk.Label(parent, text="—", font=("Segoe UI", 10), relief="flat", padding=8)
        self.labels["condition"].pack(fill=X, pady=(0, 15))
        logger.debug("Created Condition display label - Shows special requirements")
        
        # CRAFTING STATION - Where the item is crafted
        # This is CLICKABLE - clicking it will show details about the crafting station
        lbl_craft = ttk.Label(parent, text="Crafting Station", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_craft.pack(anchor="w", pady=(0, 5))
        self.labels["crafting_station"] = ttk.Label(parent, text="—", font=("Segoe UI", 10), relief="flat", padding=8, cursor="hand2")
        self.labels["crafting_station"].pack(fill=X, pady=(0, 15))
        logger.debug("Created Crafting Station display label (clickable) - Shows where item is crafted")
        
        # INGREDIENTS - What's needed to craft this item
        # This is CLICKABLE - clicking it will show a list of ingredients
        lbl_ing = ttk.Label(parent, text="Ingredients", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_ing.pack(anchor="w", pady=(0, 5))
        self.labels["ingredients"] = ttk.Label(parent, text="—", font=("Segoe UI", 10), relief="flat", padding=8, cursor="hand2", wraplength=800, justify=LEFT)
        self.labels["ingredients"].pack(fill=X, pady=(0, 15))
        logger.debug("Created Ingredients display label (clickable) - Shows crafting materials")
        
        # OBTAINED FROM - How to get this item (enemies, chests, etc.)
        # This is CLICKABLE - clicking it will show details about the source
        lbl_obt = ttk.Label(parent, text="Obtained From", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_obt.pack(anchor="w", pady=(0, 5))
        self.labels["obtained_from"] = ttk.Label(parent, text="—", font=("Segoe UI", 10), relief="flat", padding=8, cursor="hand2", wraplength=800, justify=LEFT)
        self.labels["obtained_from"].pack(fill=X, pady=(0, 15))
        logger.debug("Created Obtained From display label (clickable) - Shows item sources")
        
        # BEST MODIFIER - For weapons, what modifier is best
        lbl_best = ttk.Label(parent, text="Best Modifier", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_best.pack(anchor="w", pady=(0, 5))
        self.labels["best_modifier"] = ttk.Label(parent, text="—", font=("Segoe UI", 10), relief="flat", padding=8)
        self.labels["best_modifier"].pack(fill=X, pady=(0, 15))
        logger.debug("Created Best Modifier display label - Shows optimal weapon modifier")
        
        # MOD - Which mod this item comes from
        lbl_mod = ttk.Label(parent, text="Mod", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_mod.pack(anchor="w", pady=(0, 5))
        self.labels["mod"] = ttk.Label(parent, text="—", font=("Segoe UI", 10), relief="flat", padding=8)
        self.labels["mod"].pack(fill=X, pady=(0, 0))
        logger.debug("Created Mod display label - Shows source modification")
        
        # DESCRIPTION - Detailed text description
        lbl_desc = ttk.Label(parent, text="Description", font=("Segoe UI", 10, "bold"), foreground="orange")
        lbl_desc.pack(anchor="w", pady=(0, 5))
        self.labels["description"] = ttk.Label(parent, text="—", font=("Segoe UI", 10), relief="flat", padding=8, wraplength=900, justify=tk.LEFT)
        self.labels["description"].pack(fill=X, pady=(0, 0))
        logger.debug("Created Description display label - Shows detailed item description")
        
        # Log completion of label creation with count
        label_count = len(self.labels)
        logger.info(f"Display label creation completed - Created {label_count} labels for item details")
    
    def setup_event_handlers(self):
        """
        Set up event handlers for dropdowns.
        
        NOTE: These bind() calls set up what happens when users select items from dropdowns.
        
        LOG: Event handler setup is logged at DEBUG level. Each binding represents
        a user interaction path that will trigger specific application behaviors.
        """
        # Log the start of event handler configuration
        logger.debug("Configuring event handlers for dropdown widgets")
        
        # When user selects a Mod: update the Type dropdown
        self.combo_mod.bind("<<ComboboxSelected>>", lambda e: self.controller.update_type_dropdown(
            self.combo_mod.get(), self.combo_type, self.combo_name))
        logger.debug("Bound Mod dropdown selection event - Will update Type dropdown")
        
        # When user selects a Type: update the Name dropdown
        self.combo_type.bind("<<ComboboxSelected>>", lambda e: self.controller.update_name_dropdown(
            self.combo_mod.get(), self.combo_type.get(), self.combo_name))
        logger.debug("Bound Type dropdown selection event - Will update Name dropdown")
        
        # When user selects a Name: display that item's details
        self.combo_name.bind("<<ComboboxSelected>>", lambda e: self.controller.on_name_selected(
            self.combo_name.get(), self.entry_name, self.labels))
        logger.debug("Bound Name dropdown selection event - Will display item details")
        
        # Log completion of event handler setup
        logger.info("Event handlers configured successfully - Dropdowns are now interactive")
    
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
        
        LOG: This function logs at INFO level because it represents a direct
        user action. The search term is logged for audit purposes. Empty searches
        are logged at WARNING level as they may indicate UI issues or user confusion.
        """
        item_name = self.entry_name.get().strip()
        
        # Check if search term is empty
        if not item_name:
            # Log empty search attempt as warning (user may be confused)
            logger.warning("Search button clicked with empty search term - User may need UI guidance")
            return
        
        # Log the search attempt with the actual search term
        logger.info(f"Manual search initiated - Searching for item: '{item_name}'")
        
        # Pass the search to the controller
        self.controller.get_item_info(item_name, self.entry_name, self.labels)
    
    def clear_form_home(self):
        """
        Clear the search form and results in the Home tab.
        
        This clears both:
        - The text entry field where the user types
        - All the result display labels
        
        This is called when the user clicks "Clear Form" button.
        
        LOG: This function logs at INFO level as it represents a user action
        that resets the application state. This can be useful for understanding
        user behavior and troubleshooting.
        """
        # Log the clear form action
        logger.info("Clear Form button clicked - Resetting search interface")
        
        # Clear the text entry field
        self.entry_name.delete(0, 'end')
        logger.debug("Cleared manual search entry field")
        
        # Clear all result display labels
        self.controller.clear_labels(self.labels)
        logger.debug("Cleared all item detail display labels")
        
        # Log completion of clear operation
        logger.info("Home tab form cleared successfully - Ready for new search")
    
    def get_frame(self):
        """
        Return the tab frame.
        
        Returns:
            ttk.Frame: The main frame of this tab
        
        LOG: This method is typically called during application initialization
        and doesn't need logging for each call. The initial call is logged
        during setup.
        """
        return self.frame
    
    def get_dropdowns(self):
        """
        Return dropdown widgets for controller initialization.
        
        Returns:
            dict: Dictionary containing dropdown widgets
        
        LOG: This method is typically called once during controller initialization.
        The retrieval of widgets is logged for debugging initialization sequences.
        """
        # Log the retrieval of dropdown widgets
        logger.debug("Retrieving dropdown widgets for controller initialization")
        
        return {
            'combo_mod': self.combo_mod,
            'combo_type': self.combo_type,
            'combo_name': self.combo_name
        }