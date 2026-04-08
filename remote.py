import threading
import time
import tkinter as tk
from tkinter import ttk

import serial
import serial.tools.list_ports
import pyautogui


BAUDRATE = 9600


class RemoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PowerPoint Remote")
        self.root.geometry("320x180")
        self.root.resizable(False, False)

        self.running = True
        self.serial_connection = None

        self.status_var = tk.StringVar(value="Searching for Arduino...")
        self.action_var = tk.StringVar(value="Waiting...")
        self.port_var = tk.StringVar(value="Port: not connected")

        frame = ttk.Frame(root, padding=15)
        frame.pack(fill="both", expand=True)

        title = ttk.Label(frame, text="PowerPoint Remote", font=("Arial", 14, "bold"))
        title.pack(pady=(0, 12))

        self.status_label = ttk.Label(frame, textvariable=self.status_var, font=("Arial", 10))
        self.status_label.pack(pady=4)

        self.port_label = ttk.Label(frame, textvariable=self.port_var, font=("Arial", 10))
        self.port_label.pack(pady=4)

        self.action_label = ttk.Label(frame, textvariable=self.action_var, font=("Arial", 12, "bold"))
        self.action_label.pack(pady=(12, 10))

        self.close_button = ttk.Button(frame, text="Close", command=self.close_app)
        self.close_button.pack(pady=5)

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

        worker = threading.Thread(target=self.serial_worker, daemon=True)
        worker.start()

    def set_status(self, text):
        self.root.after(0, lambda: self.status_var.set(text))

    def set_action(self, text):
        self.root.after(0, lambda: self.action_var.set(text))

    def set_port(self, text):
        self.root.after(0, lambda: self.port_var.set(text))

    def find_arduino_port(self):
        ports = serial.tools.list_ports.comports()
        for port in ports:
            try:
                ser = serial.Serial(port.device, BAUDRATE, timeout=1)
                time.sleep(2)
                return ser, port.device
            except Exception:
                continue
        return None, None

    def serial_worker(self):
        while self.running:
            if self.serial_connection is None:
                self.set_status("Searching for Arduino...")
                self.set_port("Port: not connected")

                ser, port_name = self.find_arduino_port()
                if ser is not None:
                    self.serial_connection = ser
                    self.set_status("Connected")
                    self.set_port(f"Port: {port_name}")
                    self.set_action("Waiting...")
                else:
                    time.sleep(2)
                    continue

            try:
                line = self.serial_connection.readline().decode(errors="ignore").strip()

                if line == "NEXT":
                    pyautogui.press("right")
                    self.set_action("Forward")
                    self.root.after(700, lambda: self.action_var.set("Waiting..."))

                elif line == "PREV":
                    pyautogui.press("left")
                    self.set_action("Back")
                    self.root.after(700, lambda: self.action_var.set("Waiting..."))

            except Exception:
                try:
                    self.serial_connection.close()
                except Exception:
                    pass

                self.serial_connection = None
                self.set_status("Disconnected")
                self.set_port("Port: not connected")
                self.set_action("Waiting...")
                time.sleep(2)

    def close_app(self):
        self.running = False
        try:
            if self.serial_connection is not None:
                self.serial_connection.close()
        except Exception:
            pass
        self.root.destroy()


def main():
    pyautogui.FAILSAFE = False
    root = tk.Tk()
    app = RemoteApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()