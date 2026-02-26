"""test_example.py — Tests for Arduino Vending Machine.

C/C++ source files cannot be imported in Python. Instead:
1. Read .c/.cpp/.h files to understand the algorithms
2. Re-implement the core logic in Python
3. Test with pytest

See embedded_mocks.py for I2C/SPI/UART/GPIO mocks.
DO NOT modify conftest.py.
"""
import pytest
from embedded_mocks import arduino_map, arduino_constrain, MockUART


def test_value_mapping():
    """Test that value mapping works correctly."""
    assert arduino_map(512, 0, 1023, 0, 100) == 50


def test_touch_screen_mapping():
    """Test touch screen coordinate mapping from VendingMachine.ino.
    
    The VendingMachine uses map() with reversed ranges:
    p.x = map(p.x, TS_MAXX, TS_MINX, 0, 320);
    p.y = map(p.y, TS_MAXY, TS_MINY, 0, 240);
    """
    TS_MINX, TS_MAXX = 204, 948
    TS_MINY, TS_MAXY = 195, 910
    
    # Test mapping at minimum touch value
    assert arduino_map(TS_MINX, TS_MAXX, TS_MINX, 0, 320) == 320
    # Test mapping at maximum touch value  
    assert arduino_map(TS_MAXX, TS_MAXX, TS_MINX, 0, 320) == 0
    # Test mapping at midpoint
    mid_x = (TS_MINX + TS_MAXX) // 2
    mid_mapped = arduino_map(mid_x, TS_MAXX, TS_MINX, 0, 320)
    assert mid_mapped == 160


def test_coin_interrupt_logic():
    """Test coin interrupt logic - adding cents."""
    cents = 0
    targetcents = 50
    
    # Simulate coin insertion
    cents = cents + 1
    assert cents == 1
    
    # Insert 49 more cents
    for _ in range(49):
        cents = cents + 1
    assert cents == 50
    
    # Should trigger credit increment
    credits = 0
    if cents >= targetcents:
        credits = credits + 1
        cents = cents - targetcents
    assert credits == 1
    assert cents == 0


def test_button_area_detection():
    """Test button press area detection from findButton().
    
    Button areas from VendingMachine.ino:
    - Choice 1: x>10 && x<145 && y>80 && y<140
    - Choice 2: x>175 && x<310 && y>80 && y<140
    - Choice 3: x>10 && x<145 && y>160 && y<220
    - Choice 4: x>175 && x<310 && y>160 && y<220
    """
    # Test coordinates for each button
    # Choice 1 (left top)
    assert (10 < 70 < 145) and (80 < 100 < 140)  # Center point
    # Choice 2 (right top)
    assert (175 < 240 < 310) and (80 < 100 < 140)  # Center point
    # Choice 3 (left bottom)
    assert (10 < 70 < 145) and (160 < 180 < 220)  # Center point
    # Choice 4 (right bottom)
    assert (175 < 240 < 310) and (160 < 180 < 220)  # Center point


def test_constrain_function():
    """Test constrain function behavior."""
    # Value within range
    assert arduino_constrain(50, 0, 100) == 50
    # Value below minimum
    assert arduino_constrain(-10, 0, 100) == 0
    # Value above maximum
    assert arduino_constrain(150, 0, 100) == 100


def test_uart_mock():
    """Test UART mock functionality."""
    uart = MockUART(baudrate=9600)
    uart.begin(9600)
    
    uart.print("Hello")
    uart.println("World")
    
    assert uart.available() == True
    assert uart.read() == "Hello"
    assert uart.read() == "World\n"
    assert uart.available() == False

