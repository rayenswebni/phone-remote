import secrets
import socket
import sys
from pathlib import Path

import qrcode
from aiohttp import web
from Backend import backend



def machine_ip():
    """The address other devices on the same Wi-Fi can reach this computer at."""
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return None
    finally:
        sock.close()


def qr_code(url):
    if qrcode is None:
        print("Error: cannot print QR code because the 'qrcode' package is not installed.")
        return  

    qr = qrcode.QRCode(border=2)
    qr.add_data(url)
    qr.make(fit=True)
    qr.print_ascii(invert=True)


def create_app(ip, port, token,backend):
    async def index(request):
        if not secrets.compare_digest(request.query.get("token", ""), token):
            raise web.HTTPForbidden(text="Invalid or missing token")
        return web.FileResponse(
            Path(__file__).with_name("index.html"),
            headers={"Cache-Control": "no-store"},
        )
    

    async def socket_handler(request):
        if not secrets.compare_digest(request.query.get("t", ""), token):
            raise web.HTTPForbidden(text="Invalid or missing token")

        ws = web.WebSocketResponse(heartbeat=20, max_msg_size=16 * 1024)
        await ws.prepare(request)
        print(f"phone connected ({request.remote})")

        try:
            async for message in ws:
                backend.action(message.data)
        finally:
            backend.release_all()

        return ws


    app = web.Application()
    app.add_routes([web.get("/", index),web.get("/ws",socket_handler)])
    return app
    



def main():
    ip = machine_ip()
    backEndINput = backend()
    if ip is None:
        sys.exit("could not detect your IP address")
    token = secrets.token_urlsafe(32)
    url = f"http://{ip}:{8000}/?token={token}"
    print(f"Phone Remote: {url}\n")
    qr_code(url)
    try:
        web.run_app(create_app(ip, 8000, token,backEndINput), host=ip, port=8000)
    finally:
        print("Server stopped.")
    


if __name__ == "__main__":
    main()   











