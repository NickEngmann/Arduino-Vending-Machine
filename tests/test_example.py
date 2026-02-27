"""test_example.py — Starter template for PlatformIO / embedded C tests.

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


def test_button_coordinates():
    """Test button coordinate checking logic.
    
    Button layout:
    - Button 1: x: 10-145, y: 80-140
    - Button 2: x: 175-310, y: 80-140
    - Button 3: x: 10-145, y: 160-220
    - Button 4: x: 175-310, y: 160-220
    """
    # Button 1 coordinates (center: 77, 110)
    assert check_button_press(77, 110) == 1
    assert check_button_press(10, 80) == 1
    assert check_button_press(145, 140) == 1
    
    # Button 2 coordinates (center: 242, 110)
    assert check_button_press(242, 110) == 2
    assert check_button_press(175, 80) == 2
    assert check_button_press(310, 140) == 2
    
    # Button 3 coordinates (center: 77, 190)
    assert check_button_press(77, 190) == 3
    assert check_button_press(10, 160) == 3
    assert check_button_press(145, 220) == 3
    
    # Button 4 coordinates (center: 242, 190)
    assert check_button_press(242, 190) == 4
    assert check_button_press(175, 160) == 4
    assert check_button_press(310, 220) == 4
    
    # Outside all buttons should return 0
    assert check_button_press(0, 0) == 0
    assert check_button_press(150, 150) == 0  # Between buttons


def check_button_press(x, y):
    """Python re-implementation of the C++ checkButtonPress function.
    
    Checks if the given coordinates fall within any button bounds.
    Returns 1-4 for button numbers, or 0 if no button pressed.
    """
    # Button 1: x: 10-145, y: 80-140
    if x > 10 and x < 145 and y > 80 and y < 140:
        return 1
    # Button 2: x: 175-310, y: 80-140
    if x > 175 and x < 310 and y > 80 and y < 140:
        return 2
    # Button 3: x: 10-145, y: 160-220
    if x > 10 and x < 145 and y > 160 and y < 220:
        return 3
    # Button 4: x: 175-310, y: 160-220
    if x > 175 and x < 310 and y > 160 and y < 220:
        return 4
    return 0  # No button pressed
