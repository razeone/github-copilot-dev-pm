#!/usr/bin/env python3
"""
Comprehensive test suite for the enhanced InventoryManager class.

This test suite covers:
- Basic functionality
- Error handling and edge cases
- Thread safety
- Input validation
- E-commerce specific features
- Performance scenarios
"""

import unittest
import threading
import time
from datetime import datetime
from unittest.mock import patch, MagicMock

from InventoryManager import (
    InventoryManager,
    InventoryItem,
    InventoryOperation,
    ItemNotFoundError,
    InsufficientStockError,
    InvalidInputError,
    InventoryError
)


class TestInventoryManagerBasicFunctionality(unittest.TestCase):
    """Test basic inventory operations."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.manager = InventoryManager()
    
    def test_initialization(self):
        """Test inventory manager initialization."""
        self.assertEqual(len(self.manager), 0)
        self.assertEqual(self.manager.total_items, 0)
        self.assertEqual(self.manager.total_quantity, 0)
        self.assertEqual(self.manager.get_inventory_value(), 0.0)
        self.assertIsInstance(self.manager.history, list)
    
    def test_add_item_basic(self):
        """Test basic item addition."""
        result = self.manager.add_item("TEST001", 10)
        
        self.assertTrue(result)
        self.assertEqual(self.manager.check_stock("TEST001"), 10)
        self.assertEqual(len(self.manager), 1)
        self.assertEqual(self.manager.total_quantity, 10)
    
    def test_add_item_with_metadata(self):
        """Test adding item with full metadata."""
        result = self.manager.add_item(
            "TEST002", 5,
            name="Test Product",
            category="Test Category",
            price=29.99,
            minimum_stock=2
        )
        
        self.assertTrue(result)
        item = self.manager.get_item_details("TEST002")
        self.assertIsNotNone(item)
        self.assertEqual(item.name, "Test Product")
        self.assertEqual(item.category, "Test Category")
        self.assertEqual(item.price, 29.99)
        self.assertEqual(item.minimum_stock, 2)
        self.assertEqual(item.quantity, 5)
    
    def test_add_existing_item(self):
        """Test adding to existing item increases quantity."""
        self.manager.add_item("TEST003", 10)
        self.manager.add_item("TEST003", 5)
        
        self.assertEqual(self.manager.check_stock("TEST003"), 15)
        self.assertEqual(len(self.manager), 1)  # Still only one unique item
    
    def test_remove_item_basic(self):
        """Test basic item removal."""
        self.manager.add_item("TEST004", 10)
        result = self.manager.remove_item("TEST004", 3)
        
        self.assertTrue(result)
        self.assertEqual(self.manager.check_stock("TEST004"), 7)
    
    def test_remove_item_complete(self):
        """Test removing all quantity removes item completely."""
        self.manager.add_item("TEST005", 5)
        self.manager.remove_item("TEST005", 5)
        
        self.assertEqual(self.manager.check_stock("TEST005"), 0)
        self.assertEqual(len(self.manager), 0)
        self.assertNotIn("TEST005", self.manager)
    
    def test_check_stock_nonexistent(self):
        """Test checking stock of non-existent item returns 0."""
        self.assertEqual(self.manager.check_stock("NONEXISTENT"), 0)


class TestInventoryManagerErrorHandling(unittest.TestCase):
    """Test error handling and edge cases."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.manager = InventoryManager()
    
    def test_add_item_invalid_id_empty(self):
        """Test adding item with empty ID raises error."""
        with self.assertRaises(InvalidInputError):
            self.manager.add_item("", 10)
    
    def test_add_item_invalid_id_whitespace(self):
        """Test adding item with whitespace-only ID raises error."""
        with self.assertRaises(InvalidInputError):
            self.manager.add_item("   ", 10)
    
    def test_add_item_invalid_id_type(self):
        """Test adding item with non-string ID raises error."""
        with self.assertRaises(InvalidInputError):
            self.manager.add_item(123, 10)
        
        with self.assertRaises(InvalidInputError):
            self.manager.add_item(None, 10)
    
    def test_add_item_negative_quantity(self):
        """Test adding negative quantity raises error."""
        with self.assertRaises(InvalidInputError):
            self.manager.add_item("TEST", -5)
    
    def test_add_item_invalid_quantity_type(self):
        """Test adding item with invalid quantity type raises error."""
        with self.assertRaises(InvalidInputError):
            self.manager.add_item("TEST", "not_a_number")
        
        with self.assertRaises(InvalidInputError):
            self.manager.add_item("TEST", None)
    
    def test_add_item_float_quantity(self):
        """Test adding float quantity that's not whole number raises error."""
        with self.assertRaises(InvalidInputError):
            self.manager.add_item("TEST", 10.5)
    
    def test_remove_item_not_found(self):
        """Test removing non-existent item raises error."""
        with self.assertRaises(ItemNotFoundError) as context:
            self.manager.remove_item("NONEXISTENT", 5)
        
        self.assertIn("NONEXISTENT", str(context.exception))
    
    def test_remove_item_insufficient_stock(self):
        """Test removing more than available raises error."""
        self.manager.add_item("TEST", 5)
        
        with self.assertRaises(InsufficientStockError) as context:
            self.manager.remove_item("TEST", 10)
        
        self.assertIn("Available: 5", str(context.exception))
        self.assertIn("Requested: 10", str(context.exception))
    
    def test_check_stock_invalid_id(self):
        """Test checking stock with invalid ID raises error."""
        with self.assertRaises(InvalidInputError):
            self.manager.check_stock("")
        
        with self.assertRaises(InvalidInputError):
            self.manager.check_stock(123)


