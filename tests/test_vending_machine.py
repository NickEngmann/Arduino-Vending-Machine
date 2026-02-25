"""Test suite for Arduino Vending Machine logic.

Tests the core algorithms by re-implementing them in Python.
"""
import pytest


class VendingMachine:
    """Python re-implementation of the Arduino vending machine logic."""
    
    def __init__(self):
        self.cents = 0
        self.credits = 0
        self.choice = 0
        self.state = "waiting_for_credit"
        self.items = ["Choice 1", "Choice 2", "Choice 3", "Choice 4"]
        self.prices = [25, 50, 75, 100]  # in cents
    
    def coin_interrupt(self):
        """Simulate coin insertion (25 cents)."""
        self.cents += 25
        self.credits = self.cents // 25
        return self.cents
    
    def reset(self):
        """Reset the vending machine state."""
        self.cents = 0
        self.credits = 0
        self.choice = 0
        self.state = "waiting_for_credit"
    
    def select_item(self, choice_num):
        """Select an item by number (1-4)."""
        if 1 <= choice_num <= 4:
            self.choice = choice_num
            return True
        return False
    
    def check_sufficient_credits(self):
        """Check if enough credits for selected item."""
        if self.choice == 0:
            return False
        item_price = self.prices[self.choice - 1]
        return self.cents >= item_price
    
    def dispense_item(self):
        """Dispense selected item if sufficient credits."""
        if not self.check_sufficient_credits():
            return False, "Insufficient credits"
        
        item_name = self.items[self.choice - 1]
        self.cents = 0
        self.credits = 0
        self.choice = 0
        self.state = "dispensing"
        
        return True, f"Dispensing {item_name}"
    
    def update_display(self):
        """Update display based on current state."""
        if self.state == "waiting_for_credit":
            return f"Credits: {self.credits}"
        elif self.state == "dispensing":
            return "Thank you!"
        else:
            return f"Choice: {self.choice}"


# Test cases for coin handling
class TestCoinHandling:
    """Test coin insertion and cents accumulation."""
    
    def test_initial_state(self):
        """Test that vending machine starts with zero cents."""
        vm = VendingMachine()
        assert vm.cents == 0
        assert vm.credits == 0
    
    def test_single_coin(self):
        """Test single coin insertion adds 25 cents."""
        vm = VendingMachine()
        vm.coin_interrupt()
        assert vm.cents == 25
        assert vm.credits == 1
    
    def test_multiple_coins(self):
        """Test multiple coin insertions."""
        vm = VendingMachine()
        vm.coin_interrupt()  # 25 cents
        vm.coin_interrupt()  # 50 cents
        vm.coin_interrupt()  # 75 cents
        assert vm.cents == 75
        assert vm.credits == 3
    
    def test_coin_boundary(self):
        """Test that 100 cents equals 4 credits."""
        vm = VendingMachine()
        for _ in range(4):
            vm.coin_interrupt()
        assert vm.cents == 100
        assert vm.credits == 4


class TestItemSelection:
    """Test item selection logic."""
    
    def test_valid_selection(self):
        """Test valid item selection."""
        vm = VendingMachine()
        result = vm.select_item(2)
        assert result is True
        assert vm.choice == 2
    
    def test_invalid_selection_low(self):
        """Test selection below valid range."""
        vm = VendingMachine()
        result = vm.select_item(0)
        assert result is False
    
    def test_invalid_selection_high(self):
        """Test selection above valid range."""
        vm = VendingMachine()
        result = vm.select_item(5)
        assert result is False
    
    def test_boundary_selections(self):
        """Test boundary item selections."""
        vm = VendingMachine()
        assert vm.select_item(1) is True
        assert vm.select_item(4) is True


class TestCreditValidation:
    """Test credit validation for item purchase."""
    
    def test_insufficient_credits(self):
        """Test purchase attempt with insufficient credits."""
        vm = VendingMachine()
        vm.select_item(2)  # Select item 2 (price: 50 cents)
        vm.coin_interrupt()  # Only 25 cents
        assert vm.check_sufficient_credits() is False
    
    def test_exact_credits(self):
        """Test purchase with exact credits."""
        vm = VendingMachine()
        vm.select_item(2)  # Select item 2 (price: 50 cents)
        vm.coin_interrupt()  # 25 cents
        vm.coin_interrupt()  # 50 cents
        assert vm.check_sufficient_credits() is True
    
    def test_excess_credits(self):
        """Test purchase with excess credits."""
        vm = VendingMachine()
        vm.select_item(1)  # Select item 1 (price: 25 cents)
        for _ in range(4):  # 100 cents
            vm.coin_interrupt()
        assert vm.check_sufficient_credits() is True
    
    def test_no_selection(self):
        """Test validation with no item selected."""
        vm = VendingMachine()
        vm.coin_interrupt()  # Add some cents
        assert vm.check_sufficient_credits() is False


