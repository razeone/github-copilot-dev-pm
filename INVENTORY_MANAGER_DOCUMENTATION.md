# InventoryManager Class Documentation

## Table of Contents
- [Overview](#overview)
- [Installation & Setup](#installation--setup)
- [Class Structure](#class-structure)
- [Core Methods](#core-methods)
- [E-commerce Features](#e-commerce-features)
- [Advanced Operations](#advanced-operations)
- [Properties](#properties)
- [Special Methods](#special-methods)
- [Exception Handling](#exception-handling)
- [Thread Safety](#thread-safety)
- [Usage Examples](#usage-examples)
- [Best Practices](#best-practices)
- [Performance Considerations](#performance-considerations)

## Overview

The `InventoryManager` class is a comprehensive, thread-safe inventory management system designed for e-commerce applications. It provides robust functionality for managing product inventory with features including stock tracking, metadata management, search capabilities, bulk operations, and comprehensive audit logging.

### Key Features
- ✅ **Thread-safe operations** for concurrent access
- ✅ **Comprehensive error handling** with custom exceptions
- ✅ **Rich metadata support** (name, category, price, minimum stock)
- ✅ **Advanced search and filtering** capabilities
- ✅ **Bulk operations** with atomic transactions
- ✅ **Audit logging** with complete operation history
- ✅ **E-commerce specific features** (low stock alerts, inventory valuation)
- ✅ **Python integration** with special methods (`len()`, `in`, `[]`, iteration)

### Requirements
- Python 3.7+
- Standard library modules: `typing`, `dataclasses`, `datetime`, `logging`, `threading`, `enum`

## Installation & Setup

### Basic Setup
```python
from InventoryManager import InventoryManager

# Create an inventory manager instance
manager = InventoryManager()
```

### With Custom Logging
```python
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

# Create manager (will use configured logger)
manager = InventoryManager()
```

## Class Structure

### Core Components

#### `InventoryItem` Dataclass
```python
@dataclass
class InventoryItem:
    item_id: str                    # Unique identifier
    quantity: int                   # Current stock quantity
    name: Optional[str] = None      # Human-readable name
    category: Optional[str] = None  # Category classification
    price: Optional[float] = None   # Unit price
    minimum_stock: int = 0          # Minimum stock alert threshold
    last_updated: datetime          # Last modification timestamp
```

#### Custom Exceptions
```python
class InventoryError(Exception):         # Base exception
class ItemNotFoundError(InventoryError): # Item doesn't exist
class InsufficientStockError(InventoryError): # Not enough stock
class InvalidInputError(InventoryError): # Invalid parameters
```

#### Operation Tracking
```python
class InventoryOperation(Enum):
    ADD = "add"
    REMOVE = "remove"
    UPDATE = "update"
```

## Core Methods

### `add_item(item_id, quantity, **metadata)`

Adds items to inventory with comprehensive validation and metadata support.

**Parameters:**
- `item_id` (str): Unique identifier for the item (non-empty string)
- `quantity` (int): Number of items to add (must be positive)
- `**metadata` (Any): Additional item metadata

**Metadata Options:**
- `name` (str): Human-readable item name
- `category` (str): Item category
- `price` (float): Unit price
- `minimum_stock` (int): Minimum stock level threshold

**Returns:**
- `bool`: True if operation successful

**Raises:**
- `InvalidInputError`: If item_id is empty or quantity is negative
- `TypeError`: If inputs are of wrong type

**Examples:**
```python
# Basic addition
manager.add_item("SKU001", 100)

# With full metadata
manager.add_item(
    "SKU002", 50,
    name="Wireless Mouse",
    category="Electronics",
    price=29.99,
    minimum_stock=10
)

# Adding to existing item (accumulates quantity)
manager.add_item("SKU001", 25)  # Now has 125 units
```

### `remove_item(item_id, quantity)`

Removes items from inventory with proper error handling.

**Parameters:**
- `item_id` (str): Unique identifier for the item
- `quantity` (int): Number of items to remove (must be positive)

**Returns:**
- `bool`: True if operation successful

**Raises:**
- `InvalidInputError`: If item_id is empty or quantity is negative
- `ItemNotFoundError`: If item is not found in inventory
- `InsufficientStockError`: If insufficient stock available

**Examples:**
```python
# Remove items
manager.remove_item("SKU001", 10)

# Handle exceptions
try:
    manager.remove_item("SKU001", 1000)
except InsufficientStockError as e:
    print(f"Error: {e}")
    # Output: Error: Insufficient stock for 'SKU001'. Available: 115, Requested: 1000

# Remove all stock (item gets deleted)
manager.remove_item("SKU001", 115)  # Item completely removed
```

### `check_stock(item_id)`

Gets current stock level for an item.

**Parameters:**
- `item_id` (str): Unique identifier for the item

**Returns:**
- `int`: Current stock quantity (0 if item not found)

**Raises:**
- `InvalidInputError`: If item_id is not a valid string

**Examples:**
```python
# Check stock levels
stock = manager.check_stock("SKU001")
print(f"Current stock: {stock}")

# Non-existent item returns 0
stock = manager.check_stock("NONEXISTENT")
print(f"Stock: {stock}")  # Output: Stock: 0
```

## E-commerce Features

### `get_item_details(item_id)`

Gets complete item details including metadata.

**Parameters:**
- `item_id` (str): Unique identifier for the item

**Returns:**
- `Optional[InventoryItem]`: Item details if found, None otherwise

**Example:**
```python
item = manager.get_item_details("SKU002")
if item:
    print(f"Name: {item.name}")
    print(f"Price: ${item.price}")
    print(f"Stock: {item.quantity}")
    print(f"Category: {item.category}")
```

### `get_low_stock_items(threshold=None)`

Gets items below minimum stock level or custom threshold.

**Parameters:**
- `threshold` (Optional[int]): Custom threshold (uses item's minimum_stock if None)

**Returns:**
- `List[InventoryItem]`: Items below threshold

**Examples:**
```python
# Get items below their configured minimum stock
low_stock = manager.get_low_stock_items()
for item in low_stock:
    print(f"{item.name}: {item.quantity} (min: {item.minimum_stock})")

# Get items below custom threshold
critical = manager.get_low_stock_items(threshold=5)
```

### `get_critical_stock_items()`

Gets items with critically low stock (quantity < 5).

**Returns:**
- `List[InventoryItem]`: Items with quantity less than 5

**Example:**
```python
critical_items = manager.get_critical_stock_items()
for item in critical_items:
    print(f"URGENT: {item.name} has only {item.quantity} units left!")
```

### `get_inventory_value()`

Calculates total inventory value based on item prices.

**Returns:**
- `float`: Total value of all items in inventory

**Example:**
```python
total_value = manager.get_inventory_value()
print(f"Total inventory value: ${total_value:,.2f}")
```

### `search_items(category=None, name_pattern=None, min_price=None, max_price=None)`

Searches items by various criteria.

**Parameters:**
- `category` (Optional[str]): Filter by category
- `name_pattern` (Optional[str]): Filter by name containing pattern (case-insensitive)
- `min_price` (Optional[float]): Minimum price filter
- `max_price` (Optional[float]): Maximum price filter

**Returns:**
- `List[InventoryItem]`: Items matching search criteria

**Examples:**
```python
# Search by category
electronics = manager.search_items(category="Electronics")

# Search by name pattern
wireless_items = manager.search_items(name_pattern="wireless")

# Search by price range
affordable_items = manager.search_items(min_price=10, max_price=50)

# Multi-criteria search
premium_electronics = manager.search_items(
    category="Electronics",
    min_price=100
)
```

### `get_categories()`

Gets all unique categories in inventory.

**Returns:**
- `List[str]`: Unique categories (excluding None)

**Example:**
```python
categories = manager.get_categories()
print("Available categories:", categories)
# Output: Available categories: ['Electronics', 'Home', 'Office']
```

### `get_all_items()`

Gets all items in inventory.

**Returns:**
- `List[InventoryItem]`: All items in inventory

**Example:**
```python
all_items = manager.get_all_items()
for item in all_items:
    print(f"{item.name}: {item.quantity} units")
```

## Advanced Operations

### `bulk_update(updates)`

Performs bulk inventory updates atomically.

**Parameters:**
- `updates` (Dict[str, int]): Dictionary mapping item_id to quantity change
  - Positive values: Add stock
  - Negative values: Remove stock
  - Zero values: No operation

**Returns:**
- `Dict[str, bool]`: Success status for each item

**Raises:**
- `InvalidInputError`: If any validation fails

**Examples:**
```python
# Bulk updates
updates = {
    "SKU001": -10,   # Remove 10 units
    "SKU002": 20,    # Add 20 units
    "SKU003": 15     # Add 15 units (new item)
}

results = manager.bulk_update(updates)
for item_id, success in results.items():
    status = "✅" if success else "❌"
    print(f"{status} {item_id}")

# Atomic failure - if any operation fails, all fail
problematic_updates = {
    "SKU001": -1000,  # Would cause insufficient stock
    "SKU002": 10      # Valid operation
}
results = manager.bulk_update(problematic_updates)
# Both operations fail due to validation error
```

## Properties

### `total_items`

Gets total number of unique items in inventory.

**Returns:**
- `int`: Number of unique items

**Example:**
```python
print(f"Total unique items: {manager.total_items}")
```

### `total_quantity`

Gets total quantity across all items in inventory.

**Returns:**
- `int`: Sum of all quantities

**Example:**
```python
print(f"Total inventory quantity: {manager.total_quantity}")
```

### `history`

Gets copy of operation history for audit purposes.

**Returns:**
- `List[Tuple[datetime, InventoryOperation, str, int]]`: Operation history

**Example:**
```python
history = manager.history
for timestamp, operation, item_id, quantity in history[-5:]:
    print(f"{timestamp}: {operation.value} {item_id} ({quantity})")
```

## Special Methods

### Python Integration

The `InventoryManager` class supports Python's built-in functions and operators:

#### `len(manager)`
```python
# Get number of unique items
num_items = len(manager)
print(f"Inventory contains {num_items} different items")
```

#### `item_id in manager`
```python
# Check if item exists
if "SKU001" in manager:
    print("Item exists in inventory")
```

#### `manager[item_id]`
```python
# Direct item access
try:
    item = manager["SKU001"]
    print(f"Item: {item.name}, Stock: {item.quantity}")
except ItemNotFoundError:
    print("Item not found")
```

#### Iteration
```python
# Iterate through all items
for item in manager:
    print(f"{item.name}: {item.quantity} units @ ${item.price}")
```

#### String Representations
```python
# Simple string representation
print(str(manager))
# Output: InventoryManager(5 items, 150 total quantity)

# Detailed representation
print(repr(manager))
# Output: InventoryManager(items=5, total_quantity=150, total_value=$2450.75)
```

## Exception Handling

### Exception Hierarchy
```
InventoryError (base)
├── ItemNotFoundError
├── InsufficientStockError
└── InvalidInputError
```

### Comprehensive Error Handling Example
```python
try:
    # Various operations that might fail
    manager.add_item("", 10)  # Invalid ID
except InvalidInputError as e:
    print(f"Input validation error: {e}")

try:
    manager.remove_item("NONEXISTENT", 5)  # Item doesn't exist
except ItemNotFoundError as e:
    print(f"Item not found: {e}")

try:
    manager.remove_item("SKU001", 1000)  # Not enough stock
except InsufficientStockError as e:
    print(f"Insufficient stock: {e}")

# Catch all inventory errors
try:
    # Some operation
    pass
except InventoryError as e:
    print(f"Inventory operation failed: {e}")
```

## Thread Safety

The `InventoryManager` is fully thread-safe using `threading.RLock()`:

### Concurrent Operations Example
```python
import threading
import time

def worker_add_items(manager, item_id, quantity):
    """Worker function for adding items"""
    for _ in range(10):
        manager.add_item(item_id, quantity)
        time.sleep(0.01)

def worker_remove_items(manager, item_id, quantity):
    """Worker function for removing items"""
    for _ in range(5):
        try:
            manager.remove_item(item_id, quantity)
        except InsufficientStockError:
            pass  # Expected when stock runs low
        time.sleep(0.01)

# Create threads
manager = InventoryManager()
manager.add_item("SHARED_ITEM", 100)

threads = [
    threading.Thread(target=worker_add_items, args=(manager, "SHARED_ITEM", 5)),
    threading.Thread(target=worker_remove_items, args=(manager, "SHARED_ITEM", 10)),
]

# Start and wait for threads
for t in threads:
    t.start()
for t in threads:
    t.join()

print(f"Final stock: {manager.check_stock('SHARED_ITEM')}")
```

## Usage Examples

### Basic E-commerce Workflow
```python
# Initialize inventory manager
manager = InventoryManager()

# Add products
manager.add_item(
    "LAPTOP001", 10,
    name="Gaming Laptop",
    category="Electronics",
    price=999.99,
    minimum_stock=3
)

manager.add_item(
    "MOUSE001", 50,
    name="Wireless Mouse",
    category="Electronics",
    price=29.99,
    minimum_stock=10
)

# Process orders
try:
    manager.remove_item("LAPTOP001", 2)  # Sell 2 laptops
    print("Order processed successfully")
except InsufficientStockError as e:
    print(f"Cannot fulfill order: {e}")

# Check inventory status
print(f"Total inventory value: ${manager.get_inventory_value():,.2f}")
print(f"Total items: {len(manager)}")

# Get low stock alerts
low_stock = manager.get_low_stock_items()
if low_stock:
    print("⚠️ Low stock alerts:")
    for item in low_stock:
        print(f"  - {item.name}: {item.quantity} units")

# Search functionality
electronics = manager.search_items(category="Electronics")
print(f"Electronics in stock: {len(electronics)}")
```

### Bulk Operations for Inventory Updates
```python
# Receiving new stock
new_deliveries = {
    "LAPTOP001": 5,    # Received 5 more laptops
    "MOUSE001": 25,    # Received 25 more mice
    "KEYBOARD001": 15  # New product
}

# Process all deliveries atomically
results = manager.bulk_update(new_deliveries)
successful = sum(results.values())
print(f"Successfully processed {successful}/{len(results)} deliveries")

# End-of-day sales update
daily_sales = {
    "LAPTOP001": -3,   # Sold 3 laptops
    "MOUSE001": -12,   # Sold 12 mice
    "KEYBOARD001": -2  # Sold 2 keyboards
}

results = manager.bulk_update(daily_sales)
```

### Advanced Search and Reporting
```python
# Generate inventory report
print("📊 Inventory Report")
print("=" * 50)

# Total metrics
print(f"Total Items: {manager.total_items}")
print(f"Total Quantity: {manager.total_quantity}")
print(f"Total Value: ${manager.get_inventory_value():,.2f}")

# Category breakdown
categories = manager.get_categories()
for category in categories:
    items = manager.search_items(category=category)
    total_qty = sum(item.quantity for item in items)
    total_value = sum(item.quantity * (item.price or 0) for item in items)
    print(f"\n{category}:")
    print(f"  Items: {len(items)}")
    print(f"  Quantity: {total_qty}")
    print(f"  Value: ${total_value:,.2f}")

# Critical alerts
critical = manager.get_critical_stock_items()
if critical:
    print("\n🚨 Critical Stock Alerts:")
    for item in critical:
        print(f"  - {item.name}: {item.quantity} units")
```

## Best Practices

### 1. Error Handling
Always wrap inventory operations in try-catch blocks:
```python
try:
    manager.remove_item(item_id, quantity)
    return {"success": True}
except ItemNotFoundError:
    return {"success": False, "error": "Item not found"}
except InsufficientStockError as e:
    return {"success": False, "error": str(e)}
```

### 2. Input Validation
Validate inputs before calling methods:
```python
def safe_add_item(manager, item_id, quantity, **metadata):
    if not item_id or not isinstance(item_id, str):
        raise ValueError("Invalid item ID")
    
    if not isinstance(quantity, int) or quantity <= 0:
        raise ValueError("Quantity must be positive integer")
    
    return manager.add_item(item_id, quantity, **metadata)
```

### 3. Bulk Operations
Use bulk operations for better performance:
```python
# Instead of multiple individual operations
for item_id, qty in updates.items():
    manager.add_item(item_id, qty)

# Use bulk update
manager.bulk_update(updates)
```

### 4. Regular Monitoring
Implement regular inventory monitoring:
```python
def check_inventory_health(manager):
    """Check inventory for potential issues"""
    issues = []
    
    # Check for critical stock
    critical = manager.get_critical_stock_items()
    if critical:
        issues.append(f"{len(critical)} items with critical stock")
    
    # Check for low stock
    low_stock = manager.get_low_stock_items()
    if low_stock:
        issues.append(f"{len(low_stock)} items below minimum stock")
    
    return issues
```

## Performance Considerations

### Memory Usage
- The inventory uses in-memory storage
- For large inventories (>10,000 items), consider implementing database backend
- History is automatically trimmed to last 1000 operations

### Thread Performance
- Uses `RLock()` for thread safety
- Lock contention may occur with high concurrent access
- Consider read/write locks for high-read scenarios

### Search Performance
- Linear search for filtering operations
- For large inventories, consider indexing by category/price
- Use specific search criteria to reduce result sets

### Optimization Tips
```python
# Cache frequently accessed items
item_cache = {}

def get_item_cached(manager, item_id):
    if item_id not in item_cache:
        item_cache[item_id] = manager.get_item_details(item_id)
    return item_cache[item_id]

# Batch operations when possible
updates = {}
# ... collect multiple updates
manager.bulk_update(updates)  # Single atomic operation
```

---

## Summary

The `InventoryManager` class provides a complete, production-ready solution for inventory management in e-commerce applications. With its comprehensive feature set, robust error handling, and thread-safe operations, it can handle everything from simple stock tracking to complex multi-criteria searches and bulk operations.

Key benefits:
- **Reliability**: Comprehensive error handling and validation
- **Scalability**: Thread-safe operations for concurrent access
- **Flexibility**: Rich metadata support and search capabilities
- **Auditability**: Complete operation history and logging
- **Integration**: Python-native special methods and properties

For additional features like database persistence, advanced caching, or REST API integration, the class can be extended or wrapped with additional functionality while maintaining its core reliability and thread safety.