class TestInventoryManagerEcommerceFunctions(unittest.TestCase):
    """Test e-commerce specific functionality."""
    
    def setUp(self):
        """Set up test fixtures with sample data."""
        self.manager = InventoryManager()
        
        # Add sample items
        self.manager.add_item("LAPTOP001", 10, name="Gaming Laptop", 
                             category="Electronics", price=999.99, minimum_stock=5)
        self.manager.add_item("MOUSE001", 25, name="Wireless Mouse", 
                             category="Electronics", price=29.99, minimum_stock=10)
        self.manager.add_item("CHAIR001", 3, name="Office Chair", 
                             category="Furniture", price=199.99, minimum_stock=5)
        self.manager.add_item("MUG001", 1, name="Coffee Mug", 
                             category="Home", price=12.99, minimum_stock=3)
    
    def test_get_low_stock_items(self):
        """Test getting items below minimum stock."""
        low_stock = self.manager.get_low_stock_items()
        
        # CHAIR001 (3 < 5) and MUG001 (1 < 3) should be low stock
        self.assertEqual(len(low_stock), 2)
        item_ids = [item.item_id for item in low_stock]
        self.assertIn("CHAIR001", item_ids)
        self.assertIn("MUG001", item_ids)
    
    def test_get_low_stock_items_custom_threshold(self):
        """Test getting items below custom threshold."""
        low_stock = self.manager.get_low_stock_items(threshold=15)
        
        # All items except MOUSE001 (25) should be below 15
        self.assertEqual(len(low_stock), 3)
        item_ids = [item.item_id for item in low_stock]
        self.assertNotIn("MOUSE001", item_ids)
    
    def test_get_critical_stock_items(self):
        """Test getting items with quantity < 5."""
        critical_stock = self.manager.get_critical_stock_items()
        
        # CHAIR001 (3) and MUG001 (1) should be critical
        self.assertEqual(len(critical_stock), 2)
        item_ids = [item.item_id for item in critical_stock]
        self.assertIn("CHAIR001", item_ids)
        self.assertIn("MUG001", item_ids)
    
    def test_get_inventory_value(self):
        """Test calculating total inventory value."""
        expected_value = (10 * 999.99) + (25 * 29.99) + (3 * 199.99) + (1 * 12.99)
        actual_value = self.manager.get_inventory_value()
        
        self.assertAlmostEqual(actual_value, expected_value, places=2)
    
    def test_search_items_by_category(self):
        """Test searching items by category."""
        electronics = self.manager.search_items(category="Electronics")
        
        self.assertEqual(len(electronics), 2)
        item_ids = [item.item_id for item in electronics]
        self.assertIn("LAPTOP001", item_ids)
        self.assertIn("MOUSE001", item_ids)
    
    def test_search_items_by_name_pattern(self):
        """Test searching items by name pattern."""
        wireless_items = self.manager.search_items(name_pattern="wireless")
        
        self.assertEqual(len(wireless_items), 1)
        self.assertEqual(wireless_items[0].item_id, "MOUSE001")
    
    def test_search_items_by_price_range(self):
        """Test searching items by price range."""
        affordable_items = self.manager.search_items(min_price=10, max_price=50)
        
        self.assertEqual(len(affordable_items), 2)
        item_ids = [item.item_id for item in affordable_items]
        self.assertIn("MOUSE001", item_ids)
        self.assertIn("MUG001", item_ids)
    
    def test_search_items_multiple_criteria(self):
        """Test searching with multiple criteria."""
        results = self.manager.search_items(
            category="Electronics",
            max_price=100
        )
        
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].item_id, "MOUSE001")
    
    def test_get_categories(self):
        """Test getting unique categories."""
        categories = self.manager.get_categories()
        
        expected_categories = ["Electronics", "Furniture", "Home"]
        self.assertEqual(sorted(categories), sorted(expected_categories))
    
    def test_get_all_items(self):
        """Test getting all items."""
        all_items = self.manager.get_all_items()
        
        self.assertEqual(len(all_items), 4)
        item_ids = [item.item_id for item in all_items]
        expected_ids = ["LAPTOP001", "MOUSE001", "CHAIR001", "MUG001"]
        self.assertEqual(sorted(item_ids), sorted(expected_ids))


