# Portable Robot Client

Copy this folder to the robot PC.

## Files

- `server.py`: small Flask app for the robot connection UI
- `.env.example`: robot configuration file
- `requirements.txt`: Python dependency list
- `start-robot.bat`: quick start on Windows

## Setup on the robot PC

1. Install Python 3.
2. Open a terminal in this folder.
3. Run:

```powershell
py -3 -m pip install -r requirements.txt
copy .env.example .env
```

4. Edit `.env` and replace `ADMIN_PC_IP` with the IP of the PC running the backend.
5. Start the robot app:

```powershell
py -3 server.py
```

6. Open:

```text
http://ROBOT_PC_IP:5003/camera
```

## What to set in `.env`

```env
WEB_HOST=0.0.0.0
WEB_PORT=5003
ROBOT_SIGNALING_URL=ws://ADMIN_PC_IP:5002
```

## Admin PC reminder

The backend/signaling server must be running on the admin PC and port `5002` must be reachable from the robot PC.
