"""test_vending_machine.py — Tests for Arduino Vending Machine logic.

This module tests the core algorithms used in the vending machine
by re-implementing them in Python for testing purposes.
"""


def arduino_map(x, in_min, in_max, out_min, out_max):
    """Re-implementation of Arduino's map() function."""
    return (x - in_min) * (out_max - out_min) // (in_max - in_min) + out_min


def test_value_mapping():
    """Test that value mapping works correctly."""
    assert arduino_map(512, 0, 1023, 0, 100) == 50
    assert arduino_map(0, 0, 1023, 0, 100) == 0
    assert arduino_map(1023, 0, 1023, 0, 100) == 100
    assert arduino_map(256, 0, 1023, 0, 100) == 25
    assert arduino_map(768, 0, 1023, 0, 100) == 75


def test_servo_angle_mapping():
    """Test servo angle mapping (0-180 degrees)."""
    # Map 0-1023 sensor value to 0-180 degrees
    assert arduino_map(0, 0, 1023, 0, 180) == 0
    assert arduino_map(512, 0, 1023, 0, 180) == 90
    assert arduino_map(1023, 0, 1023, 0, 180) == 180


def test_price_calculation():
    """Test price calculation logic."""
    # Simulating price calculation for items
    item_prices = {
        'A1': 100,  # 100 cents
        'A2': 150,  # 150 cents
        'B1': 75,   # 75 cents
        'B2': 200,  # 200 cents
    }
    
    # Test total calculation
    total = item_prices['A1'] + item_prices['B1']
    assert total == 175
    
    # Test change calculation
    payment = 200
    change = payment - item_prices['A1']
    assert change == 100


def test_inventory_check():
    """Test inventory count logic."""
    inventory = {
        'A1': 5,
        'A2': 3,
        'B1': 0,  # Out of stock
        'B2': 10,
    }
    
    # Test stock check
    assert inventory['A1'] > 0
    assert inventory['B1'] == 0  # Out of stock
    
    # Test total items
    total_items = sum(inventory.values())
    assert total_items == 18