class TestInventoryManagerBulkOperations(unittest.TestCase):
    """Test bulk operations and atomic transactions."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = InventoryManager()
        self.manager.add_item("ITEM001", 10)
        self.manager.add_item("ITEM002", 5)
    
    def test_bulk_update_success(self):
        """Test successful bulk update."""
        updates = {
            "ITEM001": -3,  # Remove 3
            "ITEM002": 5,   # Add 5
            "ITEM003": 15   # Add new item
        }
        
        results = self.manager.bulk_update(updates)
        
        # All operations should succeed
        self.assertTrue(all(results.values()))
        
        # Check final quantities
        self.assertEqual(self.manager.check_stock("ITEM001"), 7)
        self.assertEqual(self.manager.check_stock("ITEM002"), 10)
        self.assertEqual(self.manager.check_stock("ITEM003"), 15)
    
    def test_bulk_update_validation_failure(self):
        """Test bulk update with validation failure."""
        updates = {
            "ITEM001": -15,  # Would cause insufficient stock
            "ITEM002": 5
        }
        
        results = self.manager.bulk_update(updates)
        
        # All operations should fail due to validation
        self.assertTrue(all(not success for success in results.values()))
        
        # Original quantities should be unchanged
        self.assertEqual(self.manager.check_stock("ITEM001"), 10)
        self.assertEqual(self.manager.check_stock("ITEM002"), 5)
    
    def test_bulk_update_invalid_input(self):
        """Test bulk update with invalid input types."""
        with self.assertRaises(InvalidInputError):
            self.manager.bulk_update("not_a_dict")


class TestInventoryManagerSpecialMethods(unittest.TestCase):
    """Test Python special methods and integration."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = InventoryManager()
        self.manager.add_item("TEST001", 10, name="Test Item", price=25.00)
    
    def test_len(self):
        """Test __len__ method."""
        self.assertEqual(len(self.manager), 1)
        
        self.manager.add_item("TEST002", 5)
        self.assertEqual(len(self.manager), 2)
    
    def test_contains(self):
        """Test __contains__ method."""
        self.assertIn("TEST001", self.manager)
        self.assertNotIn("NONEXISTENT", self.manager)
        self.assertNotIn(123, self.manager)  # Invalid type
    
    def test_getitem(self):
        """Test __getitem__ method."""
        item = self.manager["TEST001"]
        self.assertEqual(item.item_id, "TEST001")
        self.assertEqual(item.quantity, 10)
        
        with self.assertRaises(ItemNotFoundError):
            _ = self.manager["NONEXISTENT"]
        
        with self.assertRaises(InvalidInputError):
            _ = self.manager[123]
    
    def test_iter(self):
        """Test __iter__ method."""
        self.manager.add_item("TEST002", 5)
        
        items = list(self.manager)
        self.assertEqual(len(items), 2)
        
        item_ids = [item.item_id for item in items]
        self.assertIn("TEST001", item_ids)
        self.assertIn("TEST002", item_ids)
    
    def test_str_repr(self):
        """Test string representations."""
        str_repr = str(self.manager)
        self.assertIn("InventoryManager", str_repr)
        self.assertIn("1 items", str_repr)
        
        repr_str = repr(self.manager)
        self.assertIn("InventoryManager", repr_str)
        self.assertIn("total_value=$250.00", repr_str)  # 10 units * $25.00 = $250.00


