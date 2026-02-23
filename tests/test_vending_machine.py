import pytest
from unittest.mock import MagicMock, patch
import sys

# Add tests directory to path for imports
sys.path.insert(0, 'tests')
sys.path.insert(0, '')

from embedded_mocks import arduino_map, arduino_constrain, analog_to_voltage


class MockTouchScreen:
    """Mock for TouchScreen library."""
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
        self.pressureThreshhold = 100


class MockTSPoint:
    """Mock for TSPoint structure."""
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z


class MockServo:
    """Mock for Servo library."""
    def __init__(self):
        self.attached_pin = None
        self.detached = False
    
    def attach(self, pin):
        self.attached_pin = pin
        self.detached = False
    
    def detach(self):
        self.detached = True


class MockTFTLCD:
    """Mock for Adafruit_TFTLCD library."""
    def __init__(self):
        self.text = []
        self.rectangles = []
        self.fill_color = None
        self.cursor = (0, 0)
        self.text_color = None
        self.text_size = 1
    
    def fillScreen(self, color):
        self.fill_color = color
    
    def fillRect(self, x, y, w, h, color):
        self.rectangles.append({'x': x, 'y': y, 'w': w, 'h': h, 'color': color})
    
    def drawRect(self, x, y, w, h, color):
        pass  # Just track fills
    
    def setCursor(self, x, y):
        self.cursor = (x, y)
    
    def setTextColor(self, color):
        self.text_color = color
    
    def setTextSize(self, size):
        self.text_size = size
    
    def print(self, text):
        self.text.append(str(text))


class MockSerial:
    """Mock for Serial communication."""
    def __init__(self):
        self.baud = None
        self.output = []
    
    def begin(self, baud):
        self.baud = baud
    
    def print(self, text):
        self.output.append(str(text))


class VendingMachineState:
    """Python re-implementation of vending machine state logic."""
    
    def __init__(self, target_cents=50):
        self.cents = 0
        self.credits = 0
        self.target_cents = target_cents
        self.button_enabled = True
    
    def add_coin(self):
        """Simulate adding a coin (1 cent)."""
        self.cents += 1
    
    def process_credits(self):
        """Process coins to convert to credits."""
        if self.cents >= self.target_cents:
            self.credits += 1
            self.cents -= self.target_cents
            return True
        return False
    
    def has_credits(self):
        """Check if user has credits available."""
        return self.credits > 0
    
    def use_credit(self):
        """Use a credit (reset state)."""
        if self.credits > 0:
            self.credits -= 1
            self.cents = 0
            self.button_enabled = True
    
    def get_display_text(self):
        """Generate display text based on current state."""
        if self.credits == 0:
            if self.cents == 0:
                return "$0.00"
            else:
                return f"$0.{self.cents}"
        return f"Credits: {self.credits}"
    
    def get_button_region(self, x, y):
        """Determine which button region was touched."""
        # Button regions from the Arduino code
        # Choice 1: x=10-145, y=80-140
        # Choice 2: x=175-310, y=80-140
        # Choice 3: x=10-145, y=160-220
        # Choice 4: x=175-310, y=160-220
        
        if 10 <= x <= 145 and 80 <= y <= 140:
            return 1
        elif 175 <= x <= 310 and 80 <= y <= 140:
            return 2
        elif 10 <= x <= 145 and 160 <= y <= 220:
            return 3
        elif 175 <= x <= 310 and 160 <= y <= 220:
            return 4
        return 0


# Constants matching Arduino code
TARGET_CENTS = 50
SERVODELAY = 5000


def test_vending_machine_initial_state():
    """Test that vending machine starts in correct initial state."""
    vm = VendingMachineState()
    assert vm.cents == 0
    assert vm.credits == 0
    assert vm.button_enabled is True


def test_add_coin():
    """Test adding coins increments cents counter."""
    vm = VendingMachineState()
    vm.add_coin()
    assert vm.cents == 1
    vm.add_coin()
    assert vm.cents == 2


def test_convert_cents_to_credits():
    """Test that 50 cents converts to 1 credit."""
    vm = VendingMachineState()
    for _ in range(TARGET_CENTS):
        vm.add_coin()
    
    assert vm.cents == TARGET_CENTS
    assert vm.process_credits() is True
    assert vm.credits == 1
    assert vm.cents == 0


