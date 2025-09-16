from typing import Dict, Optional, List, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
import logging
import threading
from enum import Enum


# Custom Exception Classes
class InventoryError(Exception):
    """Base exception for inventory-related errors."""
    pass


class ItemNotFoundError(InventoryError):
    """Raised when an item is not found in inventory."""
    pass


class InsufficientStockError(InventoryError):
    """Raised when there's insufficient stock for an operation."""
    pass


class InvalidInputError(InventoryError):
    """Raised when invalid input is provided."""
    pass


# Enums
class InventoryOperation(Enum):
    """Enumeration of inventory operations for logging."""
    ADD = "add"
    REMOVE = "remove"
    UPDATE = "update"


@dataclass
class InventoryItem:
    """
    Represents an inventory item with metadata.
    
    Attributes:
        item_id: Unique identifier for the item
        quantity: Current stock quantity
        name: Human-readable name of the item
        category: Category classification
        price: Unit price of the item
        minimum_stock: Minimum stock level before alert
        last_updated: Timestamp of last modification
    """
    item_id: str
    quantity: int
    name: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    minimum_stock: int = 0
    last_updated: datetime = field(default_factory=datetime.now)


class InventoryManager:
    """
    A comprehensive inventory management system for e-commerce applications.
    
    This class provides thread-safe operations for managing product inventory,
    including adding, removing, and querying stock levels with comprehensive
    error handling and audit logging.
    
    Attributes:
        _inventory: Dictionary mapping item IDs to InventoryItem objects
        _lock: Thread lock for ensuring thread safety
        _history: List of inventory operations for audit trail
        _logger: Logger instance for operation logging
    """
    
    def __init__(self) -> None:
        """
        Initialize an empty inventory with thread safety and logging.
        """
        self._inventory: Dict[str, InventoryItem] = {}
        self._lock = threading.RLock()  # Reentrant lock for thread safety
        self._history: List[Tuple[datetime, InventoryOperation, str, int]] = []
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
        # Configure logger if not already configured
        if not self._logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self._logger.addHandler(handler)
            self._logger.setLevel(logging.INFO)

    def add_item(self, item_id: str, quantity: int, **metadata: Any) -> bool:
        """
        Add items to inventory with comprehensive validation and metadata support.
        
        Args:
            item_id: Unique identifier for the item (non-empty string)
            quantity: Number of items to add (must be positive)
            **metadata: Additional item metadata (name, category, price, minimum_stock)
            
        Returns:
            bool: True if operation successful
            
        Raises:
            InvalidInputError: If item_id is empty or quantity is negative
            TypeError: If inputs are of wrong type
            
        Example:
            manager.add_item("SKU123", 50, name="Widget", category="Electronics", price=29.99)
        """
        self._validate_inputs(item_id, quantity)
        
        with self._lock:
            if item_id in self._inventory:
                # Update existing item
                self._inventory[item_id].quantity += quantity
                self._inventory[item_id].last_updated = datetime.now()
                
                # Update metadata if provided
                for key, value in metadata.items():
                    if hasattr(self._inventory[item_id], key):
                        setattr(self._inventory[item_id], key, value)
            else:
                # Create new item
                self._inventory[item_id] = InventoryItem(
                    item_id=item_id,
                    quantity=quantity,
                    name=metadata.get('name'),
                    category=metadata.get('category'),
                    price=metadata.get('price'),
                    minimum_stock=metadata.get('minimum_stock', 0)
                )
            
            self._log_operation(InventoryOperation.ADD, item_id, quantity)
            return True

    def remove_item(self, item_id: str, quantity: int) -> bool:
        """
        Remove items from inventory with proper error handling.
        
        Args:
            item_id: Unique identifier for the item
            quantity: Number of items to remove (must be positive)
            
        Returns:
            bool: True if operation successful
            
        Raises:
            InvalidInputError: If item_id is empty or quantity is negative
            ItemNotFoundError: If item is not found in inventory
            InsufficientStockError: If insufficient stock available
            
        Example:
            manager.remove_item("SKU123", 10)
        """
        self._validate_inputs(item_id, quantity)
        
        with self._lock:
            if item_id not in self._inventory:
                raise ItemNotFoundError(f"Item '{item_id}' not found in inventory")
            
            current_stock = self._inventory[item_id].quantity
            if current_stock < quantity:
                raise InsufficientStockError(
                    f"Insufficient stock for '{item_id}'. "
                    f"Available: {current_stock}, Requested: {quantity}"
                )
            
            self._inventory[item_id].quantity -= quantity
            self._inventory[item_id].last_updated = datetime.now()
            
            # Remove item completely if quantity reaches zero
            if self._inventory[item_id].quantity == 0:
                del self._inventory[item_id]
            
            self._log_operation(InventoryOperation.REMOVE, item_id, quantity)
            return True

    def check_stock(self, item_id: str) -> int:
        """
        Get current stock level for an item.
        
        Args:
            item_id: Unique identifier for the item
            
        Returns:
            int: Current stock quantity (0 if item not found)
            
        Raises:
            InvalidInputError: If item_id is not a valid string
            
        Example:
            stock = manager.check_stock("SKU123")
        """
        if not isinstance(item_id, str) or not item_id.strip():
            raise InvalidInputError("Item ID must be a non-empty string")
        
        with self._lock:
            if item_id not in self._inventory:
                return 0
            return self._inventory[item_id].quantity

    def get_item_details(self, item_id: str) -> Optional[InventoryItem]:
        """
        Get complete item details including metadata.
        
        Args:
            item_id: Unique identifier for the item
            
        Returns:
            InventoryItem or None: Item details if found, None otherwise
        """
        if not isinstance(item_id, str) or not item_id.strip():
            raise InvalidInputError("Item ID must be a non-empty string")
        
        with self._lock:
            return self._inventory.get(item_id)

    def get_low_stock_items(self, threshold: Optional[int] = None) -> List[InventoryItem]:
        """
        Get items below minimum stock level or custom threshold.
        
        Args:
            threshold: Custom threshold (uses item's minimum_stock if None)
            
        Returns:
            List[InventoryItem]: Items below threshold
        """
        with self._lock:
            low_stock_items = []
            for item in self._inventory.values():
                check_threshold = threshold if threshold is not None else item.minimum_stock
                if item.quantity <= check_threshold:
                    low_stock_items.append(item)
            return low_stock_items

    def get_critical_stock_items(self) -> List[InventoryItem]:
        """
        Get items with critically low stock (quantity less than 5).
        
        This method specifically identifies items that need immediate attention
        due to very low stock levels, regardless of their configured minimum_stock.
        
        Returns:
            List[InventoryItem]: Items with quantity less than 5
            
        Example:
            critical_items = manager.get_critical_stock_items()
            for item in critical_items:
                print(f"URGENT: {item.name} has only {item.quantity} units left!")
        """
        with self._lock:
            return [item for item in self._inventory.values() if item.quantity < 5]

    def get_inventory_value(self) -> float:
        """
        Calculate total inventory value based on item prices.
        
        Returns:
            float: Total value of all items in inventory
        """
        with self._lock:
            return sum(
                item.quantity * (item.price or 0.0)
                for item in self._inventory.values()
            )

    def search_items(self, 
                    category: Optional[str] = None,
                    name_pattern: Optional[str] = None,
                    min_price: Optional[float] = None,
                    max_price: Optional[float] = None) -> List[InventoryItem]:
        """
        Search items by various criteria.
        
        Args:
            category: Filter by category
            name_pattern: Filter by name containing pattern (case-insensitive)
            min_price: Minimum price filter
            max_price: Maximum price filter
            
        Returns:
            List[InventoryItem]: Items matching search criteria
        """
        with self._lock:
            results = list(self._inventory.values())
            
            if category:
                results = [item for item in results if item.category == category]
            
            if name_pattern:
                pattern = name_pattern.lower()
                results = [
                    item for item in results 
                    if item.name and pattern in item.name.lower()
                ]
            
            if min_price is not None:
                results = [
                    item for item in results 
                    if item.price is not None and item.price >= min_price
                ]
            
            if max_price is not None:
                results = [
                    item for item in results 
                    if item.price is not None and item.price <= max_price
                ]
            
            return results

    def bulk_update(self, updates: Dict[str, int]) -> Dict[str, bool]:
        """
        Perform bulk inventory updates atomically.
        
        Args:
            updates: Dictionary mapping item_id to quantity change
                    (positive for add, negative for remove)
            
        Returns:
            Dict[str, bool]: Success status for each item
            
        Raises:
            InvalidInputError: If any validation fails
        """
        if not isinstance(updates, dict):
            raise InvalidInputError("Updates must be a dictionary")
        
        with self._lock:
            # Validate all operations first
            validation_error = self._validate_bulk_updates(updates)
            if validation_error:
                return dict.fromkeys(updates, False)
            
            # Perform all operations
            return self._execute_bulk_updates(updates)

    def _validate_bulk_updates(self, updates: Dict[str, int]) -> Optional[str]:
        """Validate all bulk update operations before execution.

        Performs comprehensive validation of all pending bulk operations to ensure
        they can be executed successfully. Checks for valid item IDs, proper
        quantity types, and sufficient stock for removal operations.

        Args:
            updates: Dictionary mapping item_id to quantity change where
                    positive values indicate additions and negative values
                    indicate removals.

        Returns:
            Error message string if any validation fails, None if all
            operations are valid and can be executed safely.

        Note:
            This method is called internally by bulk_update() to validate
            all operations atomically before any changes are made.
        """
        for item_id, quantity_change in updates.items():
            try:
                self._validate_item_id(item_id)
                if not isinstance(quantity_change, (int, float)):
                    raise InvalidInputError(f"Quantity change for {item_id} must be a number")
                
                # Check for sufficient stock on removals
                if quantity_change < 0:
                    if item_id not in self._inventory:
                        raise ItemNotFoundError(f"Item '{item_id}' not found")
                    if self._inventory[item_id].quantity < abs(quantity_change):
                        raise InsufficientStockError(
                            f"Insufficient stock for {item_id}. "
                            f"Available: {self._inventory[item_id].quantity}, "
                            f"Requested: {abs(quantity_change)}"
                        )
            except Exception as e:
                self._logger.error(f"Bulk update validation failed: {e}")
                return str(e)
        return None

    def _execute_bulk_updates(self, updates: Dict[str, int]) -> Dict[str, bool]:
        """Execute validated bulk update operations.

        Performs the actual inventory updates after validation has passed.
        Iterates through all updates and applies them using the standard
        add_item and remove_item methods, ensuring logging and history
        tracking are maintained.

        Args:
            updates: Dictionary mapping item_id to quantity change where
                    positive values are added and negative values are removed.
                    Must have been previously validated.

        Returns:
            Dictionary mapping each item_id to boolean success status.
            True indicates successful operation, False indicates failure.

        Note:
            This method assumes all operations have been pre-validated.
            Individual operation failures are logged but don't stop the
            remaining operations from being attempted.
        """
        results = {}
        for item_id, quantity_change in updates.items():
            try:
                if quantity_change > 0:
                    self.add_item(item_id, quantity_change)
                elif quantity_change < 0:
                    self.remove_item(item_id, abs(quantity_change))
                # quantity_change == 0 is a no-op
                
                results[item_id] = True
            except Exception as e:
                self._logger.error(f"Bulk update failed for {item_id}: {e}")
                results[item_id] = False
        return results

    def get_all_items(self) -> List[InventoryItem]:
        """
        Get all items in inventory.
        
        Returns:
            List[InventoryItem]: All items in inventory
        """
        with self._lock:
            return list(self._inventory.values())

    def get_categories(self) -> List[str]:
        """
        Get all unique categories in inventory.
        
        Returns:
            List[str]: Unique categories (excluding None)
        """
        with self._lock:
            categories = {item.category for item in self._inventory.values() if item.category}
            return sorted(categories)

    # Private helper methods
    def _validate_inputs(self, item_id: str, quantity: int) -> None:
        """
        Validate input parameters for inventory operations.
        
        Args:
            item_id: Item identifier to validate
            quantity: Quantity to validate
            
        Raises:
            InvalidInputError: If inputs are invalid
        """
        self._validate_item_id(item_id)
        self._validate_quantity(quantity)

    def _validate_item_id(self, item_id: str) -> None:
        """
        Validate item ID parameter.
        
        Args:
            item_id: Item identifier to validate
            
        Raises:
            InvalidInputError: If item_id is invalid
        """
        if not isinstance(item_id, str):
            raise InvalidInputError(f"Item ID must be a string, got {type(item_id).__name__}")
        
        if not item_id.strip():
            raise InvalidInputError("Item ID cannot be empty or whitespace")

    def _validate_quantity(self, quantity: int) -> None:
        """
        Validate quantity parameter.
        
        Args:
            quantity: Quantity to validate
            
        Raises:
            InvalidInputError: If quantity is invalid
        """
        if not isinstance(quantity, (int, float)):
            raise InvalidInputError(f"Quantity must be a number, got {type(quantity).__name__}")
        
        if quantity < 0:
            raise InvalidInputError(f"Quantity must be non-negative, got {quantity}")
        
        if isinstance(quantity, float) and not quantity.is_integer():
            raise InvalidInputError(f"Quantity must be a whole number, got {quantity}")

    def _log_operation(self, operation: InventoryOperation, item_id: str, quantity: int) -> None:
        """
        Log inventory operations for audit trail.
        
        Args:
            operation: Type of operation performed
            item_id: Item that was modified
            quantity: Quantity involved in operation
        """
        timestamp = datetime.now()
        self._history.append((timestamp, operation, item_id, quantity))
        
        # Log with appropriate level
        log_message = f"{operation.value.upper()}: {item_id} (quantity: {quantity})"
        self._logger.info(log_message)
        
        # Keep history size manageable (last 1000 operations)
        if len(self._history) > 1000:
            self._history = self._history[-1000:]

    # Properties
    @property
    def total_items(self) -> int:
        """Get the total number of unique items in inventory.

        Returns:
            The count of distinct items currently stored in the inventory,
            regardless of their individual quantities.

        Note:
            This property is thread-safe and returns the same value as len().
        """
        with self._lock:
            return len(self._inventory)

    @property
    def total_quantity(self) -> int:
        """Get the total quantity across all items in inventory.

        Calculates the sum of quantities for all items currently stored
        in the inventory system.

        Returns:
            The cumulative quantity of all items. For example, if there are
            10 widgets, 5 gadgets, and 3 tools, this returns 18.

        Note:
            This property is thread-safe and provides real-time totals.
        """
        with self._lock:
            return sum(item.quantity for item in self._inventory.values())

    @property
    def history(self) -> List[Tuple[datetime, InventoryOperation, str, int]]:
        """Get a copy of the operation history for audit purposes.

        Provides access to the complete audit trail of all inventory operations
        performed on this manager instance. The history includes timestamps,
        operation types, item IDs, and quantities for comprehensive tracking.

        Returns:
            A copy of the history list containing tuples of:
            (timestamp, operation_type, item_id, quantity)

        Note:
            Returns a copy to prevent external modification of the audit trail.
            History is automatically trimmed to the last 1000 operations to
            manage memory usage.
        """
        with self._lock:
            return self._history.copy()

    # Special methods for Python integration
    def __len__(self) -> int:
        """Return the number of unique items in inventory.

        Enables the use of len() function with InventoryManager instances
        to get the count of distinct items in the inventory.

        Returns:
            The number of unique items currently stored in inventory.

        Example:
            manager = InventoryManager()
            manager.add_item("item1", 10)
            manager.add_item("item2", 5)
            print(len(manager))  # Output: 2
        """
        return self.total_items

    def __contains__(self, item_id: str) -> bool:
        """Check if an item exists in inventory.

        Enables the use of 'in' operator with InventoryManager instances
        to check for item existence without needing to know quantities.

        Args:
            item_id: The unique identifier of the item to check for.

        Returns:
            True if the item exists in inventory (regardless of quantity),
            False otherwise.

        Example:
            manager = InventoryManager()
            manager.add_item("item1", 10)
            print("item1" in manager)  # Output: True
            print("item2" in manager)  # Output: False
        """
        if not isinstance(item_id, str):
            return False
        with self._lock:
            return item_id in self._inventory

    def __iter__(self):
        """Make inventory iterable, yielding InventoryItem objects.

        Enables iteration over the inventory using for loops and other
        iteration constructs. Returns a copy of all items to prevent
        modification during iteration.

        Yields:
            InventoryItem: Each item currently stored in the inventory.

        Example:
            manager = InventoryManager()
            manager.add_item("item1", 10, name="Widget")
            manager.add_item("item2", 5, name="Gadget")
            
            for item in manager:
                print(f"{item.name}: {item.quantity}")
        """
        with self._lock:
            # Return a copy to avoid modification during iteration
            return iter(list(self._inventory.values()))

    def __getitem__(self, item_id: str) -> InventoryItem:
        """Get an item by ID using bracket notation.

        Enables dictionary-style access to inventory items using square
        brackets. Provides direct access to InventoryItem objects by their
        unique identifiers.

        Args:
            item_id: The unique identifier of the item to retrieve.

        Returns:
            The InventoryItem object associated with the given item_id.

        Raises:
            InvalidInputError: If item_id is not a string.
            ItemNotFoundError: If the item is not found in inventory.

        Example:
            manager = InventoryManager()
            manager.add_item("item1", 10, name="Widget")
            item = manager["item1"]  # Gets the InventoryItem object
            print(item.quantity)     # Output: 10
        """
        if not isinstance(item_id, str):
            raise InvalidInputError("Item ID must be a string")
        
        with self._lock:
            if item_id not in self._inventory:
                raise ItemNotFoundError(f"Item '{item_id}' not found in inventory")
            return self._inventory[item_id]

    def __str__(self) -> str:
        """Return a string representation of the inventory.

        Provides a concise, human-readable representation of the inventory
        state showing the number of unique items and total quantity.

        Returns:
            A formatted string describing the inventory status.

        Example:
            manager = InventoryManager()
            manager.add_item("item1", 10)
            manager.add_item("item2", 5)
            print(str(manager))  # Output: InventoryManager(2 items, 15 total quantity)
        """
        with self._lock:
            return f"InventoryManager({len(self._inventory)} items, {self.total_quantity} total quantity)"

    def __repr__(self) -> str:
        """Return a detailed string representation of the inventory.

        Provides a comprehensive, unambiguous representation of the inventory
        state including unique items, total quantity, and total value. This
        representation is intended for debugging and development purposes.

        Returns:
            A detailed formatted string with comprehensive inventory metrics.

        Example:
            manager = InventoryManager()
            manager.add_item("item1", 10, price=5.0)
            print(repr(manager))  
            # Output: InventoryManager(items=1, total_quantity=10, total_value=$50.00)
        """
        with self._lock:
            return (f"InventoryManager(items={len(self._inventory)}, "
                   f"total_quantity={self.total_quantity}, "
                   f"total_value=${self.get_inventory_value():.2f})")
