"""embedded_mocks.py — Re-implementation of Arduino functions for Python testing.

Arduino .ino/.cpp files cannot be imported in Python. Instead, we re-implement
the core algorithms used in the embedded code so they can be tested in Python.
"""


def arduino_map(x, in_min, in_max, out_min, out_max):
    """Re-implement Arduino's map() function.
    
    Maps a number from one range to another.
    
    Args:
        x: The number to map
        in_min: The lower bound of the input range
        in_max: The upper bound of the input range
        out_min: The lower bound of the output range
        out_max: The upper bound of the output range
    
    Returns:
        The mapped value
    """
    return (x - in_min) * (out_max - out_min) // (in_max - in_min) + out_min


def arduino_constrain(x, a, b):
    """Re-implement Arduino's constrain() function.
    
    Constrain a value to be within a range.
    
    Args:
        x: The value to constrain
        a: The minimum value of the range
        b: The maximum value of the range
    
    Returns:
        The constrained value
    """
    if x < a:
        return a
    elif x > b:
        return b
    return x


class MockUART:
    """Mock for Arduino Serial/UART communication."""
    
    def __init__(self, baudrate=9600):
        self.baudrate = baudrate
        self.buffer = []
        self.enabled = True
    
    def begin(self, baudrate):
        """Initialize UART with given baudrate."""
        self.baudrate = baudrate
        self.buffer = []
    
    def print(self, data):
        """Simulate printing data to UART."""
        if self.enabled:
            self.buffer.append(str(data))
    
    def println(self, data):
        """Simulate printing data with newline to UART."""
        if self.enabled:
            self.buffer.append(str(data) + "\n")
    
    def available(self):
        """Check if data is available to read."""
        return len(self.buffer) > 0
    
    def read(self):
        """Read data from buffer."""
        if self.buffer:
            return self.buffer.pop(0)
        return None
    
    def flush(self):
        """Flush the buffer."""
        self.buffer = []