def test_partial_credits_not_converted():
    """Test that less than 50 cents doesn't convert to credit."""
    vm = VendingMachineState()
    for _ in range(25):
        vm.add_coin()
    
    assert vm.cents == 25
    assert vm.process_credits() is False
    assert vm.credits == 0


def test_multiple_credits_accumulation():
    """Test accumulating multiple credits."""
    vm = VendingMachineState()
    
    # First credit
    for _ in range(TARGET_CENTS):
        vm.add_coin()
    vm.process_credits()
    assert vm.credits == 1
    
    # Second credit (add another 50 cents)
    for _ in range(TARGET_CENTS):
        vm.add_coin()
    vm.process_credits()
    assert vm.credits == 2


def test_use_credit():
    """Test using a credit resets state."""
    vm = VendingMachineState()
    
    # Add credits
    for _ in range(TARGET_CENTS):
        vm.add_coin()
    vm.process_credits()
    
    assert vm.credits == 1
    vm.use_credit()
    assert vm.credits == 0
    assert vm.cents == 0
    assert vm.button_enabled is True


def test_has_credits_check():
    """Test has_credits method."""
    vm = VendingMachineState()
    assert vm.has_credits() is False
    
    for _ in range(TARGET_CENTS):
        vm.add_coin()
    vm.process_credits()
    assert vm.has_credits() is True


def test_display_text_no_credits():
    """Test display text generation when no credits."""
    vm = VendingMachineState()
    assert vm.get_display_text() == "$0.00"
    
    vm.add_coin()
    assert vm.get_display_text() == "$0.1"
    
    vm.add_coin()
    assert vm.get_display_text() == "$0.2"


def test_display_text_with_credits():
    """Test display text generation when credits available."""
    vm = VendingMachineState()
    
    for _ in range(TARGET_CENTS):
        vm.add_coin()
    vm.process_credits()
    
    assert vm.get_display_text() == "Credits: 1"


def test_button_region_detection():
    """Test touch screen button region detection."""
    vm = VendingMachineState()
    
    # Choice 1: top-left
    assert vm.get_button_region(75, 110) == 1
    
    # Choice 2: top-right
    assert vm.get_button_region(240, 110) == 2
    
    # Choice 3: bottom-left
    assert vm.get_button_region(75, 190) == 3
    
    # Choice 4: bottom-right
    assert vm.get_button_region(240, 190) == 4
    
    # Outside all regions
    assert vm.get_button_region(0, 0) == 0
    assert vm.get_button_region(200, 200) == 4  # Inside choice 4 region


def test_button_enabled_state():
    """Test button enabled/disabled state."""
    vm = VendingMachineState()
    assert vm.button_enabled is True
    
    vm.button_enabled = False
    assert vm.button_enabled is False
    
    # Add credits first, then use credit to re-enable button
    for _ in range(TARGET_CENTS):
        vm.add_coin()
    vm.process_credits()
    vm.use_credit()
    assert vm.button_enabled is True


def test_arduino_map_function():
    """Test Arduino map function implementation."""
    # Test basic mapping (Arduino map is inclusive of upper bound)
    assert arduino_map(512, 0, 1023, 0, 320) == 160
    assert arduino_map(0, 0, 1023, 0, 320) == 0
    assert arduino_map(1023, 0, 1023, 0, 320) == 320
    # (500-204)*(320-0)/(948-204) + 0 = 296*320/744 = 127.5 ≈ 127
    assert arduino_map(500, 204, 948, 0, 320) == 127


def test_arduino_constrain_function():
    """Test Arduino constrain function implementation."""
    assert arduino_constrain(50, 0, 100) == 50
    assert arduino_constrain(-10, 0, 100) == 0
    assert arduino_constrain(150, 0, 100) == 100


