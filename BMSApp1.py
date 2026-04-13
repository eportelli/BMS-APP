import threading
import serial
from flask import Flask, render_template
from flask_socketio import SocketIO
import re


# Initialize Flask and SocketIO
app = Flask(__name__)
socketio = SocketIO(app, async_mode='threading')  # Using threading for compatibility

# Configure serial port (adjust path and baudrate as needed)
serial_port = serial.Serial('/dev/ttyUSB0', 115200, timeout=1)

# Regular expression pattern for your line format
alarm_pattern = re.compile(
    r"Alarm\s(?P<alarm_num>\d+)\s(?P<status>ON|OFF)\s-(?P<time>\d+:\d+:\d+)\s-\sNow:(?P<now>\d+)\sstart:(?P<start>\d+)\send:(?P<end>\d+)"
)

def read_serial():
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

@socketio.on('send_serial')
def handle_send_serial(message):
    try:
        text = message.get('data', '')
        print(f"Sending to serial: {text}")
        serial_port.write((text + '\n').encode('utf-8'))  # add newline if required
    except Exception as e:
        print(f"Error writing to serial: {e}")


# Start serial reading thread
# serial_thread = threading.Thread(target=read_serial, daemon=True)
# serial_thread.start()

@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')

if __name__ == '__main__':
    threading.Thread(target=read_serial, daemon=True).start()
    print("Starting Flask-SocketIO server...")
    socketio.run(app, host='0.0.0.0', port=5000)
