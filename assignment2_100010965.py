"""
Author: Joe MacDonald
Assignment: #2
Description: Port Scanner — A tool that scans a target machine for open network ports
"""

# TODO: Import the required modules (Step ii)
# socket, threading, sqlite3, os, platform, datetime
import socket
import threading
import sqlite3
import os
import platform
import datetime
from sqlite3 import SQLITE_ERROR

# TODO: Print Python version and OS name (Step iii)
print(f"Python Version: {platform.python_version()}")
print(f"OS Name: {os.name}")

# TODO: Create the common_ports dictionary (Step iv)
# Add a 1-line comment above it explaining what it stores
# create a dictionary called "common_ports"
common_ports = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    3306: "MySQL",
    3389: "RDP",
    8080: "HTTP-Alt"
}

# TODO: Create the NetworkTool parent class (Step v)
# - Constructor: takes target, stores as private self.__target
# - @property getter for target
# - @target.setter with empty string validation
# - Destructor: prints "NetworkTool instance destroyed"
class NetworkTool:
    def __init__(self, target):
        self._target = target

    @property
    def target(self):
        return self._target

    @target.setter
    def target(self, value):
        if value == "":
            value = "127.0.0.1"
        self._target = value

    def __del__(self):
        print("NetworkTool instance destroyed")



# Q3: What is the benefit of using @property and @target.setter?
# TODO: Your 2-4 sentence answer here... (Part 2, Q3)
# Properties can perform error handling, data formating and data validation.
# when the user sets or retrieves the data to the property.

# Q1: How does PortScanner reuse code from NetworkTool?
# TODO: Your 2-4 sentence answer here... (Part 2, Q1)
# Since PortScanner inherits the Target property and the destructor function from the NetworkTool then
# the PortScanner class will automatically use the parent code when Target or destructor is called.

# TODO: Create the PortScanner child class that inherits from NetworkTool (Step vi)
# - Constructor: call super().__init__(target), initialize self.scan_results = [], self.lock = threading.Lock()
# - Destructor: print "PortScanner instance destroyed", call super().__del__()
class PortScanner(NetworkTool):
    def __init__(self, target):
        super().__init__(target)
        self.scan_results = []
        self.lock = threading.Lock()

    def __del__(self):
        print("PortScanner instance destroyed")
        super().__del__()


# - scan_port(self, port):
#     Q4: What would happen without try-except here?
#     Without out a try except then the program would hard crash if it was not able to access a port and it
#     would not close any resource that were open during the program's runtime
#
#     - try-except with socket operations
#     - Create socket, set timeout, connect_ex
#     - Determine Open/Closed status
#     - Look up service name from common_ports (use "Unknown" if not found)
#     - Acquire lock, append (port, status, service_name) tuple, release lock
#     - Close socket in finally block
#     - Catch socket.error, print error message

    def scan_port(self, port):
        try:
            service_name = ""
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1)
            result = s.connect_ex((self.target, port))
            if result == 0:
                service_name = common_ports.get(port, "Unknown")
                print(f"{service_name} port {port}: OPEN")
            else:
                print(f"Port {port}: CLOSED")
            with self.lock:
                self.scan_results.append((port, result, service_name))

        except socket.error as e:
            print(f"Error scanning port {port} - {e}")
        finally:
            s.close()

#     - Use list comprehension to return only "Open" results
    def get_open_ports(self):
        return [x for x in self.scan_results if x[1] == 0 or x[1].lower() == "open"]

#
#     Q2: Why do we use threading instead of scanning one port at a time?
#     TODO: Your 2-4 sentence answer here... (Part 2, Q2)
#     Scanning one port at a time would be slow. Threading allows scanning multiple ports at a time.
#
    def scan_range(self, start_port, end_port):
        threads = []

        for port in range(start_port, end_port):
            t = threading.Thread(target=self.scan_port, args=(port,))
            threads.append(t)
            t.start()

        for thread in threads:
            thread.join()


