"""embedded_mocks.py — Arduino-like functions for testing embedded C algorithms."""


def arduino_map(x, in_min, in_max, out_min, out_max):
    """Map a value from one range to another (Arduino map function)."""
    return (x - in_min) * (out_max - out_min) // (in_max - in_min) + out_min


def arduino_constrain(x, a, b):
    """Constrain a value to be within a range (Arduino constrain function)."""
    return max(a, min(x, b))


class MockUART:
    """Mock for Arduino Serial/UART communication."""
    
    def __init__(self):
        self.buffer = ""
    
    def begin(self, baud_rate):
        """Initialize UART with given baud rate."""
        self.baud_rate = baud_rate
        self.buffer = ""
    
    def print(self, data):
        """Print data to the buffer."""
        self.buffer += str(data)
    
    def println(self, data):
        """Print data with newline to the buffer."""
        self.buffer += str(data) + "\n"
    
    def available(self):
        """Return number of bytes available for reading."""
        return len(self.buffer)
    
    def read(self):
        """Read one byte from buffer."""
        if self.buffer:
            char = self.buffer[0]
            self.buffer = self.buffer[1:]
            return ord(char)
        return -1
    
    def flush(self):
        """Flush the buffer."""
        self.buffer = ""
