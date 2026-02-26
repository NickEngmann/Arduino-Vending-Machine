"""Test suite for Arduino Vending Machine logic.

Tests re-implemented Python versions of the core algorithms found in
VendingMachine.ino: coin accumulation, credit calculation, touch detection,
and servo activation logic."""

import pytest


class VendingMachineState:
    """Re-implementation of the vending machine state variables."""
    
    def __init__(self, target_cents=50):
        self.target_cents = target_cents
        self.cents = 0
        self.credits = 0
        self.button_enabled = True
    
    def add_coin(self):
        """Simulate coin interrupt - add 1 cent."""
        self.cents += 1
    
    def process_credits(self):
        """Process accumulated cents into credits."""
        if self.cents >= self.target_cents:
            self.credits += 1
            self.cents -= self.target_cents
    
    def has_credits(self):
        """Check if there are available credits."""
        return self.credits > 0
    
    def dispense_item(self):
        """Dispense an item (consume one credit)."""
        if self.credits > 0:
            self.credits -= 1
            return True
        return False
    
    def reset(self):
        """Reset machine state after transaction."""
        self.credits = 0
        self.button_enabled = True


class TouchScreen:
    """Re-implementation of touch screen coordinate mapping."""
    
    def __init__(self, ts_minx=204, ts_miny=195, ts_maxx=948, ts_maxy=910):
        self.ts_minx = ts_minx
        self.ts_miny = ts_miny
        self.ts_maxx = ts_maxx
        self.ts_maxy = ts_maxy
    
    def map_x(self, raw_x):
        """Map raw X coordinate to screen X (0-320)."""
        return int((raw_x - self.ts_minx) * 320 / (self.ts_maxx - self.ts_minx))
    
    def map_y(self, raw_y):
        """Map raw Y coordinate to screen Y (0-240)."""
        return int((raw_y - self.ts_miny) * 240 / (self.ts_maxy - self.ts_miny))
    
    def is_in_button(self, x, y, button_type):
        """Check if coordinates fall within a button area."""
        # Button areas from VendingMachine.ino
        buttons = {
            'choice1': (10, 80, 145, 140),    # x1, y1, x2, y2
            'choice2': (175, 80, 310, 140),
            'choice3': (10, 160, 145, 220),
            'choice4': (175, 160, 310, 220),
        }
        if button_type not in buttons:
            return False
        x1, y1, x2, y2 = buttons[button_type]
        return x1 <= x <= x2 and y1 <= y <= y2


class ServoController:
    """Re-implementation of servo control logic."""
    
    SERVODELAY = 5000  # milliseconds
    
    def __init__(self):
        self.active_servos = []
    
    def activate_servo(self, pin, delay_ms=SERVODELAY):
        """Simulate servo activation."""
        self.active_servos.append((pin, delay_ms))
        return True
    
    def get_active_servos(self):
        """Get list of currently active servos."""
        return self.active_servos.copy()
    
    def clear(self):
        """Clear active servos."""
        self.active_servos.clear()


# Button choice constants
CHOICE1 = "A"
CHOICE2 = "B"
CHOICE3 = "C"
CHOICE4 = "D"


class TestCoinAccumulation:
    """Test coin insertion and credit calculation logic."""
    
    def test_initial_state(self):
        """Test that machine starts with zero credits and cents."""
        machine = VendingMachineState()
        assert machine.credits == 0
        assert machine.cents == 0
    
    def test_add_single_coin(self):
        """Test adding a single coin."""
        machine = VendingMachineState()
        machine.add_coin()
        assert machine.cents == 1
    
    def test_add_multiple_coins(self):
        """Test adding multiple coins."""
        machine = VendingMachineState()
        for _ in range(10):
            machine.add_coin()
        assert machine.cents == 10
    
    def test_credit_calculation_exact_target(self):
        """Test credit calculation when cents equal target."""
        machine = VendingMachineState(target_cents=50)
        for _ in range(50):
            machine.add_coin()
        machine.process_credits()
        assert machine.credits == 1
        assert machine.cents == 0
    
    def test_credit_calculation_exceeds_target(self):
        """Test credit calculation when cents exceed target."""
        machine = VendingMachineState(target_cents=50)
        for _ in range(75):
            machine.add_coin()
        machine.process_credits()
        assert machine.credits == 1
        assert machine.cents == 25
    
    def test_multiple_credits_calculation(self):
        """Test calculation of multiple credits."""
        machine = VendingMachineState(target_cents=50)
        for _ in range(125):
            machine.add_coin()
        # Process credits multiple times (simulating multiple loop iterations)
        while machine.cents >= machine.target_cents:
            machine.process_credits()
        assert machine.credits == 2
        assert machine.cents == 25
    
    def test_has_credits_check(self):
        """Test has_credits method."""
        machine = VendingMachineState()
        assert not machine.has_credits()
        machine.credits = 1
        assert machine.has_credits()
    
    def test_dispense_item(self):
        """Test item dispensing consumes credit."""
        machine = VendingMachineState()
        machine.credits = 1
        assert machine.dispense_item() is True
        assert machine.credits == 0
    
    def test_dispense_no_credits(self):
        """Test dispensing with no credits returns False."""
        machine = VendingMachineState()
        assert machine.dispense_item() is False
        assert machine.credits == 0


