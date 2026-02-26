"""Python re-implementation of vending machine core logic."""


class VendingMachine:
    """Re-implementation of the Arduino vending machine logic."""
    
    def __init__(self):
        self.cents = 0
        self.credits = 0
        self.target_cents = 50
        self.button_enabled = True
        self.servo_positions = [45, 46, 50, 52]
        self.servo_delays = [5000, 5000, 5000, 5000]
    
    def add_coin(self):
        """Simulate adding a coin (called by coin interrupt)."""
        self.cents += 1
    
    def process_credit(self):
        """Process credits when target cents reached."""
        if self.cents >= self.target_cents:
            self.credits += 1
            self.cents -= self.target_cents
            return True
        return False
    
    def get_credits(self):
        """Get current credit count."""
        return self.credits
    
    def get_cents(self):
        """Get current cents count."""
        return self.cents
    
    def reset(self):
        """Reset machine state after purchase."""
        self.credits = 0
        self.cents = 0
        self.button_enabled = True
    
    def select_item(self, x, y):
        """Select item based on touch coordinates.
        
        Returns servo index (0-3) if valid touch, None otherwise.
        """
        if not self.button_enabled:
            return None
        
        # Map coordinates (from Arduino code)
        # p.x = map(p.x, TS_MAXX, TS_MINX, 0, 320)
        # p.y = map(p.y, TS_MAXY, TS_MINY, 0, 240)
        
        # After mapping, check which button was pressed
        # Button areas (from Arduino code):
        # Choice A: x>10 && x<145 && y>80 && y<140
        # Choice B: x>175 && x<310 && y>80 && y<140
        # Choice C: x>10 && x<145 && y>160 && y<220
        # Choice D: x>175 && x<310 && y>160 && y<220
        
        if 10 < x < 145 and 80 < y < 140:
            self.button_enabled = False
            return 0  # Choice A
        elif 175 < x < 310 and 80 < y < 140:
            self.button_enabled = False
            return 1  # Choice B
        elif 10 < x < 145 and 160 < y < 220:
            self.button_enabled = False
            return 2  # Choice C
        elif 175 < x < 310 and 160 < y < 220:
            self.button_enabled = False
            return 3  # Choice D
        return None
    
    def get_servo_position(self, index):
        """Get servo position for given index."""
        if 0 <= index < len(self.servo_positions):
            return self.servo_positions[index]
        return None
    
    def get_servo_delay(self, index):
        """Get servo delay for given index."""
        if 0 <= index < len(self.servo_delays):
            return self.servo_delays[index]
        return None
    
    def activate_servo(self, index):
        """Simulate servo activation."""
        pos = self.get_servo_position(index)
        delay = self.get_servo_delay(index)
        return {'position': pos, 'delay': delay}
    
    def update_credits_display(self):
        """Generate credit display string."""
        if self.cents == 0:
            return "$0.00"
        else:
            return f"$0.{self.cents}"
