# written with the help of ChatGPT 5.5
from __future__ import annotations

import base64
import hashlib
import json
import mimetypes
import socketserver
import struct
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

try:
    from .https_support import CERT_FILE, wrap_https
except ImportError:
    from https_support import CERT_FILE, wrap_https
from PySide6.QtCore import QObject, Qt, Signal, Slot

HOST = "0.0.0.0"
PORT = 6767
ROOT = Path(__file__).resolve().parent
WS_MAGIC = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"


class ControllerState:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.angle = 0.0
        self.power = 0.0
        self.page = "main"
        self.page_clients: set[WebSocketConnection] = set()

    def update_cue(self, payload: dict[str, Any]) -> None:
        with self.lock:
            self.angle = float(payload.get("angle", self.angle))

    def update_shoot(self, payload: dict[str, Any]) -> None:
        with self.lock:
            self.power = max(0.0, min(1.0, float(payload.get("power", self.power))))

    def set_page(self, page: str) -> dict[str, str]:
        if page not in {"main", "controller"}:
            raise ValueError("page must be 'main' or 'controller'")

        message = {"page": page}
        with self.lock:
            self.page = page
            clients = list(self.page_clients)

        for client in clients:
            client.send_json(message)

        return message

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            return {
                "angle": self.angle,
                "power": self.power,
                "page": self.page,
                "pageClients": len(self.page_clients),
            }


STATE = ControllerState()


class WebSocketConnection:
    def __init__(self, request: BaseHTTPRequestHandler, route: str) -> None:
        self.request = request
        self.route = route
        self.socket = request.connection
        self.write_lock = threading.Lock()
        self.alive = True

    def run(self) -> None:
        if self.route == "/page":
            with STATE.lock:
                STATE.page_clients.add(self)
            self.send_json({"page": STATE.page})

        try:
            while self.alive:
                message = self.receive_text()
                if message is None:
                    break
                if message:
                    self.handle_message(message)
        finally:
            self.alive = False
            if self.route == "/page":
                with STATE.lock:
                    STATE.page_clients.discard(self)

    def handle_message(self, message: str) -> None:
        try:
            payload = json.loads(message)
        except json.JSONDecodeError:
            payload = {"page": message}

        if self.route == "/cue":
            STATE.update_cue(payload)
            angle = STATE.snapshot()["angle"]
            self.emit_angle(angle)
        elif self.route == "/power":
            STATE.update_shoot(payload)
            power = STATE.snapshot()["power"]
            self.emit_power(power)
        elif self.route == "/shoot":
            STATE.update_shoot(payload)
            power = STATE.snapshot()["power"]
            self.emit_power(power)
            self.emit_shoot(power)
        elif self.route == "/page":
            page = str(
                payload.get("page")
                or payload.get("target")
                or payload.get("name")
                or ""
            )
            if page:
                STATE.set_page(page)

    def emit_angle(self, angle: float) -> None:
        bridge = getattr(self.request.server, "bridge", None)
        if bridge is not None:
            bridge.emit_angle(angle)

    def emit_shoot(self, power: float) -> None:
        bridge = getattr(self.request.server, "bridge", None)
        if bridge is not None:
            bridge.emit_shoot(power)

    def emit_power(self, power: float) -> None:
        bridge = getattr(self.request.server, "bridge", None)
        if bridge is not None:
            bridge.emit_power(power)

    def receive_text(self) -> str | None:
        first = self.socket.recv(2)
        if len(first) < 2:
            return None

        opcode = first[0] & 0x0F
        masked = bool(first[1] & 0x80)
        length = first[1] & 0x7F

        if opcode == 0x8:
            return None

        if length == 126:
            length = struct.unpack("!H", self._recv_exact(2))[0]
        elif length == 127:
            length = struct.unpack("!Q", self._recv_exact(8))[0]

        mask = self._recv_exact(4) if masked else b""
        data = self._recv_exact(length)

        if masked:
            data = bytes(byte ^ mask[index % 4] for index, byte in enumerate(data))

        if opcode == 0x9:
            self.send_frame(data, opcode=0xA)
            return ""

        return data.decode("utf-8")

    def send_json(self, payload: dict[str, Any]) -> None:
        self.send_text(json.dumps(payload))

    def send_text(self, text: str) -> None:
        self.send_frame(text.encode("utf-8"))

    def send_frame(self, payload: bytes, opcode: int = 0x1) -> None:
        if not self.alive:
            return

        length = len(payload)
        header = bytearray([0x80 | opcode])
        if length < 126:
            header.append(length)
        elif length <= 0xFFFF:
            header.append(126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(127)
            header.extend(struct.pack("!Q", length))

        with self.write_lock:
            self.socket.sendall(bytes(header) + payload)

    def _recv_exact(self, size: int) -> bytes:
        data = bytearray()
        while len(data) < size:
            chunk = self.socket.recv(size - len(data))
            if not chunk:
                raise ConnectionError("websocket closed")
            data.extend(chunk)
        return bytes(data)


class ControllerRequestHandler(BaseHTTPRequestHandler):
    server_version = "LeCoupParfaitNetwork/1.0"

    def do_GET(self) -> None:
        if self.headers.get("Upgrade", "").lower() == "websocket":
            self.handle_websocket()
            return

        if self.path.split("?", 1)[0] == "/state":
            self.send_json(STATE.snapshot())
            return

        self.serve_static()

    def do_POST(self) -> None:
        payload = self.read_json()

        try:
            if self.path == "/cue":
                STATE.update_cue(payload)
                self.emit_angle(STATE.snapshot()["angle"])
                self.send_json({"ok": True, **STATE.snapshot()})
            elif self.path == "/power":
                STATE.update_shoot(payload)
                self.emit_power(STATE.snapshot()["power"])
                self.send_json({"ok": True, **STATE.snapshot()})
            elif self.path == "/shoot":
                STATE.update_shoot(payload)
                self.emit_power(STATE.snapshot()["power"])
                self.emit_shoot(STATE.snapshot()["power"])
                self.send_json({"ok": True, **STATE.snapshot()})
            elif self.path == "/page":
                message = STATE.set_page(str(payload.get("page", "")))
                self.send_json({"ok": True, **message})
            else:
                self.send_error(HTTPStatus.NOT_FOUND)
        except (TypeError, ValueError) as error:
            self.send_json({"ok": False, "error": str(error)}, HTTPStatus.BAD_REQUEST)

    def handle_websocket(self) -> None:
        route = self.path.split("?", 1)[0]
        if route not in {"/cue", "/power", "/shoot", "/page"}:
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        key = self.headers.get("Sec-WebSocket-Key")
        if not key:
            self.send_error(HTTPStatus.BAD_REQUEST)
            return

        accept = base64.b64encode(
            hashlib.sha1((key + WS_MAGIC).encode("ascii")).digest()
        ).decode("ascii")
        self.send_response(HTTPStatus.SWITCHING_PROTOCOLS)
        self.send_header("Upgrade", "websocket")
        self.send_header("Connection", "Upgrade")
        self.send_header("Sec-WebSocket-Accept", accept)
        self.end_headers()

        WebSocketConnection(self, route).run()

    def serve_static(self) -> None:
        url_path = self.path.split("?", 1)[0].split("#", 1)[0]
        relative = "index.html" if url_path in {"", "/"} else url_path.lstrip("/")
        target = (ROOT / relative).resolve()

        if not str(target).startswith(str(ROOT)) or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        data = target.read_bytes()
        content_type = (
            mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        )
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def read_json(self) -> dict[str, Any]:
        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length == 0:
            return {}

        body = self.rfile.read(content_length).decode("utf-8")
        return json.loads(body)

    def send_json(
        self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK
    ) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args: Any) -> None:
        pass

    def emit_angle(self, angle: float) -> None:
        bridge = getattr(self.server, "bridge", None)
        if bridge is not None:
            bridge.emit_angle(angle)

    def emit_shoot(self, power: float) -> None:
        bridge = getattr(self.server, "bridge", None)
        if bridge is not None:
            bridge.emit_shoot(power)

    def emit_power(self, power: float) -> None:
        bridge = getattr(self.server, "bridge", None)
        if bridge is not None:
            bridge.emit_power(power)


class ThreadedHTTPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


class BridgeHTTPServer(ThreadedHTTPServer):
    def __init__(
        self,
        server_address: tuple[str, int],
        handler_class: type[BaseHTTPRequestHandler],
        bridge: QBridge | None,
    ) -> None:
        super().__init__(server_address, handler_class)
        self.bridge = bridge


class QBridge(QObject):
    # the bridge between the UI and the IPad
    onAngleChanged: Signal = Signal(float)
    onPowerChanged: Signal = Signal(float)
    onShoot: Signal = Signal(float)
    _angleReceived: Signal = Signal(float)
    _powerReceived: Signal = Signal(float)
    _shootReceived: Signal = Signal(float)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)

        self.server: BridgeHTTPServer | None = None
        self.server_thread: threading.Thread | None = None
        self.reference_angle = 0.0
        self._angleReceived.connect(
            self._emit_angle, Qt.ConnectionType.QueuedConnection
        )
        self._powerReceived.connect(
            self._emit_power, Qt.ConnectionType.QueuedConnection
        )
        self._shootReceived.connect(
            self._emit_shoot, Qt.ConnectionType.QueuedConnection
        )
        self.start()

    def start(self) -> None:
        if self.server is not None:
            return

        self.server = BridgeHTTPServer((HOST, PORT), ControllerRequestHandler, self)
        wrap_https(self.server)
        self.server_thread = threading.Thread(
            target=self.server.serve_forever,
            name="ipad-controller-server",
            daemon=True,
        )
        self.server_thread.start()
        print("server has started listening on port 6767!!", flush=True)

    @Slot()
    def stop(self) -> None:
        if self.server is None:
            return

        self.server.shutdown()
        self.server.server_close()
        if self.server_thread is not None:
            self.server_thread.join(timeout=1.0)
        self.server = None
        self.server_thread = None

    @Slot(float)
    def set_reference_angle(self, angle: float) -> None:
        self.reference_angle = angle

    @Slot()
    def show_main_page(self) -> None:
        STATE.set_page("main")

    @Slot()
    def show_controller_page(self) -> None:
        STATE.set_page("controller")

    def emit_angle(self, angle: float) -> None:
        print("received angle")
        self._angleReceived.emit(angle)

    def emit_power(self, power: float) -> None:
        self._powerReceived.emit(power)

    def emit_shoot(self, power: float) -> None:
        self._shootReceived.emit(power)

    @Slot(float)
    def _emit_angle(self, angle: float) -> None:
        self.onAngleChanged.emit(angle - self.reference_angle)

    @Slot(float)
    def _emit_power(self, power: float) -> None:
        self.onPowerChanged.emit(power)

    @Slot(float)
    def _emit_shoot(self, power: float) -> None:
        self.onShoot.emit(power)

    def __del__(self) -> None:
        self.stop()


def main() -> None:
    with BridgeHTTPServer(
        (HOST, PORT), ControllerRequestHandler, bridge=None
    ) as server:
        wrap_https(server)
        print("server has started listening on port 6767!!", flush=True)
        print(f"Certificate: {CERT_FILE}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