class TestInventoryManagerThreadSafety(unittest.TestCase):
    """Test thread safety of inventory operations."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = InventoryManager()
        self.manager.add_item("THREAD_TEST", 1000)
        self.results = []
        self.errors = []
    
    def worker_add_items(self, item_id, quantity, iterations):
        """Worker function for adding items."""
        try:
            for _ in range(iterations):
                self.manager.add_item(item_id, quantity)
                time.sleep(0.001)  # Small delay to increase chance of race conditions
        except Exception as e:
            self.errors.append(e)
    
    def worker_remove_items(self, item_id, quantity, iterations):
        """Worker function for removing items."""
        try:
            for _ in range(iterations):
                try:
                    self.manager.remove_item(item_id, quantity)
                except InsufficientStockError:
                    pass  # Expected when stock runs low
                time.sleep(0.001)
        except Exception as e:
            self.errors.append(e)
    
    def test_concurrent_operations(self):
        """Test concurrent add/remove operations."""
        # Create multiple threads
        threads = []
        
        # Add threads
        for i in range(3):
            t = threading.Thread(
                target=self.worker_add_items,
                args=(f"CONCURRENT_{i}", 5, 10)
            )
            threads.append(t)
        
        # Remove threads
        for i in range(2):
            t = threading.Thread(
                target=self.worker_remove_items,
                args=("THREAD_TEST", 10, 20)
            )
            threads.append(t)
        
        # Start all threads
        for t in threads:
            t.start()
        
        # Wait for completion
        for t in threads:
            t.join()
        
        # Check for errors
        self.assertEqual(len(self.errors), 0, f"Thread safety errors: {self.errors}")
        
        # Verify final state is consistent
        final_stock = self.manager.check_stock("THREAD_TEST")
        self.assertGreaterEqual(final_stock, 0)


class TestInventoryManagerEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = InventoryManager()
    
    def test_zero_quantity_operations(self):
        """Test operations with zero quantities."""
        # Adding zero should work but not change anything
        self.manager.add_item("ZERO_TEST", 10)
        initial_stock = self.manager.check_stock("ZERO_TEST")
        
        self.manager.add_item("ZERO_TEST", 0)
        self.assertEqual(self.manager.check_stock("ZERO_TEST"), initial_stock)
    
    def test_large_quantities(self):
        """Test operations with very large quantities."""
        large_qty = 999999999
        self.manager.add_item("LARGE_TEST", large_qty)
        
        self.assertEqual(self.manager.check_stock("LARGE_TEST"), large_qty)
        
        # Test removal - use exact division to avoid rounding issues
        remove_qty = 499999999
        self.manager.remove_item("LARGE_TEST", remove_qty)
        expected_remaining = large_qty - remove_qty
        self.assertEqual(self.manager.check_stock("LARGE_TEST"), expected_remaining)
    
    def test_unicode_item_ids(self):
        """Test item IDs with unicode characters."""
        unicode_id = "测试物品_123_🛍️"
        self.manager.add_item(unicode_id, 5)
        
        self.assertEqual(self.manager.check_stock(unicode_id), 5)
        self.assertIn(unicode_id, self.manager)
    
    def test_very_long_item_id(self):
        """Test very long item IDs."""
        long_id = "A" * 1000
        self.manager.add_item(long_id, 1)
        
        self.assertEqual(self.manager.check_stock(long_id), 1)
    
    def test_float_quantities_that_are_integers(self):
        """Test float quantities that represent whole numbers."""
        self.manager.add_item("FLOAT_TEST", 10.0)  # Should work
        self.assertEqual(self.manager.check_stock("FLOAT_TEST"), 10)
        
        self.manager.remove_item("FLOAT_TEST", 5.0)  # Should work
        self.assertEqual(self.manager.check_stock("FLOAT_TEST"), 5)
    
    def test_metadata_edge_cases(self):
        """Test edge cases in metadata handling."""
        # None values in metadata
        self.manager.add_item("META_TEST", 5, 
                             name=None, category=None, price=None)
        
        item = self.manager.get_item_details("META_TEST")
        self.assertIsNone(item.name)
        self.assertIsNone(item.category)
        self.assertIsNone(item.price)
        
        # Empty strings
        self.manager.add_item("META_TEST2", 3,
                             name="", category="", price=0.0)
        
        item2 = self.manager.get_item_details("META_TEST2")
        self.assertEqual(item2.name, "")
        self.assertEqual(item2.category, "")
        self.assertEqual(item2.price, 0.0)


class TestInventoryManagerLoggingAndHistory(unittest.TestCase):
    """Test logging and history functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = InventoryManager()
    
    def test_operation_history(self):
        """Test that operations are recorded in history."""
        initial_history_length = len(self.manager.history)
        
        self.manager.add_item("HISTORY_TEST", 10)
        self.manager.remove_item("HISTORY_TEST", 3)
        
        history = self.manager.history
        self.assertEqual(len(history), initial_history_length + 2)
        
        # Check last two operations
        recent_ops = history[-2:]
        
        # First operation should be ADD
        self.assertEqual(recent_ops[0][1], InventoryOperation.ADD)
        self.assertEqual(recent_ops[0][2], "HISTORY_TEST")
        self.assertEqual(recent_ops[0][3], 10)
        
        # Second operation should be REMOVE
        self.assertEqual(recent_ops[1][1], InventoryOperation.REMOVE)
        self.assertEqual(recent_ops[1][2], "HISTORY_TEST")
        self.assertEqual(recent_ops[1][3], 3)
    
    @patch('InventoryManager.logging.getLogger')
    def test_logging_calls(self, mock_get_logger):
        """Test that logging is called appropriately."""
        mock_logger = MagicMock()
        mock_get_logger.return_value = mock_logger
        
        manager = InventoryManager()
        manager.add_item("LOG_TEST", 5)
        
        # Verify logger was called
        mock_logger.info.assert_called()


