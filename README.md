# E-Commerce Inventory Management System

[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Thread Safe](https://img.shields.io/badge/Thread-Safe-green.svg)](https://docs.python.org/3/library/threading.html)

A robust, thread-safe inventory management system designed for e-commerce applications. This system provides comprehensive stock tracking, real-time inventory monitoring, and advanced search capabilities with full audit logging.

## 🚀 Features

- **Thread-Safe Operations** - Concurrent access support for high-traffic e-commerce sites
- **Comprehensive Error Handling** - Custom exceptions for robust error management
- **Rich Metadata Support** - Track names, categories, prices, and minimum stock levels
- **Advanced Search & Filtering** - Multi-criteria search with price ranges and categories
- **Bulk Operations** - Atomic batch updates for efficiency
- **Audit Logging** - Complete operation history for compliance and debugging
- **E-commerce Specific Features** - Low stock alerts, inventory valuation, critical stock monitoring
- **Python Integration** - Native support for `len()`, `in`, `[]`, and iteration

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage Examples](#usage-examples)
- [API Documentation](#api-documentation)
- [E-commerce Integration](#e-commerce-integration)
- [Advanced Features](#advanced-features)
- [Performance Considerations](#performance-considerations)
- [Contributing](#contributing)
- [Testing](#testing)
- [License](#license)

## 🔧 Installation

### Prerequisites

- Python 3.7 or higher
- Standard library modules (no external dependencies required)

### Basic Installation

1. **Clone or download the repository:**
```bash
git clone <repository-url>
cd ecommerce-inventory-system
```

2. **Import the module:**
```python
from InventoryManager import InventoryManager
```

### For Production Use

1. **Install in your project:**
```bash
# Copy InventoryManager.py to your project directory
cp InventoryManager.py /path/to/your/project/
```

2. **Configure logging (optional):**
```python
import logging
logging.basicConfig(level=logging.INFO)
```

## 🚀 Quick Start

```python
from InventoryManager import InventoryManager

# Create inventory manager
inventory = InventoryManager()

# Add products
inventory.add_item(
    "LAPTOP001", 10,
    name="Gaming Laptop",
    category="Electronics", 
    price=999.99,
    minimum_stock=3
)

# Check stock
stock = inventory.check_stock("LAPTOP001")
print(f"Current stock: {stock}")

# Process order
try:
    inventory.remove_item("LAPTOP001", 2)
    print("Order processed successfully!")
except InsufficientStockError as e:
    print(f"Cannot fulfill order: {e}")

# Monitor inventory health
low_stock = inventory.get_low_stock_items()
critical_stock = inventory.get_critical_stock_items()
```

## 📖 Usage Examples

### Basic Inventory Operations

```python
from InventoryManager import InventoryManager, InsufficientStockError, ItemNotFoundError

# Initialize inventory
manager = InventoryManager()

# Add diverse product catalog
products = [
    ("SKU001", 50, {"name": "Wireless Mouse", "category": "Electronics", "price": 29.99, "minimum_stock": 10}),
    ("SKU002", 25, {"name": "Mechanical Keyboard", "category": "Electronics", "price": 89.99, "minimum_stock": 5}),
    ("SKU003", 100, {"name": "USB Cable", "category": "Accessories", "price": 9.99, "minimum_stock": 20}),
]

for sku, qty, metadata in products:
    manager.add_item(sku, qty, **metadata)

print(f"Inventory loaded: {len(manager)} unique items, {manager.total_quantity} total units")
```

### E-commerce Order Processing

```python
def process_order(manager, order_items):
    """Process an e-commerce order with rollback capability."""
    
    # Validate order first
    for sku, quantity in order_items.items():
        if sku not in manager:
            raise ItemNotFoundError(f"Product {sku} not available")
        
        current_stock = manager.check_stock(sku)
        if current_stock < quantity:
            raise InsufficientStockError(
                f"Insufficient stock for {sku}. Available: {current_stock}, Requested: {quantity}"
            )
    
    # Process order using bulk operations
    order_updates = {sku: -qty for sku, qty in order_items.items()}
    results = manager.bulk_update(order_updates)
    
    # Check if all items were processed successfully
    if all(results.values()):
        print("✅ Order processed successfully!")
        return True
    else:
        failed_items = [sku for sku, success in results.items() if not success]
        print(f"❌ Order failed for items: {failed_items}")
        return False

# Example order processing
order = {"SKU001": 3, "SKU002": 1, "SKU003": 5}
try:
    process_order(manager, order)
except (ItemNotFoundError, InsufficientStockError) as e:
    print(f"Order validation failed: {e}")
```

### Inventory Monitoring & Alerts

```python
def generate_inventory_report(manager):
    """Generate comprehensive inventory health report."""
    
    print("📊 INVENTORY HEALTH REPORT")
    print("=" * 50)
    
    # Overview metrics
    total_value = manager.get_inventory_value()
    print(f"Total Items: {manager.total_items}")
    print(f"Total Quantity: {manager.total_quantity}")
    print(f"Total Value: ${total_value:,.2f}")
    
    # Category breakdown
    print("\n📁 CATEGORY BREAKDOWN:")
    categories = manager.get_categories()
    for category in categories:
        items = manager.search_items(category=category)
        cat_qty = sum(item.quantity for item in items)
        cat_value = sum(item.quantity * (item.price or 0) for item in items)
        print(f"  {category}: {len(items)} items, {cat_qty} units, ${cat_value:,.2f}")
    
    # Stock alerts
    critical = manager.get_critical_stock_items()
    low_stock = manager.get_low_stock_items()
    
    if critical:
        print("\n🚨 CRITICAL STOCK ALERTS:")
        for item in critical:
            print(f"  ⚠️  {item.name} ({item.item_id}): {item.quantity} units")
    
    if low_stock:
        print("\n📉 LOW STOCK ALERTS:")
        for item in low_stock:
            if item.quantity >= 5:  # Exclude critical items
                print(f"  📦 {item.name} ({item.item_id}): {item.quantity} units (min: {item.minimum_stock})")
    
    return {
        "total_value": total_value,
        "critical_count": len(critical),
        "low_stock_count": len(low_stock)
    }

# Generate report
report_data = generate_inventory_report(manager)
```

### Advanced Search & Analytics

```python
def product_analytics(manager):
    """Perform advanced product analytics."""
    
    # High-value items analysis
    high_value_items = manager.search_items(min_price=50)
    print(f"High-value items (>$50): {len(high_value_items)}")
    
    # Category performance
    electronics = manager.search_items(category="Electronics")
    electronics_value = sum(item.quantity * (item.price or 0) for item in electronics)
    print(f"Electronics category value: ${electronics_value:,.2f}")
    
    # Stock distribution analysis
    all_items = manager.get_all_items()
    stock_levels = [item.quantity for item in all_items]
    avg_stock = sum(stock_levels) / len(stock_levels) if stock_levels else 0
    print(f"Average stock per item: {avg_stock:.1f} units")
    
    # Price range analysis
    budget_items = manager.search_items(max_price=25)
    premium_items = manager.search_items(min_price=100)
    print(f"Budget items (<$25): {len(budget_items)}")
    print(f"Premium items (>$100): {len(premium_items)}")

product_analytics(manager)
```

## 📚 API Documentation

### Core Classes

#### `InventoryManager`

The main inventory management class providing thread-safe operations.

**Constructor:**
```python
InventoryManager() -> InventoryManager
```

### Primary Methods

#### `add_item(item_id, quantity, **metadata)`
Add items to inventory with optional metadata.

**Parameters:**
- `item_id` (str): Unique product identifier
- `quantity` (int): Number of items to add
- `**metadata`: Optional fields (name, category, price, minimum_stock)

**Example:**
```python
manager.add_item("PROD001", 50, name="Widget", category="Tools", price=19.99)
```

#### `remove_item(item_id, quantity)`
Remove items from inventory with validation.

**Raises:**
- `ItemNotFoundError`: Item doesn't exist
- `InsufficientStockError`: Not enough stock

#### `check_stock(item_id)`
Get current stock level for an item.

**Returns:** `int` - Current quantity (0 if not found)

#### `get_item_details(item_id)`
Get complete item information including metadata.

**Returns:** `InventoryItem` or `None`

### E-commerce Methods

#### `get_low_stock_items(threshold=None)`
Get items below minimum stock threshold.

#### `get_critical_stock_items()`
Get items with critically low stock (< 5 units).

#### `get_inventory_value()`
Calculate total inventory value.

#### `search_items(category=None, name_pattern=None, min_price=None, max_price=None)`
Advanced multi-criteria search.

#### `bulk_update(updates)`
Atomic bulk operations for efficiency.

### Properties

- `total_items`: Number of unique items
- `total_quantity`: Sum of all quantities  
- `history`: Operation audit trail

### Exception Classes

```python
InventoryError              # Base exception
├── ItemNotFoundError      # Item doesn't exist
├── InsufficientStockError # Not enough stock
└── InvalidInputError      # Invalid parameters
```

## 🏪 E-commerce Integration

### Integration Architecture

The InventoryManager is designed to integrate seamlessly into larger e-commerce systems:

```python
# Example e-commerce integration
class ECommerceSystem:
    def __init__(self):
        self.inventory = InventoryManager()
        self.order_service = OrderService(self.inventory)
        self.product_catalog = ProductCatalog(self.inventory)
        self.analytics_service = AnalyticsService(self.inventory)
    
    def process_customer_order(self, customer_id, items):
        return self.order_service.process_order(customer_id, items)
    
    def update_product_catalog(self, product_data):
        return self.product_catalog.sync_products(product_data)
    
    def get_business_metrics(self):
        return self.analytics_service.generate_report()
```

### Web Framework Integration

#### Flask Example

```python
from flask import Flask, request, jsonify
from InventoryManager import InventoryManager, ItemNotFoundError, InsufficientStockError

app = Flask(__name__)
inventory = InventoryManager()

@app.route('/api/inventory/<item_id>', methods=['GET'])
def get_item_stock(item_id):
    try:
        stock = inventory.check_stock(item_id)
        item_details = inventory.get_item_details(item_id)
        
        if item_details:
            return jsonify({
                'item_id': item_id,
                'stock': stock,
                'name': item_details.name,
                'price': item_details.price,
                'category': item_details.category
            })
        else:
            return jsonify({'error': 'Item not found'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/inventory/<item_id>/reserve', methods=['POST'])
def reserve_stock(item_id):
    try:
        quantity = request.json.get('quantity', 1)
        inventory.remove_item(item_id, quantity)
        
        return jsonify({
            'success': True,
            'remaining_stock': inventory.check_stock(item_id)
        })
        
    except InsufficientStockError as e:
        return jsonify({'error': str(e)}), 400
    except ItemNotFoundError as e:
        return jsonify({'error': str(e)}), 404

@app.route('/api/inventory/alerts', methods=['GET'])
def get_stock_alerts():
    critical = inventory.get_critical_stock_items()
    low_stock = inventory.get_low_stock_items()
    
    return jsonify({
        'critical_stock': [
            {'item_id': item.item_id, 'name': item.name, 'stock': item.quantity}
            for item in critical
        ],
        'low_stock': [
            {'item_id': item.item_id, 'name': item.name, 'stock': item.quantity, 'minimum': item.minimum_stock}
            for item in low_stock
        ]
    })

if __name__ == '__main__':
    app.run(debug=True)
```

#### FastAPI Example

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from InventoryManager import InventoryManager, ItemNotFoundError, InsufficientStockError

app = FastAPI(title="E-commerce Inventory API")
inventory = InventoryManager()

class AddItemRequest(BaseModel):
    item_id: str
    quantity: int
    name: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    minimum_stock: Optional[int] = 0

class ReserveStockRequest(BaseModel):
    quantity: int

@app.post("/api/inventory/items")
async def add_item(item: AddItemRequest):
    try:
        success = inventory.add_item(
            item.item_id, 
            item.quantity,
            name=item.name,
            category=item.category,
            price=item.price,
            minimum_stock=item.minimum_stock
        )
        return {"success": success, "message": f"Added {item.quantity} units of {item.item_id}"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/inventory/search")
async def search_items(
    category: Optional[str] = None,
    name_pattern: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None
):
    results = inventory.search_items(
        category=category,
        name_pattern=name_pattern,
        min_price=min_price,
        max_price=max_price
    )
    
    return {
        "results": [
            {
                "item_id": item.item_id,
                "name": item.name,
                "quantity": item.quantity,
                "price": item.price,
                "category": item.category
            }
            for item in results
        ],
        "count": len(results)
    }
```

### Database Integration

```python
# Example database synchronization
class DatabaseSync:
    def __init__(self, inventory_manager, db_connection):
        self.inventory = inventory_manager
        self.db = db_connection
    
    def sync_from_database(self):
        """Load inventory from database."""
        cursor = self.db.cursor()
        cursor.execute("SELECT item_id, quantity, name, category, price, minimum_stock FROM products")
        
        for row in cursor.fetchall():
            item_id, quantity, name, category, price, min_stock = row
            self.inventory.add_item(
                item_id, quantity,
                name=name, category=category, 
                price=price, minimum_stock=min_stock
            )
    
    def sync_to_database(self):
        """Update database with current inventory state."""
        cursor = self.db.cursor()
        
        for item in self.inventory.get_all_items():
            cursor.execute(
                "UPDATE products SET quantity = ? WHERE item_id = ?",
                (item.quantity, item.item_id)
            )
        
        self.db.commit()
```

### Microservices Architecture

```python
# Inventory microservice example
class InventoryMicroservice:
    def __init__(self):
        self.inventory = InventoryManager()
        self.message_queue = MessageQueue()
        self.cache = RedisCache()
    
    def handle_stock_reservation(self, order_event):
        """Handle stock reservation from order service."""
        try:
            for item_id, quantity in order_event['items'].items():
                self.inventory.remove_item(item_id, quantity)
            
            # Send confirmation
            self.message_queue.publish('stock.reserved', {
                'order_id': order_event['order_id'],
                'status': 'success'
            })
            
        except InsufficientStockError as e:
            # Send failure notification
            self.message_queue.publish('stock.reservation_failed', {
                'order_id': order_event['order_id'],
                'error': str(e)
            })
    
    def handle_stock_replenishment(self, supplier_event):
        """Handle stock updates from supplier system."""
        updates = supplier_event['stock_updates']
        results = self.inventory.bulk_update(updates)
        
        # Invalidate cache for updated items
        for item_id in updates.keys():
            self.cache.delete(f"stock:{item_id}")
```

## 🔧 Advanced Features

### Thread Safety in Production

```python
import threading
import time
from concurrent.futures import ThreadPoolExecutor

def stress_test_concurrency():
    """Test concurrent access patterns."""
    manager = InventoryManager()
    manager.add_item("STRESS_TEST", 1000)
    
    def worker_function(worker_id):
        for i in range(100):
            try:
                # Simulate concurrent operations
                manager.remove_item("STRESS_TEST", 1)
                time.sleep(0.001)  # Simulate processing time
                manager.add_item("STRESS_TEST", 1)
            except Exception as e:
                print(f"Worker {worker_id} error: {e}")
    
    # Run concurrent workers
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(worker_function, i) for i in range(10)]
        
        # Wait for completion
        for future in futures:
            future.result()
    
    final_stock = manager.check_stock("STRESS_TEST")
    print(f"Final stock after concurrent test: {final_stock}")

stress_test_concurrency()
```

### Custom Validation and Business Rules

```python
class ECommerceInventoryManager(InventoryManager):
    """Extended inventory manager with e-commerce business rules."""
    
    def __init__(self, max_item_quantity=10000):
        super().__init__()
        self.max_item_quantity = max_item_quantity
    
    def add_item(self, item_id, quantity, **metadata):
        # Business rule: Prevent over-stocking
        current_stock = self.check_stock(item_id)
        if current_stock + quantity > self.max_item_quantity:
            raise ValueError(f"Adding {quantity} would exceed maximum quantity limit")
        
        # Business rule: Require minimum metadata for new items
        if item_id not in self and not metadata.get('name'):
            raise ValueError("New items must have a name")
        
        return super().add_item(item_id, quantity, **metadata)
    
    def remove_item(self, item_id, quantity):
        # Business rule: Log large removals
        if quantity > 100:
            self._logger.warning(f"Large quantity removal: {item_id} - {quantity} units")
        
        return super().remove_item(item_id, quantity)
    
    def get_reorder_suggestions(self):
        """Generate automatic reorder suggestions."""
        suggestions = []
        
        for item in self.get_low_stock_items():
            if item.minimum_stock > 0:
                suggested_quantity = item.minimum_stock * 2 - item.quantity
                suggestions.append({
                    'item_id': item.item_id,
                    'name': item.name,
                    'current_stock': item.quantity,
                    'suggested_order': max(suggested_quantity, 0)
                })
        
        return suggestions
```

## ⚡ Performance Considerations

### Memory Usage Optimization

```python
def optimize_for_large_inventory():
    """Strategies for handling large inventories."""
    
    # 1. Use inventory partitioning for very large catalogs
    class PartitionedInventoryManager:
        def __init__(self, partition_size=10000):
            self.partitions = {}
            self.partition_size = partition_size
        
        def _get_partition(self, item_id):
            partition_key = hash(item_id) % self.partition_size
            if partition_key not in self.partitions:
                self.partitions[partition_key] = InventoryManager()
            return self.partitions[partition_key]
        
        def add_item(self, item_id, quantity, **metadata):
            partition = self._get_partition(item_id)
            return partition.add_item(item_id, quantity, **metadata)
    
    # 2. Implement caching for frequently accessed items
    class CachedInventoryManager(InventoryManager):
        def __init__(self, cache_size=1000):
            super().__init__()
            self.cache = {}
            self.cache_size = cache_size
        
        def check_stock(self, item_id):
            if item_id in self.cache:
                return self.cache[item_id]
            
            stock = super().check_stock(item_id)
            
            # Simple LRU-like cache management
            if len(self.cache) >= self.cache_size:
                oldest_key = next(iter(self.cache))
                del self.cache[oldest_key]
            
            self.cache[item_id] = stock
            return stock
```

### Monitoring and Metrics

```python
class InventoryMetrics:
    """Comprehensive inventory metrics and monitoring."""
    
    def __init__(self, inventory_manager):
        self.inventory = inventory_manager
        self.metrics = {
            'operations_count': 0,
            'errors_count': 0,
            'avg_response_time': 0.0
        }
    
    def track_operation(self, operation_name):
        """Decorator to track operation metrics."""
        def decorator(func):
            def wrapper(*args, **kwargs):
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    self.metrics['operations_count'] += 1
                    return result
                except Exception as e:
                    self.metrics['errors_count'] += 1
                    raise
                finally:
                    duration = time.time() - start_time
                    self._update_avg_response_time(duration)
            return wrapper
        return decorator
    
    def _update_avg_response_time(self, duration):
        """Update rolling average response time."""
        current_avg = self.metrics['avg_response_time']
        count = self.metrics['operations_count']
        
        if count == 0:
            self.metrics['avg_response_time'] = duration
        else:
            self.metrics['avg_response_time'] = (current_avg * (count - 1) + duration) / count
    
    def get_health_status(self):
        """Get system health indicators."""
        total_items = self.inventory.total_items
        critical_items = len(self.inventory.get_critical_stock_items())
        
        return {
            'status': 'healthy' if critical_items < total_items * 0.1 else 'warning',
            'total_items': total_items,
            'critical_items': critical_items,
            'error_rate': self.metrics['errors_count'] / max(self.metrics['operations_count'], 1),
            'avg_response_time': self.metrics['avg_response_time']
        }
```

## 🧪 Testing

### Running Tests

```bash
# Run the comprehensive test suite
python test_inventory_manager.py

# Expected output: All 43 tests should pass
# ✅ All tests passed!
```

### Test Coverage

The test suite includes:
- **Basic Functionality** (7 tests) - Core operations
- **Error Handling** (9 tests) - Exception scenarios  
- **E-commerce Features** (10 tests) - Business logic
- **Bulk Operations** (3 tests) - Batch processing
- **Python Integration** (5 tests) - Special methods
- **Thread Safety** (1 test) - Concurrent access
- **Edge Cases** (6 tests) - Boundary conditions
- **Logging/History** (2 tests) - Audit functionality

### Writing Custom Tests

```python
import unittest
from InventoryManager import InventoryManager, ItemNotFoundError

class CustomInventoryTests(unittest.TestCase):
    def setUp(self):
        self.manager = InventoryManager()
    
    def test_business_specific_scenario(self):
        """Test specific business scenario."""
        # Add test implementation
        self.manager.add_item("CUSTOM001", 10, name="Custom Item")
        self.assertEqual(self.manager.check_stock("CUSTOM001"), 10)
    
    def test_integration_scenario(self):
        """Test integration with other systems."""
        # Add integration test implementation
        pass

if __name__ == '__main__':
    unittest.main()
```

## 🤝 Contributing

We welcome contributions to improve the E-commerce Inventory Management System!

### Development Setup

1. **Fork and clone the repository:**
```bash
git clone https://github.com/your-username/ecommerce-inventory.git
cd ecommerce-inventory
```

2. **Set up development environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install development dependencies:**
```bash
pip install -r requirements-dev.txt
```

### Contribution Guidelines

#### Code Style
- Follow PEP 8 style guidelines
- Use type hints for all new functions
- Write comprehensive docstrings following PEP 257
- Maintain thread safety in all operations

#### Testing Requirements
- Write tests for all new features
- Ensure 100% test coverage for new code
- All tests must pass before submission
- Include integration tests for e-commerce scenarios

#### Pull Request Process

1. **Create a feature branch:**
```bash
git checkout -b feature/your-feature-name
```

2. **Make your changes:**
   - Add your implementation
   - Write comprehensive tests
   - Update documentation

3. **Verify your changes:**
```bash
python test_inventory_manager.py  # Run existing tests
python your_new_tests.py          # Run new tests
```

4. **Submit pull request:**
   - Provide clear description of changes
   - Reference any related issues
   - Include test results

#### Areas for Contribution

- **Performance Optimizations** - Caching, indexing, memory optimization
- **Database Integrations** - SQL/NoSQL database adapters
- **Web Framework Plugins** - Django, Flask, FastAPI integrations
- **Monitoring Tools** - Metrics collection, alerting systems
- **Documentation** - Examples, tutorials, API guides
- **Testing** - Edge cases, performance tests, integration tests

### Bug Reports

When reporting bugs, please include:
- Python version and environment
- Complete error traceback
- Minimal code example to reproduce
- Expected vs actual behavior

### Feature Requests

For new features, please provide:
- Clear use case description
- Proposed API design
- Impact on existing functionality
- Implementation approach

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

- **Documentation**: See this README and inline docstrings
- **Issues**: Report bugs via GitHub issues
- **Discussions**: Use GitHub discussions for questions
- **Email**: contact@example.com

## 🔄 Changelog

### Version 1.0.0 (Current)
- ✅ Initial release with core functionality
- ✅ Thread-safe operations
- ✅ Comprehensive error handling
- ✅ E-commerce specific features
- ✅ Complete test suite
- ✅ PEP 257 compliant documentation

### Roadmap

- **v1.1.0** - Database persistence layer
- **v1.2.0** - REST API framework
- **v1.3.0** - Advanced analytics and reporting
- **v2.0.0** - Distributed inventory support

---

**Built with ❤️ for e-commerce developers**

*Need help getting started? Check out our [Quick Start Guide](#quick-start) or browse the [examples](examples/) directory.*