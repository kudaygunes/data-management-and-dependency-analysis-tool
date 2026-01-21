"""
Controller Module - Business Logic and Event Handling

The Controller acts as the middleman between the UI (user interface) and the Database.

Responsibilities:
- Handling user interactions (button clicks, dropdown selections, etc.)
- Fetching data from the database
- Updating UI elements with data
- Managing the flow of data between UI and Database

Pattern: Model-View-Controller (MVC)
- Database (Model): Stores and retrieves data
- UI (View): Displays data to the user
- Controller: Processes user actions and updates both

NOTE: The controller contains the business logic - the "rules" of how the application works.
When you want to add new features or change how the app responds to user actions, modify this file.

NOTE: This controller is designed to be flexible and expandable. When new data types or
features are added to the CSV files, the controller can often handle them without modification.
"""

from db import DatabaseManager

class Controller:
    """
    Main controller for the Terraria Crafting Database application.
    
    This class handles all user interactions and coordinates between the database
    and the UI. When a user clicks a button or selects something from a dropdown,
    the UI calls methods in this controller to process the action.
    
    Attributes:
        db (DatabaseManager): Reference to the database manager for data operations
        ui (UIManager): Reference to the UI manager for updating the display
    """
    
    def __init__(self, db_manager, ui_manager):
        """
        Initialize the controller with references to the database and UI.
        
        Args:
            db_manager (DatabaseManager): The database manager instance
            ui_manager (UIManager): The UI manager instance
        
        NOTE: The controller needs references to both the database and UI to function.
        These are typically created in main.py and passed to this constructor.
        """
        self.db = db_manager
        self.ui = ui_manager

    def load_dropdowns(self, combo_mod, combo_type, combo_name):
        """
        Populate the initial dropdown menus with available mods.
        
        This function is called when the application starts. It fills the "Mod" dropdown
        with all available mods from the database.
        
        Args:
            combo_mod (ttk.Combobox): The Mod dropdown widget
            combo_type (ttk.Combobox): The Item Type dropdown widget
            combo_name (ttk.Combobox): The Item Name dropdown widget
        
        Process:
        1. Query the database for all unique mod values
        2. Add those mods to the combo_mod dropdown
        3. Clear the type and name dropdowns (will be populated when mod is selected)
        
        NOTE: This is called only once at startup. After that, the dropdowns
        are updated by other methods (update_type_dropdown, update_name_dropdown).
        
        NOTE: If no mods are found in the database, the dropdown will be empty.
        This suggests that the CSV files weren't loaded properly.
        """
        # Get all unique mod values from the database
        # This queries the database for distinct values in the "mod" column
        mods = self.db.get_distinct_values("mod")
        # Set the dropdown values
        combo_mod['values'] = mods
        # Clear all dropdowns to start fresh
        combo_mod.set('')
        combo_type.set('')
        combo_name.set('')
        combo_type['values'] = []
        combo_name['values'] = []

    def update_type_dropdown(self, selected_mod, combo_type, combo_name):
        """
        Update the Item Type dropdown based on the selected mod.
        
        This is called when the user selects a mod from the Mod dropdown.
        It populates the Type dropdown with all item types available in that mod.
        
        Args:
            selected_mod (str): The mod selected by the user. Example: "Vanilla", "Calamity"
            combo_type (ttk.Combobox): The Item Type dropdown widget to update
            combo_name (ttk.Combobox): The Item Name dropdown widget (cleared when mod changes)
        
        Process:
        1. Check if a mod was actually selected (not empty)
        2. Query the database for all types in that mod
        3. Populate the type dropdown with the results
        4. Clear the name dropdown (it will be populated when type is selected)
        
        NOTE: If the user clears the mod selection, both type and name dropdowns are cleared.
        
        NOTE: This cascading dropdown design helps users filter data efficiently.
        First select Mod → Then select Type → Then select Item Name.
        """
        if not selected_mod:
            # No mod selected, clear everything
            combo_type['values'] = []
            combo_type.set('')
            combo_name['values'] = []
            combo_name.set('')
            return

        # Get all unique types for the selected mod
        # This queries: SELECT DISTINCT type FROM items WHERE mod = selected_mod
        types = self.db.get_distinct_values("type", "mod", selected_mod)
        # Update the type dropdown with these values
        combo_type['values'] = types
        # Clear the current selection
        combo_type.set('')
        # Clear the name dropdown (will be populated after type is selected)
        combo_name['values'] = []
        combo_name.set('')

    def update_name_dropdown(self, selected_mod, selected_type, combo_name):
        """
        Update the Item Name dropdown based on selected mod and type.
        
        This is called when the user selects an item type from the Type dropdown.
        It populates the Name dropdown with all items of that type in the selected mod.
        
        Args:
            selected_mod (str): The previously selected mod
            selected_type (str): The type selected by the user. Example: "Melee", "Material"
            combo_name (ttk.Combobox): The Item Name dropdown widget to update
        
        Process:
        1. Check if both mod and type are selected
        2. Query the database for all item names matching both criteria
        3. Populate the name dropdown with the results
        
        NOTE: If either mod or type is empty, the dropdown is cleared.
        
        NOTE: The items in the dropdown are sorted alphabetically for easy navigation.
        """
        if not selected_mod or not selected_type:
            # Either mod or type is missing, can't proceed
            combo_name['values'] = []
            combo_name.set('')
            return

        # Get all items that match both the mod and type
        # This queries: SELECT name FROM items WHERE mod = selected_mod AND type = selected_type
        names = self.db.get_items_by_mod_and_type(selected_mod, selected_type)
        # Update the name dropdown
        combo_name['values'] = names
        # Clear the current selection
        combo_name.set('')

    def on_name_selected(self, selected_name, entry_name, labels):
        """
        Handle when the user selects an item name from the dropdown.
        
        This is called when the user selects an item from the Item Name dropdown.
        It retrieves the item's details from the database and updates all the
        display labels with the item's information.
        
        Args:
            selected_name (str): The name of the item selected
            entry_name (ttk.Entry): The entry widget that shows the item name
            labels (dict): Dictionary of label widgets to update with item info.
                          Keys include: "type", "ingredients", "crafting_station", etc.
        
        Process:
        1. Check if an item name was selected (not empty)
        2. Query the database for the full item details
        3. Update all the display labels with the item's data
        4. Set up clickable labels for related items
        
        NOTE: When an item is selected, clicking on crafting station or ingredients
        will open that item's details in a new tab.
        
        NOTE: If the item is not found in the database, all labels are cleared.
        This shouldn't happen during normal use, but could indicate a data issue.
        """
        print(f"Controller received dropdown selection: {selected_name}")
        if not selected_name:
            # Nothing selected
            return

        # Get the full item data from the database
        item = self.db.get_item_by_name(selected_name)
        if item:
            print(f"Controller found item: {item}")
            # Always reset description to "—" before updating to ensure it's cleared
            labels["description"].config(text="—")
            # Update all the display labels with the item's data
            self.update_labels(item, entry_name, labels)
            # Set up clickable labels for navigation to related items
            self.setup_clickable_labels(labels, item)
        else:
            print("Controller: Item not found in database.")
            # Item not found, clear all display fields
            self.clear_labels(labels)
            # Clear the entry field
            entry_name.delete(0, 'end')

    def get_item_info(self, item_name, entry_name, labels):
        """
        Get item information from a manual text search.
        
        This is called when the user types an item name in the search field
        and clicks the "Get Info" button. It performs a partial name search
        and displays the first matching item.
        
        Args:
            item_name (str): The item name typed by the user (may be partial)
            entry_name (ttk.Entry): The entry widget to update
            labels (dict): Dictionary of label widgets to update with item info
        
        Process:
        1. Query the database for an item containing the search text
        2. If found, update all display labels
        3. If not found, show an error message and clear fields
        
        NOTE: The search is case-insensitive and uses partial matching.
        For example, searching for "iron" will find "Iron Sword", "Iron Pickaxe", etc.
        
        NOTE: If multiple items match, only the first one is returned.
        For precise selection, use the dropdown menus instead.
        
        NOTE: This feature is useful when you know approximately what an item is called
        but want to search by typing rather than navigating dropdowns.
        """
        print(f"Controller searching for: {item_name}")
        # Search for an item that contains the search text (partial match)
        item = self.db.get_item_by_partial_name(item_name)
        if item:
            print(f"Found item in controller: {item}")
            # Update display labels
            self.update_labels(item, entry_name, labels)
            # Set up clickable labels
            self.setup_clickable_labels(labels, item)
        else:
            print("No item found in controller.")
            # Clear fields and show error
            self.clear_labels(labels)
            self.ui.show_error(f"No item found containing '{item_name}'")

    def update_labels(self, item, entry_name, labels):
        """
        Update all display labels with item information.
        
        This function updates every label widget with the corresponding data from the item.
        It's called after retrieving an item from the database.
        
        Args:
            item (dict): Dictionary containing item data with keys like "name", "type", etc.
            entry_name (ttk.Entry): The entry widget showing the item name
            labels (dict): Dictionary of label widgets to update
        
        Process:
        1. Update each label with the corresponding item field value
        2. Use "—" as placeholder for empty/missing values
        3. Update the entry field to show the item name
        
        NOTE: All missing fields show "—" (em dash) to indicate no data available.
        This is clearer than showing empty text.
        
        NOTE: The entry field is cleared and repopulated with the selected item name.
        This ensures consistency between the dropdown selection and the entry field.
        
        Testing Note: When adding new fields to items, remember to:
        1. Add the field to this function to display it
        2. Add the field to the database schema (create_table in db.py)
        3. Add the field to the CSV files in data/
        """
        print(f"Updating labels with item: {item}")
        # Update each label with data from the item dictionary
        # Use .get() with "—" as default to handle missing fields gracefully
        labels["type"].config(text=item.get("type", "—"))
        labels["sub_type"].config(text=item.get("sub_type", "—"))
        labels["crafting_station"].config(text=item.get("crafting_station", "—"))
        labels["ingredients"].config(text=item.get("ingredients", "—"))
        labels["obtained_from"].config(text=item.get("obtained_from", "—"))
        labels["condition"].config(text=item.get("condition", "—"))
        labels["best_modifier"].config(text=item.get("best_modifier", "—"))
        labels["mod"].config(text=item.get("mod", "—"))
        labels["description"].config(text=item.get("description", "—"))

        # Update the entry field to show the selected item name
        # Clear it first, then insert the item name
        entry_name.delete(0, 'end')
        entry_name.insert(0, item.get("name", ""))

    def clear_labels(self, labels):
        """
        Clear all display labels (set them to "—").
        
        This is called when:
        - A search finds no results
        - The user clears the search form
        - An error occurs
        
        Args:
            labels (dict): Dictionary of label widgets to clear
        
        NOTE: Using "—" (em dash) instead of empty string makes it visually clear
        that the field is empty rather than just showing nothing.
        """
        print("Clearing all labels.")
        # Set each label to the empty placeholder
        for label in labels.values():
            label.config(text="—")

    def setup_clickable_labels(self, labels, item):
        """
        Set up clickable labels for related items (crafting stations, ingredients).
        
        This function makes certain labels clickable. When clicked, they open
        a new tab showing the related item's details.
        
        Clickable Fields:
        - Crafting Station: Shows where to craft the item
        - Ingredients: Shows a list of needed materials
        - Obtained From: Shows how to obtain the item (enemies, locations, etc.)
        
        Args:
            labels (dict): Dictionary of label widgets
            item (dict): Dictionary of item data
        
        Process:
        1. Remove any existing click handlers from labels
        2. Add click handlers for labels that have related items
        3. When clicked, open a new tab showing the related item
        
        NOTE: The app supports nested navigation - clicking on ingredients opens
        another tab, and you can click on those ingredients too to drill down.
        
        NOTE: Infinite loops are possible if items reference each other in a cycle.
        For example, if Item A uses Item B in crafting, and Item B uses Item A.
        The application will handle this gracefully by just opening tabs indefinitely.
        
        BUG POTENTIAL: If an item references a non-existent item, the app might
        fail when trying to open it. Error handling should be added for this case.
        
        Testing Note: When adding new clickable fields:
        1. Add them to the if-statement list below
        2. Decide if they should open a normal tab or ingredients tab
        """
        # First, remove any existing click bindings from the labels
        # This prevents duplicate event handlers if setup_clickable_labels is called multiple times
        for label in [labels["crafting_station"], labels["ingredients"], labels["obtained_from"]]:
            try:
                # Try to unbind any existing click events
                label.unbind("<Button-1>")
            except:
                # If there's no binding, that's fine
                pass

        # Add click handlers for fields that have values
        if item.get("crafting_station"):
            # Crafting station exists, make it clickable
            labels["crafting_station"].bind("<Button-1>", lambda e: self.open_tab(item["crafting_station"]))
        if item.get("ingredients"):
            # Ingredients exist, make them clickable to show a list of ingredients
            labels["ingredients"].bind("<Button-1>", lambda e: self.open_ingredients_tab(item["ingredients"]))
        if item.get("obtained_from"):
            # Obtained from exists, make it clickable
            labels["obtained_from"].bind("<Button-1>", lambda e: self.open_tab(item["obtained_from"]))

    def open_tab(self, item_name):
        """
        Delegate to the UI manager to open a new tab for an item.
        
        This is a simple pass-through method that calls the UI manager's
        open_tab method. It exists to keep the controller as the central
        handler of user interactions.
        
        Args:
            item_name (str): Name of the item to display in a new tab
        """
        self.ui.open_tab(item_name)

    def open_ingredients_tab(self, ingredients_text):
        """
        Delegate to the UI manager to open an ingredients tab.
        
        This is a simple pass-through method that calls the UI manager's
        open_ingredients_tab method. It exists to keep the controller as the central
        handler of user interactions.
        
        Args:
            ingredients_text (str): Comma-separated list of ingredients to display
        """
        self.ui.open_ingredients_tab(ingredients_text)
