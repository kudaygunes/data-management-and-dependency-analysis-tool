# Terraria Crafting Database

A comprehensive Python-based GUI application for browsing, creating, updating, and managing Terraria game items and crafting recipes from various mods.

## Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Installation & Setup](#installation--setup)
- [Quick Start](#quick-start)
- [Application Tabs](#application-tabs)
- [Project Architecture](#project-architecture)
- [Data Structure](#data-structure)
- [Extending the Application](#extending-the-application)
- [Troubleshooting & Testing](#troubleshooting--testing)
- [Development Notes](#development-notes)

---

## Project Overview

The **Terraria Crafting Database** is a desktop application designed for Terraria game enthusiasts who want to organize and explore crafting recipes from multiple mods. The application provides an intuitive interface for:

- Searching and browsing items across different mods
- Adding new items and recipes
- Updating item information
- Deleting obsolete entries
- Exploring crafting chains (clicking on ingredients to see more details)

### Why This Project?

Terraria has hundreds of items with complex crafting chains, especially when including mods like Calamity, Thorium, Spirit Mod, etc. This application simplifies navigation and recipe discovery without needing to alt-tab between browsers or wikis.

---

## Features

### 1. **Multi-Tab Interface**

- **🏠 Home Tab**: Search and browse items with cascading dropdowns (Mod → Type → Item Name)
- **➕ Create Tab**: Add new items to the database
- **✏️ Update Tab**: Modify existing items
- **🗑️ Delete Tab**: Remove items from the database

### 2. **Smart Search**

- **Cascading Dropdowns**: Filter by mod first, then item type, then specific item name
- **Text Search**: Type an item name directly to search with partial matching
- **Nested Browsing**: Click on ingredients, crafting stations, or sources to navigate related items

### 3. **Dual Storage**

- **SQLite Database**: Fast queries and reliable data storage
- **CSV Files**: Human-readable format, easy to backup and share

### 4. **Dynamic Expansion**

- New CSV files are automatically detected and integrated
- New columns in CSV files are automatically added to the database
- No manual configuration needed when expanding data

### 5. **User-Friendly GUI**

- Modern "darkly" theme using ttkbootstrap
- Responsive layout with scrollable content for long lists
- Clear visual hierarchy with color-coded fields
- Emoji indicators for visual clarity (🔍 Search, ➕ Create, etc.)

---

## Installation & Setup

### Prerequisites

- **Windows 7 or later** (or Python 3.8+ on Linux/Mac)
- **Python 3.8 or higher** (if running manually)
- No administrator privileges needed

### Method 1: Using the .bat File (Recommended for Windows Users)

This is the easiest way to run the application on Windows:

1. **Download/Extract** the entire `terraria_project` folder to your computer

2. **Navigate** to the folder in File Explorer

3. **Double-click** `Terraria Database.bat` in the root folder
   - The first time, it will take a few seconds to load
   - The application window should appear with the Home tab visible
   - If you get an error about Python not being found, proceed to **Method 2**

**What the .bat file does:**

- Checks if Python is installed
- Installs required packages (if needed)
- Runs the application without showing a terminal window
- Automatically handles data loading from CSV files

### Method 2: Manual Installation (If .bat file doesn't work)

**Step 1: Install Python**

- Download Python 3.8+ from [python.org](https://www.python.org/downloads/)
- **IMPORTANT**: During installation, check the box "Add Python to PATH"
- Click "Install Now"

**Step 2: Install Required Packages**

- Open Command Prompt (press `Win + R`, type `cmd`, press Enter)
- Navigate to the project folder:
  ```cmd
  cd "path\to\terraria_project"
  ```
- Install dependencies:
  ```cmd
  pip install -r requirements.txt
  ```

**Step 3: Run the Application**

- From the same Command Prompt, run:
  ```cmd
  python src/main.py
  ```
- The application window should appear

### Step 3: Prepare Your Data (First Time Only)

1. The application looks for data in the `data/` folder with CSV files named:
   - `melee.csv` - Melee weapons
   - `furnitures.csv` - Furniture items
   - `materials.csv` - Crafting materials/ores
   - `bars.csv` - Metal/crafting bars
   - `crafting_stations.csv` - Crafting stations and NPC stations
   - `enemies.csv` - Enemy drops

2. If these files don't exist, the application will create them automatically as you add items

3. **Optional**: Populate initial data by:
   - Copying CSV files into the `data/` folder before running the app, OR
   - Using the "Create" tab to manually add items

---

## Quick Start

### First Launch

1. Double-click `Terraria Database.bat` (or run `python src/main.py`)
2. The **Home tab** opens automatically
3. If the data files are populated, you'll see items in the dropdowns

### Searching for an Item

**Using Dropdowns:**

1. Select a **Mod** from the first dropdown
2. Select an **Item Type** from the second dropdown
3. Select an **Item Name** from the third dropdown
4. Item details automatically appear below

**Using Text Search:**

1. Type part of an item name in the "Item Name" text field
2. Click "🔍 Get Info" button
3. The first matching item appears below

### Creating a New Item

1. Click the **➕ Create** tab
2. Fill in the form fields:
   - **Name**: Exact item name (required)
   - **Type**: Item category like "Melee", "Material" (required)
   - **Mod**: Which mod the item belongs to (required)
   - Other fields optional
3. Click "💾 Save Item"
4. Item is added to both the database and the corresponding CSV file

### Updating an Item

1. Click the **✏️ Update** tab
2. Type the item name in the search field
3. Click "🔍 Search"
4. Form is populated with current values
5. Modify fields as needed
6. Click "✏️ Update Item"

### Deleting an Item

1. Click the **🗑️ Delete** tab
2. Type the item name
3. Click "🔍 Search"
4. Click "🗑️ Delete Item"
5. Confirm deletion in the popup dialog
6. Item is removed from database and all CSV files

---

## Application Tabs

### 🏠 Home Tab (Search & Browse)

The main interface for exploring items.

**Components:**

- **Cascading Dropdowns**: Three dropdown menus that work together
  - First, select a mod (Vanilla, Calamity, Thorium, etc.)
  - Second, select the item type available in that mod
  - Third, select the specific item
- **Manual Search**: Alternative to dropdowns
  - Type an item name or part of a name
  - Click "Get Info" to search
  - Useful when you know the approximate item name

- **Item Details Display**: Shows all information about the selected item
  - **Type**: Item category
  - **Sub-Type**: More specific category
  - **Condition**: Special requirements or notes
  - **Crafting Station**: ✅ CLICKABLE - Where to craft this item
  - **Ingredients**: ✅ CLICKABLE - What's needed to make it
  - **Obtained From**: ✅ CLICKABLE - How to find it (enemies, chests, etc.)
  - **Best Modifier**: Best stat modifier for weapons
  - **Mod**: Which mod it belongs to
  - **Description**: Detailed information

**Interactive Features:**

- Click on Crafting Station, Obtained From, or Ingredients to open related items in new tabs
- When you click on ingredients, a special tab opens showing ingredient buttons
- Click ingredient buttons to see details about that ingredient
- Every opened tab can be closed with the X button

**Buttons:**

- "🔍 Get Info": Search with manual text entry
- "🗑️ Clear Form": Reset all fields and hide results

---

### ➕ Create Tab (Add New Items)

Used to add new items to the database.

**Form Fields:**

- **Name** (Required): Exact name of the item
- **Type** (Required): Item category - determines which CSV file to save to
- **Sub-Type**: Optional, for sub-categorization
- **Crafting Station**: Where it's crafted (if applicable)
- **Ingredients**: What's needed (comma-separated, can include quantities)
- **Obtained From**: How to obtain it
- **Condition**: Special requirements
- **Best Modifier**: Best modifier (for weapons)
- **Mod**: Which mod it belongs to (Required)
- **Description**: Detailed description

**Validation:**

- Name cannot be empty
- Type cannot be empty
- Mod cannot be empty
- Duplicate items are rejected

**Process:**

1. Fill the form
2. Click "💾 Save Item"
3. Item is added to SQLite database
4. Item is added to the appropriate CSV file in the `data/` folder
5. Success/error message appears

**Important Notes:**

- The **Type** field determines which CSV file the item is saved to
- If the type doesn't match any known types, it goes to `unknown.csv`
- You can create new types as needed - they just become new CSV files

---

### ✏️ Update Tab (Modify Items)

Used to modify existing items.

**Process:**

1. Type an item name in the search field
2. Click "🔍 Search"
3. The form populates with the current item data
4. Modify any fields
5. Click "✏️ Update Item"
6. Changes are saved to database and CSV file

**Important Behaviors:**

- If you change the item's **Type**, it moves to a different CSV file
- The old CSV file is updated to remove the item
- The new CSV file is updated to add the item
- All changes are committed to the SQLite database

**Data Migration Note:**
When you change an item's type:

- Search finds the item by name
- Old CSV file has the item removed
- New CSV file has the item added
- Database is updated with new values

---

### 🗑️ Delete Tab (Remove Items)

Used to permanently delete items from the database.

**Process:**

1. Type an item name
2. Click "🔍 Search"
3. Click "🗑️ Delete Item"
4. Confirm deletion in the popup dialog
5. Item is removed from database and all CSV files

**Warning:**
This is a **permanent operation**. Deleted items cannot be recovered unless you:

- Restore from a backup CSV file, OR
- Re-add the item manually

**Deletion Process:**

- Item is deleted from the SQLite database
- Item is searched for and removed from ALL CSV files
- All changes are committed immediately

---

## Project Architecture

### Design Pattern: Model-View-Controller (MVC)

The application is organized into three layers:

```
┌──────────────────────────────────────────────────┐
│                   main.py                         │
│         (Application Entry Point)                │
└─────────────────┬──────────────────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
        ▼                   ▼
    ┌────────┐          ┌─────────┐
    │  UI    │◄───────► │Controller│
    │Manager │          │          │
    │(View)  │          └─────────┘
    └────────┘             │
                           │
                           ▼
                    ┌──────────────┐
                    │  Database    │
                    │  Manager     │
                    │  (Model)     │
                    └──────────────┘
```

### Component Responsibilities

**main.py - Application Entry**

- Initializes the GUI window
- Loads database and CSV files
- Creates instances of UIManager, DatabaseManager, and Controller
- Connects all components together
- Starts the main event loop

**ui.py - UIManager (View Layer)**

- Creates all GUI widgets (buttons, text fields, dropdown menus, labels)
- Handles GUI events (button clicks, text entry, dropdown selection)
- Calls controller methods in response to user actions
- Updates display labels with data received from controller
- Manages multiple tabs for different operations

**controller.py - Controller (Business Logic)**

- Handles user interactions from the UI
- Queries the database for data
- Processes and transforms data
- Updates UI components with results
- Manages the flow of data between UI and Database

**db.py - DatabaseManager (Model Layer)**

- Manages SQLite database connection
- Loads data from CSV files into database
- Executes SQL queries
- Handles database transactions
- Provides safe, parameterized queries to prevent SQL injection

### Data Flow Example

**When user searches for an item:**

1. User types "Iron Sword" in the text field and clicks search
2. UIManager calls `controller.get_item_info("Iron Sword", ...)`
3. Controller calls `database.get_item_by_partial_name("Iron Sword")`
4. DatabaseManager queries SQLite: `SELECT * FROM items WHERE name LIKE %Iron Sword%`
5. Database returns the item as a dictionary
6. Controller calls `ui.update_labels(item, ...)`
7. UIManager updates all display labels with the item's data
8. User sees the results on screen

---

## Data Structure

### Database Schema

The SQLite database has a single `items` table with the following columns:

```sql
CREATE TABLE items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,    -- Unique identifier
    name TEXT UNIQUE,                         -- Item name (unique constraint)
    type TEXT,                                -- Item category
    sub_type TEXT,                            -- Subcategory
    crafting_station TEXT,                    -- Where to craft
    ingredients TEXT,                         -- Comma-separated ingredients
    obtained_from TEXT,                       -- How to obtain
    condition TEXT,                           -- Special conditions
    best_modifier TEXT,                       -- Best modifier
    mod TEXT,                                 -- Mod name
    description TEXT                          -- Detailed description
);
```

**Important Notes:**

- The `id` is auto-generated; you don't need to provide it
- The `name` field has a UNIQUE constraint with IGNORE mode
  - This prevents duplicate items from being inserted
  - If you try to add a duplicate, it's silently ignored
- All fields can contain NULL values (empty fields)
- New columns are automatically added when loading CSV files with new fields

### CSV File Structure

CSV files in the `data/` folder represent source data:

**Example: melee.csv**

```csv
name,type,sub_type,crafting_station,ingredients,obtained_from,condition,best_modifier,mod,description
Iron Sword,Melee,Sword,Iron Anvil,Iron Bar x5,Starter,Pre-Hardmode,Unreal,Vanilla,A basic sword made from iron
```

**Important Notes:**

- The first row must be headers (column names)
- Column names should match database column names
- Comma-separated ingredients: `Iron Bar x5, Wood x3`
- The CSV files are read once at startup
- New data added via the GUI is saved to CSV files for persistence
- CSV files are automatically synced with database changes

### File Organization

```
terraria_project/
├── Terraria Database.bat          # Batch file to run the app
├── requirements.txt               # Python dependencies
├── exe-creation.txt              # Notes for creating executable
├── data/
│   ├── melee.csv                 # Melee weapons data
│   ├── furnitures.csv            # Furniture items
│   ├── materials.csv             # Crafting materials/ores
│   ├── bars.csv                  # Metal bars
│   ├── crafting_stations.csv     # Crafting stations
│   └── enemies.csv               # Enemy drops
├── src/
│   ├── main.py                   # Application entry point
│   ├── ui.py                     # GUI implementation (UIManager)
│   ├── controller.py             # Business logic (Controller)
│   ├── db.py                     # Database operations (DatabaseManager)
│   └── __init__.py               # Python package marker
├── config/
│   ├── settings.json             # Configuration file
│   └── __init__.py
└── build/                        # Build artifacts (for .exe creation)
```

---

## Extending the Application

### Adding a New CSV File with New Item Type

**Scenario**: You want to add "Ranged" weapons to the database

**Steps:**

1. **Create the CSV file** `data/ranged.csv`:

   ```csv
   name,type,sub_type,crafting_station,ingredients,obtained_from,condition,best_modifier,mod,description
   Iron Bow,Ranged,Bow,Iron Anvil,Iron Bar x10 Wood x15,Starter,Pre-Hardmode,Unreal,Vanilla,A basic bow made from iron
   ```

2. **Add mapping in ui.py**:
   Find the `type_map` dictionary in the `save_item()` function:

   ```python
   type_map = {
       "Crafting Station": "crafting_stations.csv",
       "Melee": "melee.csv",
       "Ranged": "ranged.csv",  # ← Add this line
       ...
   }
   ```

3. **Restart the application**
   - The application will automatically load `ranged.csv`
   - New items of type "Ranged" will be saved to this file

### Adding a New Column to Items

**Scenario**: You want to track "Damage" for weapons

**Steps:**

1. **Add the column to your CSV files**:
   Add a "damage" header to melee.csv, ranged.csv, etc.

2. **Update the form in ui.py**:
   Find the `fields` list in `setup_ui()`:

   ```python
   fields = [
       ("Name", "name"),
       ("Type", "type"),
       ("Damage", "damage"),  # ← Add this line
       ...
   ]
   ```

3. **Update labels in Home tab**:
   In `setup_ui()` after the results section, add:

   ```python
   lbl_dmg = ttk.Label(results_grid, text="Damage", font=("Segoe UI", 10, "bold"), foreground="orange")
   lbl_dmg.pack(anchor="w", pady=(0, 5))
   self.labels["damage"] = ttk.Label(results_grid, text="—", ...)
   self.labels["damage"].pack(fill=X, pady=(0, 15))
   ```

4. **Update controller labels in controller.py**:
   In `update_labels()` method:

   ```python
   labels["damage"].config(text=item.get("damage", "—"))
   ```

5. **Restart the application**
   - The database will automatically add the new column
   - The GUI will display the new field

### Adding a New Tab (Feature)

**Scenario**: You want to add a "Comparison" tab to compare two items side-by-side

**Steps:**

1. **In ui.py's `setup_ui()` method**, add after the Delete tab:

   ```python
   # COMPARISON TAB
   compare_frame = ttk.Frame(self.notebook)
   self.notebook.add(compare_frame, text="🔄 Compare", sticky=NSEW)

   # Create the UI for comparing items
   # ... add your code here ...
   ```

2. **In controller.py**, add methods to handle comparison logic:

   ```python
   def compare_items(self, name1, name2):
       item1 = self.db.get_item_by_name(name1)
       item2 = self.db.get_item_by_name(name2)
       return item1, item2
   ```

3. **Test the new tab** to ensure it works correctly

### Handling Missing or Corrupted Data

**If the database becomes corrupted:**

1. Delete `terraria_crafting.db` (it will be in the project root)
2. Restart the application
3. The database is rebuilt from CSV files

**If a CSV file is missing:**

1. The application will skip it during loading
2. No error is shown
3. Items from that file won't be available
4. Recreate the CSV file with proper headers to add items back

**Testing for Data Issues:**

- Check for items with all "—" (em dash) values
- Verify CSV files open correctly in Excel or Notepad
- Look for comma-related errors in ingredients or long text fields

---

## Troubleshooting & Testing

### Common Issues

#### Issue: "Python not found" when running .bat file

**Solution:**

1. Install Python from [python.org](https://www.python.org)
2. During installation, check "Add Python to PATH"
3. Restart your computer
4. Try the .bat file again

#### Issue: Window appears but no items show in dropdowns

**Possible Causes:**

1. CSV files are missing or empty
2. CSV files have incorrect column names
3. Database didn't load properly

**Solution:**

1. Check that `data/melee.csv`, `data/materials.csv`, etc. exist
2. Open a CSV file in Notepad - first row should have headers: `name,type,mod,...`
3. Delete `terraria_crafting.db` and restart to rebuild the database
4. Check the terminal/console for error messages

#### Issue: Items can't be saved

**Possible Causes:**

1. Required fields are empty (Name, Type, Mod)
2. Item already exists in database
3. Permission error writing to CSV file
4. Disk is full

**Solution:**

1. Check the error message popup for specifics
2. Ensure all required fields have values
3. Check that the `data/` folder is writable
4. Ensure you have free disk space

#### Issue: Application closes unexpectedly

**Solution:**

1. Check the terminal/console window for error messages
2. Run via `python src/main.py` instead of .bat to see errors
3. Look for permission or file path issues in the error output

### Testing Checklist

#### Basic Functionality Testing

- [ ] Application starts without errors
- [ ] Home tab shows items when dropdowns are used
- [ ] Dropdown filtering works (selecting Mod updates Type dropdown)
- [ ] Text search finds items
- [ ] Clicking on ingredients opens a new tab
- [ ] Clicking on crafting stations opens item details

#### Create Tab Testing

- [ ] Can create a new item with all fields filled
- [ ] Error shows when Name field is empty
- [ ] Error shows when Type field is empty
- [ ] Error shows when Mod field is empty
- [ ] Duplicate items are rejected
- [ ] Item appears in database after creation
- [ ] Item appears in appropriate CSV file

#### Update Tab Testing

- [ ] Can search for an existing item
- [ ] Form populates with current values
- [ ] Can modify fields
- [ ] Changes are saved to database
- [ ] If Type changes, item moves to different CSV file
- [ ] CSV files are kept in sync with database

#### Delete Tab Testing

- [ ] Can search for an item
- [ ] Delete confirmation dialog appears
- [ ] Cancelled deletion doesn't remove item
- [ ] Confirmed deletion removes item from database
- [ ] Item is removed from all CSV files

#### Edge Case Testing

- [ ] Ingredients with quantities (e.g., "Iron x5") parse correctly
- [ ] Items with commas in names (if any) don't break CSV parsing
- [ ] Very long descriptions display without crashing
- [ ] Switching between tabs works smoothly
- [ ] Closing tabs works correctly
- [ ] Searching for non-existent items shows error

### Software Testing Perspective

#### Test Categories

**1. Unit Tests** (Test individual functions)

- `DatabaseManager.execute_query()` - SQL parameterization
- `DatabaseManager.get_item_by_name()` - Case-insensitive matching
- `Controller.update_labels()` - Data display correctness
- `UIManager.clear_form()` - Form clearing completeness

**2. Integration Tests** (Test component interactions)

- Dropdown cascading (Mod → Type → Name)
- Database-to-UI data flow
- CSV file synchronization with database
- Create → Update → Delete workflow

**3. System Tests** (Test end-to-end workflows)

- User searches for item → Views details → Opens related items
- User creates new item → Restarts app → Item still there
- User updates item type → CSV files stay synchronized
- Multiple tabs open/close without memory leaks

**4. Regression Tests** (Test that fixes don't break other things)

- After modifying database code, ensure all queries still work
- After changing UI layout, ensure all buttons are clickable
- After modifying controller, ensure data flow is unaffected

**5. Data Validation Tests**

- Empty required fields rejected
- Duplicate items rejected
- Special characters in names handled correctly
- CSV files with missing columns don't crash app

#### Known Issues & Testing Considerations

**Potential Bug #1**: Circular ingredient references

- **Scenario**: Item A uses Item B, Item B uses Item A
- **Current Behavior**: Opens infinite tabs
- **Status**: Acceptable (user can close tabs)
- **Test**: Create test items with circular dependencies

**Potential Bug #2**: CSV parsing failures

- **Scenario**: Item name contains comma
- **Current Behavior**: Name parsed incorrectly
- **Status**: Needs fixing
- **Test**: Try item named "Item, Type A"

**Potential Bug #3**: Partial data corruption on save failure

- **Scenario**: Database save succeeds, CSV save fails
- **Current Behavior**: Data inconsistency
- **Status**: Acceptable for now (database is source of truth)
- **Test**: Make CSV read-only and try saving item

**Potential Bug #4**: Memory leaks from many open tabs

- **Scenario**: User opens 100+ tabs
- **Current Behavior**: Unknown (not tested)
- **Status**: Should be tested
- **Test**: Programmatically open many tabs and monitor memory

---

## Development Notes

### Code Structure and Comments

Every Python file includes:

- Module-level docstring explaining purpose
- Class docstrings with detailed descriptions
- Method docstrings with parameters, returns, and notes
- Inline comments for complex logic
- NOTE: and WARNING: comments for important considerations
- BUG POTENTIAL: comments for known issues

### Adding Features

When adding new features:

1. **Update data structure first**:
   - Add CSV column
   - Update database schema
   - Update form fields

2. **Update UI**:
   - Add GUI elements in `setup_ui()`
   - Add event handlers in appropriate methods
   - Update display labels

3. **Update Controller**:
   - Add data transformation/processing logic
   - Add validation
   - Call UI methods to update display

4. **Update Database**:
   - Add query methods if needed
   - Ensure parameterized queries
   - Test with various data

5. **Test thoroughly**:
   - Test happy path (normal usage)
   - Test edge cases (empty data, special characters, etc.)
   - Test error cases (missing files, invalid data, etc.)

### Performance Considerations

**Current Performance:**

- SQLite queries are fast for datasets up to ~10,000 items
- Dropdown filtering is nearly instant
- CSV file operations are synchronous (blocking)

**Future Optimizations:**

- Add indexes to database columns for faster queries
- Implement asynchronous CSV operations
- Cache frequently accessed data
- Implement search result pagination

### Dependencies

**ttkbootstrap** - Modern tkinter themes

- Used for the darkly theme and modern widget appearance
- Version: 1.10.1
- Provides better-looking GUI than standard tkinter

**pandas** - Data analysis and CSV handling

- Used for reading/writing CSV files
- Version: 2.2.0
- Simplifies data transformation

**tkinter** - Built-in Python GUI library

- Included with Python
- Standard library, no installation needed

### Future Enhancements

1. **Import/Export**:
   - Export selected items to JSON
   - Import items from other databases
   - Backup/restore functionality

2. **Search Enhancement**:
   - Advanced search with filters
   - Search history
   - Saved searches (favorites)

3. **Visualization**:
   - Crafting chain diagrams
   - Item hierarchy tree view
   - Statistics and analytics

4. **Multi-user**:
   - Share databases with other users
   - Collaborative editing
   - Version control for databases

5. **Mobile App**:
   - Companion mobile app for quick lookups
   - Sync with desktop database
   - Offline mode

---

## Final Notes for Beginners

### Understanding the Application Flow

1. **Startup**: `main.py` creates the window and loads data
2. **User Interaction**: User clicks button or enters text in the UI
3. **UI Handler**: `UIManager` method responds to the interaction
4. **Request Processing**: Call to `Controller` method
5. **Data Retrieval**: `Controller` queries `DatabaseManager`
6. **Database Query**: `DatabaseManager` queries SQLite
7. **Result Return**: Data flows back through Controller to UI
8. **Display Update**: `UIManager` updates the GUI with results

### Tips for Contributing

- Start by reading the docstrings in each file
- Make small changes and test often
- Use the .bat file to test (more realistic than command line)
- Comment your code thoroughly for other beginners
- Test edge cases, not just happy paths
- Don't be afraid to break things - that's how you learn!

### Good Practices

- Always use parameterized queries to prevent SQL injection
- Always validate user input before using it
- Always show meaningful error messages
- Always test before committing changes
- Always back up your CSV files
- Document any changes you make

---

## Support & Contact

For issues, questions, or suggestions:

1. Check the Troubleshooting section above
2. Review the comments in the source code
3. Run the application with `python src/main.py` to see terminal output
4. Check CSV files for data integrity

---

**Last Updated**: January 2026  
**Version**: 1.0  
**Status**: Actively Maintained and Expanding
