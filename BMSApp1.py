import threading
import time
import serial
from serial.tools import list_ports
from flask import Flask, render_template
from flask_socketio import SocketIO
import re


# Initialize Flask and SocketIO
app = Flask(__name__)
socketio = SocketIO(app, async_mode='threading')  # Using threading for compatibility

# Regular expression pattern for your line format
alarm_pattern = re.compile(
    r"Timer\s(?P<timer_num>\d+)\s\[(?P<label>[^\]]+)\]:\s(?P<dayofweek>\d+)\s(?P<start_hour>\d+)\s(?P<start_min>\d+)\s(?P<start_sec>\d+)\s(?P<end_hour>\d+)\s(?P<end_min>\d+)\s(?P<end_sec>\d+)\s(?P<scene1>\d+)\s(?P<scene2>\d+)"
)


def get_serial_port(port_name='/dev/ttyUSB0', baudrate=115200, timeout=1):
    try:
        port = serial.Serial(port_name, baudrate, timeout=timeout)
        print(f"Opened serial port {port.name} @ {baudrate} baud, open={port.is_open}")
        return port
    except serial.SerialException as e:
        available = [p.device for p in list_ports.comports()]
        print(f"Failed to open serial port {port_name}: {e}")
        print(f"Available serial ports: {available}")
        raise


serial_port = get_serial_port('/dev/ttyUSB0', 115200, timeout=1)

def read_serial(serial_port):
    """Read data from serial and emit to client via WebSocket."""
    while True:
        if serial_port.in_waiting:
            try:
                data = serial_port.readline().decode('utf-8').strip()
                match = alarm_pattern.match(data)
                if match:
                    alarm_data = match.groupdict()
                    print(f"Parsed alarm: {alarm_data}")  # Debug output
                    socketio.emit('alarm_update', alarm_data)
                else:
                    print(f"Emitting: {data}")  # Debug output
                    socketio.emit('serial_data', {'data': data})
            except Exception as e:
                print(f"Serial read error: {e}")
        else:
            time.sleep(0.1)

@socketio.on('send_serial')
def handle_send_serial(message):
    try:
        text = message.get('data', '')
        print(f"Sending to serial: {text}")
        serial_port.write((text + '\n').encode('utf-8'))  # add newline if required
    except Exception as e:
        print(f"Error writing to serial: {e}")


@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')

if __name__ == '__main__':
    serial_thread = threading.Thread(target=read_serial, args=(serial_port,), daemon=True)
    serial_thread.start()
    print("Starting Flask-SocketIO server...")
    socketio.run(app, host='0.0.0.0', port=5000)