def run_all_tests():
    """Run all test suites with detailed output."""
    
    # Test suites
    test_suites = [
        TestInventoryManagerBasicFunctionality,
        TestInventoryManagerErrorHandling,
        TestInventoryManagerEcommerceFunctions,
        TestInventoryManagerBulkOperations,
        TestInventoryManagerSpecialMethods,
        TestInventoryManagerThreadSafety,
        TestInventoryManagerEdgeCases,
        TestInventoryManagerLoggingAndHistory
    ]
    
    # Run tests
    total_tests = 0
    total_failures = 0
    total_errors = 0
    
    print("🧪 Running Comprehensive InventoryManager Test Suite")
    print("=" * 60)
    
    for suite_class in test_suites:
        print(f"\n📋 Running {suite_class.__name__}...")
        
        suite = unittest.TestLoader().loadTestsFromTestCase(suite_class)
        runner = unittest.TextTestRunner(verbosity=1)
        result = runner.run(suite)
        
        total_tests += result.testsRun
        total_failures += len(result.failures)
        total_errors += len(result.errors)
        
        if result.failures:
            print(f"❌ Failures in {suite_class.__name__}:")
            for test, trace in result.failures:
                print(f"  - {test}: {trace}")
        
        if result.errors:
            print(f"🚨 Errors in {suite_class.__name__}:")
            for test, trace in result.errors:
                print(f"  - {test}: {trace}")
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary:")
    print(f"  Total Tests: {total_tests}")
    print(f"  Failures: {total_failures}")
    print(f"  Errors: {total_errors}")
    
    if total_failures == 0 and total_errors == 0:
        print("✅ All tests passed!")
        return True
    else:
        print("❌ Some tests failed!")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)