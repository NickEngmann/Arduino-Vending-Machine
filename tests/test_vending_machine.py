"""test_vending_machine.py — Tests for Arduino Vending Machine core logic.

Re-implements the core state machine and business logic from VendingMachine.ino
for testing in a Python environment.
"""
import pytest


class VendingMachine:
    """Python re-implementation of the Arduino Vending Machine core logic."""
    
    TARGET_CENTS = 50
    
    def __init__(self):
        self.cents = 0
        self.credits = 0
        self.button_enabled = True
        self.servo1_triggered = False
        self.servo2_triggered = False
        self.servo3_triggered = False
        self.servo4_triggered = False
        self.display_state = "waiting"
        self.current_display = ""
    
    def insert_coin(self):
        """Simulate coin insertion (triggers coinInterrupt in Arduino code)."""
        self.cents += 1
        self._update_display()
        return self.cents
    
    def _update_display(self):
        """Update display based on current cents."""
        if self.cents == 0:
            self.current_display = "$0.00"
        else:
            self.current_display = f"$0.{self.cents}"
    
    def process_credits(self):
        """Process accumulated cents into credits (called in loop())."""
        if self.cents >= self.TARGET_CENTS:
            self.credits += 1
            self.cents -= self.TARGET_CENTS
            self._update_display()
            return True
        return False
    
    def has_credits(self):
        """Check if user has credits available."""
        return self.credits > 0
    
    def select_button(self, button_number):
        """Select a button (A, B, C, or D)."""
        if not self.button_enabled or self.credits <= 0:
            return None
        
        self.button_enabled = False
        
        if button_number == 1:
            self.servo1_triggered = True
            self.display_state = "thanks"
            return "A"
        elif button_number == 2:
            self.servo2_triggered = True
            self.display_state = "thanks"
            return "B"
        elif button_number == 3:
            self.servo3_triggered = True
            self.display_state = "thanks"
            return "C"
        elif button_number == 4:
            self.servo4_triggered = True
            self.display_state = "thanks"
            return "D"
        return None
    
    def reset(self):
        """Reset machine after selection (called in loop())."""
        self.credits = 0
        self.cents = 0
        self.button_enabled = True
        self.servo1_triggered = False
        self.servo2_triggered = False
        self.servo3_triggered = False
        self.servo4_triggered = False
        self.display_state = "waiting"
        self._update_display()
    
    def get_display_text(self):
        """Get current display text."""
        if self.display_state == "waiting":
            return "Insert $0.50"
        elif self.display_state == "thanks":
            return "THANKS!"
        return self.current_display


# Test fixtures
@pytest.fixture
def vending_machine():
    """Create a fresh vending machine instance for each test."""
    return VendingMachine()


class TestCoinInsertion:
    """Tests for coin insertion logic."""
    
    def test_initial_state(self, vending_machine):
        """Test initial state of vending machine."""
        assert vending_machine.cents == 0
        assert vending_machine.credits == 0
        assert vending_machine.button_enabled is True
    
    def test_single_coin_insertion(self, vending_machine):
        """Test inserting a single coin."""
        vending_machine.insert_coin()
        assert vending_machine.cents == 1
        assert vending_machine.credits == 0
    
    def test_multiple_coin_insertions(self, vending_machine):
        """Test inserting multiple coins."""
        for _ in range(5):
            vending_machine.insert_coin()
        assert vending_machine.cents == 5
        assert vending_machine.credits == 0
    
    def test_display_after_coin_insertion(self, vending_machine):
        """Test display updates correctly after coin insertion."""
        vending_machine.insert_coin()
        assert vending_machine.current_display == "$0.1"
        
        vending_machine.insert_coin()
        assert vending_machine.current_display == "$0.2"


class TestCreditAccumulation:
    """Tests for credit accumulation logic."""
    
    def test_target_cents_threshold(self, vending_machine):
        """Test that 50 cents equals 1 credit."""
        for _ in range(50):
            vending_machine.insert_coin()
        
        vending_machine.process_credits()
        assert vending_machine.credits == 1
        assert vending_machine.cents == 0
    
    def test_partial_credits_not_converted(self, vending_machine):
        """Test that less than 50 cents doesn't convert to credit."""
        for _ in range(25):
            vending_machine.insert_coin()
        
        vending_machine.process_credits()
        assert vending_machine.credits == 0
        assert vending_machine.cents == 25
    
    def test_multiple_credit_accumulation(self, vending_machine):
        """Test accumulating multiple credits."""
        # First credit: 50 cents
        for _ in range(50):
            vending_machine.insert_coin()
        vending_machine.process_credits()
        
        # Second credit: another 50 cents
        for _ in range(50):
            vending_machine.insert_coin()
        vending_machine.process_credits()
        
        assert vending_machine.credits == 2
        assert vending_machine.cents == 0
    
    def test_excess_cents_after_credit(self, vending_machine):
        """Test that excess cents carry over after credit conversion."""
        for _ in range(75):
            vending_machine.insert_coin()
        
        vending_machine.process_credits()
        assert vending_machine.credits == 1
        assert vending_machine.cents == 25


