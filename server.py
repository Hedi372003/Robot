from flask import Flask, render_template, request
import socket

app = Flask(__name__)

ROBOT_IP = "127.0.0.1"
PORT = 5001


def send_command(cmd):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((ROBOT_IP, PORT))
    s.send(cmd.encode())
    s.close()


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/webrtc")
def webrtc():
    return render_template("webrtc.html")

@app.route("/emotion", methods=["POST"])
def emotion():
    cmd = request.form["emotion"]
    send_command(cmd)
    return "OK"

@app.route("/camera")
def camera():
    return render_template("camera.html")

if __name__ == "__main__":
    app.run(debug=True)