def test_full_vending_machine_workflow():
    """Test complete vending machine workflow."""
    vm = VendingMachineState()
    
    # 1. Start with no credits
    assert vm.credits == 0
    assert vm.cents == 0
    
    # 2. Insert coins to reach target
    for _ in range(TARGET_CENTS):
        vm.add_coin()
    
    # 3. Process credits
    assert vm.process_credits() is True
    assert vm.credits == 1
    assert vm.cents == 0
    
    # 4. User selects a choice
    assert vm.has_credits() is True
    vm.use_credit()
    
    # 5. State should be reset
    assert vm.credits == 0
    assert vm.cents == 0
    assert vm.button_enabled is True


def test_servo_activation_logic():
    """Test servo activation simulation."""
    servo = MockServo()
    
    # Simulate Servo1 activation
    servo.attach(45)
    assert servo.attached_pin == 45
    assert servo.detached is False
    
    # Simulate delay and detach
    servo.detach()
    assert servo.detached is True


def test_tft_display_operations():
    """Test TFT display operations."""
    display = MockTFTLCD()
    
    # Test fill screen
    display.fillScreen(0x0000)  # BLACK
    assert display.fill_color == 0x0000
    
    # Test fill rectangle
    display.fillRect(10, 20, 100, 50, 0xF800)  # RED
    assert len(display.rectangles) == 1
    assert display.rectangles[0]['x'] == 10
    assert display.rectangles[0]['y'] == 20
    assert display.rectangles[0]['w'] == 100
    assert display.rectangles[0]['h'] == 50
    assert display.rectangles[0]['color'] == 0xF800


def test_serial_communication():
    """Test serial communication simulation."""
    serial = MockSerial()
    serial.begin(9600)
    assert serial.baud == 9600
    
    serial.print("Starting...")
    assert "Starting..." in serial.output


def test_coin_interrupt_simulation():
    """Test coin interrupt handler simulation."""
    vm = VendingMachineState()
    initial_cents = vm.cents
    
    # Simulate coin interrupt
    vm.add_coin()
    
    assert vm.cents == initial_cents + 1


def test_button_enabled_prevents_multiple_presses():
    """Test that button enabled flag prevents multiple presses."""
    vm = VendingMachineState()
    
    # Simulate first press
    vm.button_enabled = False
    
    # Try to use credit (button disabled)
    for _ in range(TARGET_CENTS):
        vm.add_coin()
    vm.process_credits()
    
    # Button should still be disabled
    assert vm.button_enabled is False
    
    # After reset, button should be enabled
    vm.use_credit()
    assert vm.button_enabled is True


def test_edge_case_zero_credits():
    """Test edge case of zero credits and zero cents."""
    vm = VendingMachineState()
    
    assert vm.credits == 0
    assert vm.cents == 0
    assert vm.has_credits() is False
    assert vm.get_display_text() == "$0.00"


def test_edge_case_exactly_target_cents():
    """Test edge case of exactly target cents."""
    vm = VendingMachineState()
    
    for _ in range(TARGET_CENTS):
        vm.add_coin()
    
    assert vm.cents == TARGET_CENTS
    assert vm.process_credits() is True
    assert vm.credits == 1
    assert vm.cents == 0


def test_edge_case_one_less_than_target():
    """Test edge case of one cent less than target."""
    vm = VendingMachineState()
    
    for _ in range(TARGET_CENTS - 1):
        vm.add_coin()
    
    assert vm.cents == TARGET_CENTS - 1
    assert vm.process_credits() is False
    assert vm.credits == 0


def test_multiple_coin_insertions():
    """Test multiple coin insertions at once."""
    vm = VendingMachineState()
    
    # Insert 10 coins at once
    for _ in range(10):
        vm.add_coin()
    
    assert vm.cents == 10
    assert vm.process_credits() is False
    
    # Insert 40 more to reach target
    for _ in range(40):
        vm.add_coin()
    
    assert vm.cents == 50
    assert vm.process_credits() is True
    assert vm.credits == 1


def test_button_region_boundaries():
    """Test button region boundary conditions."""
    vm = VendingMachineState()
    
    # Choice 1 boundaries
    assert vm.get_button_region(10, 80) == 1  # Top-left corner
    assert vm.get_button_region(145, 140) == 1  # Bottom-right corner
    assert vm.get_button_region(9, 80) == 0  # Just outside left
    assert vm.get_button_region(146, 80) == 0  # Just