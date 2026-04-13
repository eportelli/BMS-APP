from flask import Flask, render_template
from flask_socketio import SocketIO
import serial
import threading

app = Flask(__name__)
socketio = SocketIO(app)
serial_port = serial.Serial('/dev/ttyUSB0', 115200, timeout=1)

def read_serial():
    while True:
        if serial_port.in_waiting:
            data = serial_port.readline().decode('utf-8').strip()
            print(f"Serial data: {data}")  # Debug print
            socketio.emit('serial_data', {'data': data})
            print("Emitted to client:", data)

threading.Thread(target=read_serial, daemon=True).start()

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)