class TestDispensing:
    """Test item dispensing logic."""
    
    def test_successful_dispense(self):
        """Test successful item dispensing."""
        vm = VendingMachine()
        vm.select_item(1)
        vm.coin_interrupt()  # 25 cents for item 1
        success, message = vm.dispense_item()
        assert success is True
        assert "Choice 1" in message
        assert vm.cents == 0
        assert vm.credits == 0
    
    def test_dispense_insufficient_credits(self):
        """Test dispensing attempt with insufficient credits."""
        vm = VendingMachine()
        vm.select_item(2)  # Requires 50 cents
        vm.coin_interrupt()  # Only 25 cents
        success, message = vm.dispense_item()
        assert success is False
        assert "Insufficient credits" in message
    
    def test_dispense_resets_state(self):
        """Test that dispensing resets machine state."""
        vm = VendingMachine()
        vm.select_item(3)
        for _ in range(3):  # 75 cents
            vm.coin_interrupt()
        vm.dispense_item()
        assert vm.choice == 0
        assert vm.state == "dispensing"


class TestReset:
    """Test machine reset functionality."""
    
    def test_reset_clears_credits(self):
        """Test that reset clears all credits."""
        vm = VendingMachine()
        for _ in range(5):
            vm.coin_interrupt()
        vm.reset()
        assert vm.cents == 0
        assert vm.credits == 0
    
    def test_reset_clears_selection(self):
        """Test that reset clears item selection."""
        vm = VendingMachine()
        vm.select_item(3)
        vm.reset()
        assert vm.choice == 0
    
    def test_reset_sets_waiting_state(self):
        """Test that reset sets waiting_for_credit state."""
        vm = VendingMachine()
        vm.coin_interrupt()
        vm.reset()
        assert vm.state == "waiting_for_credit"


class TestDisplayLogic:
    """Test display update logic."""
    
    def test_display_waiting_for_credit(self):
        """Test display when waiting for credits."""
        vm = VendingMachine()
        vm.coin_interrupt()
        vm.coin_interrupt()
        display = vm.update_display()
        assert "Credits: 2" in display
    
    def test_display_after_dispense(self):
        """Test display after dispensing."""
        vm = VendingMachine()
        vm.select_item(1)
        vm.coin_interrupt()
        vm.dispense_item()
        display = vm.update_display()
        assert "Thank you" in display


class TestPricing:
    """Test item pricing logic."""
    
    def test_item_prices(self):
        """Test that item prices are correctly defined."""
        vm = VendingMachine()
        assert vm.prices[0] == 25  # Item 1
        assert vm.prices[1] == 50  # Item 2
        assert vm.prices[2] == 75  # Item 3
        assert vm.prices[3] == 100  # Item 4
    
    def test_item_names(self):
        """Test that item names are correctly defined."""
        vm = VendingMachine()
        assert vm.items[0] == "Choice 1"
        assert vm.items[1] == "Choice 2"
        assert vm.items[2] == "Choice 3"
        assert vm.items[3] == "Choice 4"


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_multiple_dispenses(self):
        """Test multiple consecutive dispensing operations."""
        vm = VendingMachine()
        for item_num in range(1, 5):
            vm.reset()
            vm.select_item(item_num)
            for _ in range(item_num):  # Add appropriate credits
                vm.coin_interrupt()
            success, _ = vm.dispense_item()
            assert success is True
    
    def test_select_then_cancel(self):
        """Test selecting item then resetting."""
        vm = VendingMachine()
        vm.select_item(2)
        vm.coin_interrupt()
        vm.reset()
        assert vm.choice == 0
        assert vm.cents == 0
    
    def test_max_credits_handling(self):
        """Test handling of many coin insertions."""
        vm = VendingMachine()
        for _ in range(20):  # 500 cents = 20 credits
            vm.coin_interrupt()
        assert vm.cents == 500
        assert vm.credits == 20
