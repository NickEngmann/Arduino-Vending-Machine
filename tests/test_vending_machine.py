"""Tests for vending machine core logic."""

import pytest
from vending_machine_logic import VendingMachine


class TestCoinHandling:
    """Tests for coin insertion and credit accumulation."""
    
    def test_initial_state(self):
        """Test that machine starts with zero credits and cents."""
        machine = VendingMachine()
        assert machine.get_credits() == 0
        assert machine.get_cents() == 0
    
    def test_add_coin(self):
        """Test adding a single coin."""
        machine = VendingMachine()
        machine.add_coin()
        assert machine.get_cents() == 1
        assert machine.get_credits() == 0
    
    def test_add_multiple_coins(self):
        """Test adding multiple coins."""
        machine = VendingMachine()
        for _ in range(5):
            machine.add_coin()
        assert machine.get_cents() == 5
    
    def test_process_credit_when_target_reached(self):
        """Test credit processing when target cents reached."""
        machine = VendingMachine()
        # Add 50 cents (target)
        for _ in range(50):
            machine.add_coin()
        assert machine.process_credit() is True
        assert machine.get_credits() == 1
        assert machine.get_cents() == 0
    
    def test_process_credit_when_below_target(self):
        """Test that credits are not processed below target."""
        machine = VendingMachine()
        # Add only 25 cents (below target of 50)
        for _ in range(25):
            machine.add_coin()
        assert machine.process_credit() is False
        assert machine.get_credits() == 0
        assert machine.get_cents() == 25
    
    def test_multiple_credits(self):
        """Test accumulating multiple credits."""
        machine = VendingMachine()
        # First credit: 50 cents
        for _ in range(50):
            machine.add_coin()
        machine.process_credit()
        # Second credit: another 50 cents
        for _ in range(50):
            machine.add_coin()
        machine.process_credit()
        assert machine.get_credits() == 2
    
    def test_partial_credit_after_full_credit(self):
        """Test cents accumulation after a credit is processed."""
        machine = VendingMachine()
        # Get first credit
        for _ in range(50):
            machine.add_coin()
        machine.process_credit()
        # Add 25 more cents
        for _ in range(25):
            machine.add_coin()
        assert machine.get_credits() == 1
        assert machine.get_cents() == 25


class TestButtonSelection:
    """Tests for touch button selection."""
    
    def test_initial_button_enabled(self):
        """Test that buttons are enabled initially."""
        machine = VendingMachine()
        assert machine.button_enabled is True
    
    def test_select_choice_a(self):
        """Test selecting Choice A (top-left button)."""
        machine = VendingMachine()
        # Choice A coordinates: x>10 && x<145 && y>80 && y<140
        index = machine.select_item(77, 110)  # Center of Choice A
        assert index == 0
        assert machine.button_enabled is False
    
    def test_select_choice_b(self):
        """Test selecting Choice B (top-right button)."""
        machine = VendingMachine()
        # Choice B coordinates: x>175 && x<310 && y>80 && y<140
        index = machine.select_item(242, 110)  # Center of Choice B
        assert index == 1
        assert machine.button_enabled is False
    
    def test_select_choice_c(self):
        """Test selecting Choice C (bottom-left button)."""
        machine = VendingMachine()
        # Choice C coordinates: x>10 && x<145 && y>160 && y<220
        index = machine.select_item(77, 190)  # Center of Choice C
        assert index == 2
        assert machine.button_enabled is False
    
    def test_select_choice_d(self):
        """Test selecting Choice D (bottom-right button)."""
        machine = VendingMachine()
        # Choice D coordinates: x>175 && x<310 && y>160 && y<220
        index = machine.select_item(242, 190)  # Center of Choice D
        assert index == 3
        assert machine.button_enabled is False
    
    def test_no_selection_when_disabled(self):
        """Test that no selection is made when button is disabled."""
        machine = VendingMachine()
        # First selection disables buttons
        machine.select_item(77, 110)
        # Second selection should return None
        index = machine.select_item(242, 110)
        assert index is None
    
    def test_no_selection_outside_buttons(self):
        """Test that no selection is made outside button areas."""
        machine = VendingMachine()
        # Test various positions outside button areas
        assert machine.select_item(5, 100) is None  # Left of Choice A
        assert machine.select_item(150, 100) is None  # Between A and B
        assert machine.select_item(5, 70) is None  # Above buttons
        assert machine.select_item(5, 230) is None  # Below buttons
        assert machine.select_item(200, 50) is None  # Above Choice B
    
    def test_boundary_coordinates(self):
        """Test boundary coordinates for button selection."""
        machine = VendingMachine()
        # Just inside Choice A boundaries
        assert machine.select_item(11, 81) == 0
        # Just outside Choice A boundaries
        assert machine.select_item(10, 80) is None
        assert machine.select_item(145, 140) is None