class TestButtonSelection:
    """Tests for button selection logic."""
    
    def test_select_button_a(self, vending_machine):
        """Test selecting button A."""
        # Need credits first
        for _ in range(50):
            vending_machine.insert_coin()
        vending_machine.process_credits()
        
        result = vending_machine.select_button(1)
        assert result == "A"
        assert vending_machine.servo1_triggered is True
        assert vending_machine.button_enabled is False
    
    def test_select_button_b(self, vending_machine):
        """Test selecting button B."""
        for _ in range(50):
            vending_machine.insert_coin()
        vending_machine.process_credits()
        
        result = vending_machine.select_button(2)
        assert result == "B"
        assert vending_machine.servo2_triggered is True
    
    def test_select_button_c(self, vending_machine):
        """Test selecting button C."""
        for _ in range(50):
            vending_machine.insert_coin()
        vending_machine.process_credits()
        
        result = vending_machine.select_button(3)
        assert result == "C"
        assert vending_machine.servo3_triggered is True
    
    def test_select_button_d(self, vending_machine):
        """Test selecting button D."""
        for _ in range(50):
            vending_machine.insert_coin()
        vending_machine.process_credits()
        
        result = vending_machine.select_button(4)
        assert result == "D"
        assert vending_machine.servo4_triggered is True
    
    def test_no_selection_without_credits(self, vending_machine):
        """Test that buttons can't be selected without credits."""
        result = vending_machine.select_button(1)
        assert result is None
    
    def test_button_disabled_after_selection(self, vending_machine):
        """Test that button is disabled after first selection."""
        for _ in range(50):
            vending_machine.insert_coin()
        vending_machine.process_credits()
        
        vending_machine.select_button(1)
        result = vending_machine.select_button(2)
        assert result is None


class TestReset:
    """Tests for reset logic."""
    
    def test_reset_after_selection(self, vending_machine):
        """Test reset clears all state after a selection."""
        for _ in range(50):
            vending_machine.insert_coin()
        vending_machine.process_credits()
        vending_machine.select_button(1)
        
        vending_machine.reset()
        
        assert vending_machine.credits == 0
        assert vending_machine.cents == 0
        assert vending_machine.button_enabled is True
        assert vending_machine.servo1_triggered is False
    
    def test_reset_preserves_display_state(self, vending_machine):
        """Test reset returns to waiting display state."""
        for _ in range(50):
            vending_machine.insert_coin()
        vending_machine.process_credits()
        vending_machine.select_button(1)
        
        vending_machine.reset()
        
        assert vending_machine.display_state == "waiting"


class TestDisplay:
    """Tests for display logic."""
    
    def test_waiting_display(self, vending_machine):
        """Test display shows waiting message."""
        assert vending_machine.get_display_text() == "Insert $0.50"
    
    def test_thanks_display(self, vending_machine):
        """Test display shows thanks after selection."""
        for _ in range(50):
            vending_machine.insert_coin()
        vending_machine.process_credits()
        vending_machine.select_button(1)
        
        assert vending_machine.get_display_text() == "THANKS!"


class TestIntegration:
    """Integration tests for complete vending machine workflow."""
    
    def test_complete_purchase_workflow(self, vending_machine):
        """Test complete workflow: insert coins, select button, reset."""
        # Insert 50 cents
        for _ in range(50):
            vending_machine.insert_coin()
        
        # Process into credits
        assert vending_machine.process_credits() is True
        assert vending_machine.has_credits() is True
        
        # Select button A
        result = vending_machine.select_button(1)
        assert result == "A"
        assert vending_machine.servo1_triggered is True
        
        # Reset
        vending_machine.reset()
        assert vending_machine.credits == 0
        assert vending_machine.cents == 0
    
    def test_multiple_purchases(self, vending_machine):
        """Test multiple purchase cycles."""
        for purchase in range(3):
            # Insert coins for each purchase
            for _ in range(50):
                vending_machine.insert_coin()
            vending_machine.process_credits()
            
            # Select a button
            vending_machine.select_button((purchase % 4) + 1)
            
            # Reset for next purchase
            vending_machine.reset()
        
        # After 3 purchases, should have 3 credits used
        assert vending_machine.credits == 0
        assert vending_machine.cents == 0
