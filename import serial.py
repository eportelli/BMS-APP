import serial
import threading
import tkinter as tk
from tkinter import scrolledtext

# Serial Port Settings
SERIAL_PORT = '/dev/ttyUSB0' #'COM3'  # or '' on Linux/Mac
BAUD_RATE = 115200

# Setup serial connection
ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)

# GUI Application
class SerialApp:
    def __init__(self, master):
        self.master = master
        master.title("Serial Monitor")

        # Textbox to display received messages
        self.output_box = scrolledtext.ScrolledText(master, width=60, height=15)
        self.output_box.pack(padx=10, pady=10)

        # Entry to send data
        self.input_entry = tk.Entry(master, width=50)
        self.input_entry.pack(pady=5)

        # Send Button
        self.send_button = tk.Button(master, text="Send", command=self.send_data)
        self.send_button.pack(pady=5)

        # Start serial monitoring in background
        self.monitor_thread = threading.Thread(target=self.read_serial)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()

        # Label for displaying parsed output
        self.parsed_label = tk.Label(master, text="Parsed Output: ", font=('Courier', 10), justify='left', anchor="w", height=20, width=60)
        self.parsed_label.pack(pady=5, padx=10, fill="x")

    def send_data(self):
        data = self.input_entry.get()
        self.parsed_label.text= ""
        ser.write((data + '\n').encode())

    def read_serial(self):
        while True:
            try:
                line = ser.readline().decode().strip()
                if line:
                    # Simulate decryption: comma-delimited parsing
                    parts = line.split(',')
                    decrypted = f"Received Data: {parts}"
                    self.output_box.insert(tk.END, decrypted + "\n")
                    self.output_box.see(tk.END)
                    if line.startswith("**Out"):
                        parsed = self.parse_serial_message(line)
                        current_parsed_text = self.parsed_label.cget("text")
                        parsed_text =  current_parsed_text + "\n".join([f"Address: {a}, Value: {v:08b}" for a, v in parsed]) + "\n"
                        self.parsed_label.config(text = parsed_text)
            except Exception as e:
                print("Error reading serial:", e)
    
    def parse_serial_message(self, message):
        if not message.startswith("**Out,"):
            return None  # ignore other messages

        parsed = []
        # Remove "Out," and split remaining by comma
        payload = message[6:]  # cut off "Out,"
        pairs = payload.split(',')

        for pair in pairs:
            try:
                num_str, val_str = pair.split(':')
                num_byte = int(num_str) & 0xFF  # ensure it's byte-sized
                val_byte = int(val_str) & 0xFF
                parsed.append((num_byte, val_byte))
            except ValueError:
                print(f"Malformed pair skipped: {pair}")
                continue

        return parsed
    # Run the app
root = tk.Tk()
app = SerialApp(root)
root.mainloop()