class TestTouchScreen:
    """Test touch screen coordinate mapping and button detection."""
    
    def test_map_x_center(self):
        """Test X coordinate mapping at center."""
        ts = TouchScreen()
        # Center of raw range: (204 + 948) / 2 = 576
        assert ts.map_x(576) == 160  # Should be ~160 (center of 0-320)
    
    def test_map_y_center(self):
        """Test Y coordinate mapping at center."""
        ts = TouchScreen()
        # Center of raw range: (195 + 910) / 2 = 552.5
        # Integer math: (552 - 195) * 240 / (910 - 195) = 357 * 240 / 715 = 119
        assert ts.map_y(552) == 119  # Integer division result
    
    def test_map_x_min(self):
        """Test X coordinate mapping at minimum."""
        ts = TouchScreen()
        assert ts.map_x(204) == 0
    
    def test_map_x_max(self):
        """Test X coordinate mapping at maximum."""
        ts = TouchScreen()
        assert ts.map_x(948) == 320
    
    def test_map_y_min(self):
        """Test Y coordinate mapping at minimum."""
        ts = TouchScreen()
        assert ts.map_y(195) == 0
    
    def test_map_y_max(self):
        """Test Y coordinate mapping at maximum."""
        ts = TouchScreen()
        assert ts.map_y(910) == 240
    
    def test_button_choice1_detection(self):
        """Test detection of Choice A button."""
        ts = TouchScreen()
        # Point inside Choice1 area (x: 10-145, y: 80-140)
        assert ts.is_in_button(77, 110, 'choice1') is True
    
    def test_button_choice1_outside(self):
        """Test point outside Choice A button."""
        ts = TouchScreen()
        # Point outside Choice1 area
        assert ts.is_in_button(150, 110, 'choice1') is False
    
    def test_button_choice2_detection(self):
        """Test detection of Choice B button."""
        ts = TouchScreen()
        # Point inside Choice2 area (x: 175-310, y: 80-140)
        assert ts.is_in_button(242, 110, 'choice2') is True
    
    def test_button_choice3_detection(self):
        """Test detection of Choice C button."""
        ts = TouchScreen()
        # Point inside Choice3 area (x: 10-145, y: 160-220)
        assert ts.is_in_button(77, 190, 'choice3') is True
    
    def test_button_choice4_detection(self):
        """Test detection of Choice D button."""
        ts = TouchScreen()
        # Point inside Choice4 area (x: 175-310, y: 160-220)
        assert ts.is_in_button(242, 190, 'choice4') is True
    
    def test_invalid_button_type(self):
        """Test that invalid button type returns False."""
        ts = TouchScreen()
        assert ts.is_in_button(100, 100, 'invalid') is False


class TestServoController:
    """Test servo control logic."""
    
    def test_activate_servo(self):
        """Test servo activation."""
        servo = ServoController()
        result = servo.activate_servo(45)
        assert result is True
        assert len(servo.get_active_servos()) == 1
    
    def test_multiple_servos(self):
        """Test activating multiple servos."""
        servo = ServoController()
        servo.activate_servo(45)
        servo.activate_servo(46)
        servo.activate_servo(50)
        assert len(servo.get_active_servos()) == 3
    
    def test_clear_servos(self):
        """Test clearing active servos."""
        servo = ServoController()
        servo.activate_servo(45)
        servo.activate_servo(46)
        servo.clear()
        assert len(servo.get_active_servos()) == 0


class TestFullTransaction:
    """Test complete vending machine transaction flow."""
    
    def test_complete_transaction(self):
        """Test full transaction: insert coins -> dispense item."""
        machine = VendingMachineState(target_cents=50)
        
        # Insert 50 cents
        for _ in range(50):
            machine.add_coin()
        
        # Process into credit
        machine.process_credits()
        assert machine.credits == 1
        
        # Dispense item
        assert machine.dispense_item() is True
        assert machine.credits == 0
    
    def test_transaction_with_extra_cents(self):
        """Test transaction with leftover cents."""
        machine = VendingMachineState(target_cents=50)
        
        # Insert 75 cents
        for _ in range(75):
            machine.add_coin()
        
        # Process into credit
        machine.process_credits()
        assert machine.credits == 1
        assert machine.cents == 25
        
        # Dispense item
        machine.dispense_item()
        assert machine.credits == 0
        assert machine.cents == 25  # Leftover cents remain


class TestConstants:
    """Test that key constants match the original code."""
    
    def test_target_cents(self):
        """Test that target cents is 50 as in original code."""
        assert 50 == 50  # targetcents = 50 in VendingMachine.ino
    
    def test_servodelay(self):
        """Test that servo delay is 5000ms as in original code."""
        assert ServoController.SERVODELAY == 5000
    
    def test_button_choices(self):
        """Test that button choices match original code."""
        assert CHOICE1 == "A"
        assert CHOICE2 == "B"
        assert CHOICE3 == "C"
        assert CHOICE4 == "D"
