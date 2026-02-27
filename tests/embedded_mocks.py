"""embedded_mocks.py — Mock implementations for Arduino C/C++ functions.

This module provides Python implementations of Arduino functions that can't
be directly imported in Python, allowing tests to verify embedded logic.
"""


def arduino_map(x, in_min, in_max, out_min, out_max):
    """Python implementation of Arduino's map() function.
    
    Maps a number from one range to another.
    """
    return int((x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)


def arduino_constrain(x, a, b):
    """Python implementation of Arduino's constrain() function.
    
    Constrain a value to be within a range.
    """
    return max(a, min(x, b))


class MockUART:
    """Mock UART/Serial interface for testing."""
    
    def __init__(self):
        self.buffer = []
        self.received = []
        self.baud_rate = 9600
        self._is_open = True
    
    def begin(self, baud_rate):
        """Initialize UART with specified baud rate."""
        self.baud_rate = baud_rate
        self._is_open = True
    
    def end(self):
        """Close the UART connection."""
        self._is_open = False
    
    def available(self):
        """Return number of bytes available for reading."""
        return len(self.received)
    
    def read(self):
        """Read and return a single byte."""
        if self.received:
            return self.received.pop(0)
        return -1
    
    def readString(self):
        """Read available data as string."""
        data = ''.join(chr(b) for b in self.received)
        self.received = []
        return data
    
    def print(self, data):
        """Send data over UART."""
        if self._is_open:
            self.buffer.append(str(data))
    
    def println(self, data):
        """Send data with newline over UART."""
        if self._is_open:
            self.buffer.append(str(data) + '\n')
    
    def write(self, data):
        """Write data to UART."""
        if self._is_open:
            if isinstance(data, str):
                self.buffer.append(data)
            else:
                self.buffer.append(chr(data))
    
    def flush(self):
        """Wait for transmission to complete."""
        pass
    
    def send_data(self, data):
        """Simulate receiving data (for testing)."""
        if isinstance(data, str):
            self.received.extend(ord(c) for c in data)
        else:
            self.received.append(data)
