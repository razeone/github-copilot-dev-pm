#!/usr/bin/env python3
"""
Demonstration script for the enhanced InventoryManager class.
This script shows the new features and improved error handling.
"""

from InventoryManager import (
    InventoryManager, 
    ItemNotFoundError, 
    InsufficientStockError, 
    InvalidInputError
)


def main():
    """Demonstrate the enhanced InventoryManager functionality."""
    print("🛍️  Enhanced InventoryManager Demo")
    print("=" * 50)
    
    # Create inventory manager
    manager = InventoryManager()
    
    # Add items with metadata
    print("\n📦 Adding items with metadata...")
    manager.add_item("SKU001", 100, name="Gaming Laptop", category="Electronics", price=999.99, minimum_stock=10)
    manager.add_item("SKU002", 50, name="Wireless Mouse", category="Electronics", price=29.99, minimum_stock=5)
    manager.add_item("SKU003", 25, name="Coffee Mug", category="Home", price=12.99, minimum_stock=3)
    manager.add_item("SKU004", 2, name="Designer Chair", category="Furniture", price=299.99, minimum_stock=5)
    
    print(f"✅ Added {len(manager)} items")
    print(f"📊 Total inventory value: ${manager.get_inventory_value():.2f}")
    
    # Demonstrate search functionality
    print("\n🔍 Searching items...")
    electronics = manager.search_items(category="Electronics")
    print(f"Electronics items: {len(electronics)}")
    for item in electronics:
        print(f"  - {item.name}: {item.quantity} units @ ${item.price}")
    
    # Check low stock items
    print("\n⚠️  Low stock alerts...")
    low_stock = manager.get_low_stock_items()
    for item in low_stock:
        print(f"  - {item.name}: {item.quantity} units (minimum: {item.minimum_stock})")
    
    # Check critical stock items (quantity < 5)
    print("\n🚨 Critical stock alerts (quantity < 5)...")
    critical_stock = manager.get_critical_stock_items()
    if critical_stock:
        for item in critical_stock:
            print(f"  - URGENT: {item.name}: {item.quantity} units left!")
    else:
        print("  ✅ No items with critical stock levels")
    
    # Demonstrate bulk operations
    print("\n📦 Bulk update operations...")
    bulk_updates = {
        "SKU001": -5,   # Remove 5 laptops
        "SKU002": 20,   # Add 20 mice
        "SKU005": 15    # Add new item
    }
    
    try:
        results = manager.bulk_update(bulk_updates)
        print("Bulk update results:")
        for item_id, success in results.items():
            status = "✅" if success else "❌"
            print(f"  {status} {item_id}")
    except Exception as e:
        print(f"❌ Bulk update failed: {e}")
    
    # Demonstrate error handling
    print("\n🚨 Error handling demonstration...")
    
    try:
        manager.remove_item("SKU999", 10)
    except ItemNotFoundError as e:
        print(f"✅ Caught ItemNotFoundError: {e}")
    
    try:
        manager.remove_item("SKU001", 1000)
    except InsufficientStockError as e:
        print(f"✅ Caught InsufficientStockError: {e}")
    
    try:
        manager.add_item("", 10)
    except InvalidInputError as e:
        print(f"✅ Caught InvalidInputError: {e}")
    
    # Demonstrate special methods
    print("\n🔧 Special methods demonstration...")
    print(f"String representation: {manager}")
    print(f"Detailed representation: {repr(manager)}")
    print(f"'SKU001' in inventory: {'SKU001' in manager}")
    print(f"Total items using len(): {len(manager)}")
    
    # Access item details
    print("\n📋 Item details...")
    try:
        laptop = manager["SKU001"]
        print(f"Laptop details: {laptop.name}, Stock: {laptop.quantity}, Price: ${laptop.price}")
    except ItemNotFoundError as e:
        print(f"❌ {e}")
    
    # Show all categories
    print(f"\n📂 Available categories: {manager.get_categories()}")
    
    print("\n✨ Demo completed successfully!")


if __name__ == "__main__":
    main()