# TODO: Create save_results(target, results) function (Step vii)
# - Connect to scan_history.db
# - CREATE TABLE IF NOT EXISTS scans (id, target, port, status, service, scan_date)
# - INSERT each result with datetime.datetime.now()
# - Commit, close
# - Wrap in try-except for sqlite3.Error

    def save_results(self, target, results):
        try:
            conn = sqlite3.connect("scan_history.db")
            cursor = conn.cursor()
            cursor.execute("""
                           CREATE TABLE IF NOT EXISTS scans(
                                                               id INTEGER PRIMARY KEY AUTOINCREMENT,
                                                               target TEXT,
                                                               port INTEGER,
                                                               status TEXT,
                                                               service TEXT,
                                                               scan_date TEXT)
                           """)

            for port, result, service_name in results:
                status = "open" if result == 0 else "closed"
                cursor.execute("INSERT INTO scans (target, port, status, service, scan_date) VALUES (?, ?, ?, ?, ?)",
                                      (target, port, status, service_name, str(datetime.datetime.now())))
            conn.commit()
        except sqlite3.Error as e:
            print(f"Error: {e}")
        finally:
            conn.close()


# TODO: Create load_past_scans() function (Step viii)
# - Connect to scan_history.db
# - SELECT all from scans
# - Print each row in readable format
# - Handle missing table/db: print "No past scans found."
# - Close connection
    def load_past_scans(self):
        try:
            conn = sqlite3.connect("scan_history.db")
            data = conn.execute("SELECT * FROM scans").fetchall()
            if not data:
                print("No scans found")
            else:
                for id, target, port, status, service_name, scan_date in data:
                    print(f"Target: {target}, Port: {port}, Status: {status}, Service: {service_name}, Scan Date: {scan_date}")

        except sqlite3.Error as e:
            print(f"Error: {e}")
        finally:
            conn.close()


# ============================================================
# MAIN PROGRAM
# ============================================================
if __name__ == "__main__":
    # TODO: Get user input with try-except (Step ix)
    # - Target IP (default "127.0.0.1" if empty)
    # - Start port (1-1024)
    # - End port (1-1024, >= start port)
    # - Catch ValueError: "Invalid input. Please enter a valid integer."
    # - Range check: "Port must be between 1 and 1024."

    try:
        target_ip = input("Enter an ip address to scan (default is 127.0.0.1): ") or "127.0.0.1"
        start_port = int(input("Enter starting port (1-1024): ") or "1")
        end_port = int(input("Enter ending port (1-1024): ") or "1024")
    except ValueError:
        print(f"Invalid input. Please enter a valid integer.")

    if 1 <= start_port <= 1024:
        print("Start Port's value must be between 1-1024")
    if 1 <= end_port <= 1024:
        print("End Port's Value must be between 1-1024")



    # TODO: After valid input (Step x)
    # - Create PortScanner object
    # - Print "Scanning {target} from port {start} to {end}..."
    # - Call scan_range()
    # - Call get_open_ports() and print results
    # - Print total open ports found
    # - Call save_results()
    # - Ask "Would you like to see past scan history? (yes/no): "
    # - If "yes", call load_past_scans()
    ps = PortScanner(target_ip)
    print(f"Scanning {target_ip} from port {start_port} to {end_port}...")
    ps.scan_range(start_port, end_port)
    open_ports = ps.get_open_ports()
    print(f"{open_ports}")
    print(f"Total open ports: {len(open_ports)}")
    ps.save_results(target_ip, open_ports)
    scan_history_flag = input("Do you want to see past scan history? (yes/no) ") or "no"
    if scan_history_flag.lower() == "yes":
        ps.load_past_scans()


# Q5: New Feature Proposal
# TODO: Your 2-3 sentence description here... (Part 2, Q5)
# Diagram: See diagram_studentID.png in the repository root
# I would add a check to see if the ports are secured by expired or invalid certificates
# Using python ssl library, we could validate if certificates are still valid
# Unfortunately, I was not able to come up with the flowchart for it.