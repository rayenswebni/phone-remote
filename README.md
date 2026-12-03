# Phone Remote

Control your Windows computer's mouse and keyboard from a phone on the same Wi-Fi network.

## Download and use

1. Download `PhoneRemote.exe` from the [latest release](https://github.com/rayenswebni/phone-remote/releases/latest).
2. Run the executable on the computer you want to control. Allow it through Windows Firewall on **private networks** if prompted.
3. Scan the QR code in the console with your phone. Keep both devices connected to the same trusted Wi-Fi network.
4. Use the touchpad, keyboard, and buttons in the phone browser. Close the console window to stop the server.

The app generates a new access token each time it starts. The server uses HTTP and is intended for trusted local networks only: do not expose port 8000 to the internet or use port forwarding.

## Run from source

Requires Python 3.10 or later.

```powershell
python -m pip install -r requirements.txt
python server.py
```

## Build the Windows executable

```powershell
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --clean PhoneRemote.spec
```

The executable is created at `dist/PhoneRemote.exe`. Pushing a version tag such as `v1.0.1` builds the executable on Windows and attaches it to a GitHub Release.