class TestServoActivation:
    """Tests for servo activation."""
    
    def test_get_servo_position_valid(self):
        """Test getting valid servo positions."""
        machine = VendingMachine()
        assert machine.get_servo_position(0) == 45
        assert machine.get_servo_position(1) == 46
        assert machine.get_servo_position(2) == 50
        assert machine.get_servo_position(3) == 52
    
    def test_get_servo_position_invalid(self):
        """Test getting invalid servo positions."""
        machine = VendingMachine()
        assert machine.get_servo_position(-1) is None
        assert machine.get_servo_position(4) is None
    
    def test_get_servo_delay_valid(self):
        """Test getting valid servo delays."""
        machine = VendingMachine()
        assert machine.get_servo_delay(0) == 5000
        assert machine.get_servo_delay(1) == 5000
        assert machine.get_servo_delay(2) == 5000
        assert machine.get_servo_delay(3) == 5000
    
    def test_get_servo_delay_invalid(self):
        """Test getting invalid servo delays."""
        machine = VendingMachine()
        assert machine.get_servo_delay(-1) is None
        assert machine.get_servo_delay(4) is None
    
    def test_activate_servo(self):
        """Test servo activation returns correct data."""
        machine = VendingMachine()
        result = machine.activate_servo(0)
        assert result == {'position': 45, 'delay': 5000}
    
    def test_activate_servo_invalid_index(self):
        """Test servo activation with invalid index."""
        machine = VendingMachine()
        result = machine.activate_servo(-1)
        assert result == {'position': None, 'delay': None}


class TestMachineReset:
    """Tests for machine reset functionality."""
    
    def test_reset_after_purchase(self):
        """Test resetting machine after a purchase."""
        machine = VendingMachine()
        # Add credits and select item
        for _ in range(50):
            machine.add_coin()
        machine.process_credit()
        machine.select_item(77, 110)
        # Reset
        machine.reset()
        assert machine.get_credits() == 0
        assert machine.get_cents() == 0
        assert machine.button_enabled is True


class TestDisplay:
    """Tests for display functionality."""
    
    def test_credits_display_zero_cents(self):
        """Test credit display when cents is zero."""
        machine = VendingMachine()
        assert machine.update_credits_display() == "$0.00"
    
    def test_credits_display_with_cents(self):
        """Test credit display with cents."""
        machine = VendingMachine()
        machine.add_coin()
        assert machine.update_credits_display() == "$0.1"
        machine.add_coin()
        assert machine.update_credits_display() == "$0.2"


class TestIntegration:
    """Integration tests for complete workflows."""
    
    def test_complete_purchase_workflow(self):
        """Test complete purchase workflow from start to finish."""
        machine = VendingMachine()
        
        # Step 1: Add coins to reach target
        for _ in range(50):
            machine.add_coin()
        assert machine.get_cents() == 50
        
        # Step 2: Process credit
        assert machine.process_credit() is True
        assert machine.get_credits() == 1
        
        # Step 3: Select item
        index = machine.select_item(77, 110)
        assert index == 0
        assert machine.button_enabled is False
        
        # Step 4: Activate servo
        result = machine.activate_servo(index)
        assert result['position'] == 45
        assert result['delay'] == 5000
        
        # Step 5: Reset for next purchase
        machine.reset()
        assert machine.get_credits() == 0
        assert machine.get_cents() == 0
        assert machine.button_enabled is True
    
    def test_multiple_items_purchase(self):
        """Test purchasing multiple items."""
        machine = VendingMachine()
        
        # Purchase item 1
        for _ in range(50):
            machine.add_coin()
        machine.process_credit()
        machine.select_item(77, 110)
        machine.activate_servo(0)
        machine.reset()
        
        # Purchase item 2
        for _ in range(50):
            machine.add_coin()
        machine.process_credit()
        machine.select_item(242, 110)
        machine.activate_servo(1)
        machine.reset()
        
        # Purchase item 3
        for _ in range(50):
            machine.add_coin()
        machine.process_credit()
        machine.select_item(77, 190)
        machine.activate_servo(2)
        machine.reset()
        
        # Purchase item 4
        for _ in range(50):
            machine.add_coin()
        machine.process_credit()
        machine.select_item(242, 190)
        machine.activate_servo(3)
        machine.reset()
        
        assert machine.get_credits() == 0
        assert machine.get_cents() == 0
