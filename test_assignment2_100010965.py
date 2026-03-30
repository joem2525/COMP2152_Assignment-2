"""
Unit Tests for Assignment 2 — Port Scanner
"""

import unittest

# TODO: Import your classes and common_ports from assignment2_studentID
# from assignment2_studentID import PortScanner, common_ports

from assignment2_100010965 import PortScanner, common_ports

class TestPortScanner(unittest.TestCase):

    def test_scanner_initialization(self):
        """Test that PortScanner initializes with correct target and empty results list."""
        # TODO: Create a PortScanner with target "127.0.0.1"
        # TODO: Assert scanner.target equals "127.0.0.1"
        # TODO: Assert scanner.scan_results is an empty list
        ps = PortScanner("127.0.0.1")
        assert ps.target == "127.0.0.1"
        assert ps.scan_results == []


    def test_common_ports_dict(self):
        """Test that common_ports dictionary has correct entries."""
        # TODO: Assert common_ports[80] equals "HTTP"
        # TODO: Assert common_ports[22] equals "SSH"
        assert common_ports[22] == "SSH"
        assert common_ports[80] == "HTTP"

    def test_invalid_target(self):
        """Test that setter rejects empty string target."""
        # TODO: Create a PortScanner with target "127.0.0.1"
        # TODO: Try setting scanner.target = "" (empty string)
        # TODO: Assert scanner.target is still "127.0.0.1"
        ps = PortScanner("127.0.0.1")
        ps.target = ""
        assert ps.target == "127.0.0.1"


    def test_get_open_ports_filters_correctly(self):
        """Test that get_open_ports returns only Open ports."""
        ps = PortScanner("127.0.0.1")
        ps.scan_results = [(22, "Open", "SSH"), (23, "Closed", "Telnet"), (80, "Open", "HTTP")]
        open_port_results = ps.get_open_ports()
        expected_open_ports = [(22, "Open", "SSH"), (80, "Open", "HTTP")]
        assert open_port_results == expected_open_ports


if __name__ == "__main__":
    unittest.main()
