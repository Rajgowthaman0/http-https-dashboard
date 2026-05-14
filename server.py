from __future__ import annotations

import argparse
import json
import mimetypes
import re
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from socketserver import ThreadingMixIn
from typing import Any
from urllib.parse import parse_qs, urlparse

try:
    from scapy.all import IP, IPv6, TCP, UDP, Raw, conf, get_if_list, sniff
    from scapy.arch.windows import get_windows_if_list
except ImportError:
    IP = IPv6 = TCP = UDP = Raw = None
    conf = None
    get_if_list = None
    get_windows_if_list = None
    sniff = None


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
LATEST_CAPTURE = DATA_DIR / "latest-capture.json"
MAX_PACKET_ROWS = 250

COMPARISONS = [
    {
        "title": "Confidentiality",
        "http": "Captured HTTP headers, paths, cookies, and bodies can be read directly.",
        "https": "Captured HTTPS application content appears as encrypted TLS records.",
    },
    {
        "title": "Integrity",
        "http": "HTTP has no built-in traffic tamper detection.",
        "https": "TLS record protection detects modification before the browser accepts data.",
    },
    {
        "title": "Authentication",
        "http": "HTTP alone does not prove the server identity.",
        "https": "TLS certificates allow clients to verify the server during connection setup.",
    },
    {
        "title": "Visible Metadata",
        "http": "Network metadata and application content are visible.",
        "https": "Endpoints, ports, timing, sizes, and sometimes SNI remain visible.",
    },
]

capture_lock = threading.Lock()
capture_state: dict[str, Any] = {
    "running": False,
    "message": "No live capture has been started.",
    "dataset": None,
}


def packet_endpoint(packet: Any, layer: Any, transport: Any) -> str:
    return f"{packet[layer].src}:{packet[transport].sport}"


def packet_destination(packet: Any, layer: Any, transport: Any) -> str:
    return f"{packet[layer].dst}:{packet[transport].dport}"


def ip_layer(packet: Any) -> Any | None:
    if IP is not None and IP in packet:
        return IP
    if IPv6 is not None and IPv6 in packet:
        return IPv6
    return None


def transport_layer(packet: Any) -> Any | None:
    if TCP is not None and TCP in packet:
        return TCP
    if UDP is not None and UDP in packet:
        return UDP
    return None


def safe_ascii(payload: bytes, limit: int = 900) -> str:
    text = payload[:limit].decode("utf-8", errors="replace")
    return "".join(char if char.isprintable() or char in "\r\n\t" else "." for char in text)


def http_fields(text: str) -> dict[str, str]:
    lines = text.replace("\r\n", "\n").split("\n")
    first_line = lines[0] if lines else ""
    headers: dict[str, str] = {}
    for line in lines[1:]:
        if not line.strip():
            break
        if ":" in line:
            name, value = line.split(":", 1)
            headers[name.strip().lower()] = value.strip()
    method = first_line.split(" ", 1)[0] if first_line else "HTTP"
    path = ""
    if re.match(r"^[A-Z]+ ", first_line):
        parts = first_line.split(" ")
        path = parts[1] if len(parts) > 1 else ""
    elif first_line.startswith("HTTP/"):
        method = "HTTP/1.1"
        path = " ".join(first_line.split(" ")[1:3])
    return {
        "first_line": first_line,
        "method": method,
        "path": path,
        "host": headers.get("host", ""),
        "cookie": headers.get("cookie", ""),
        "content_type": headers.get("content-type", ""),
    }


def parse_sni(payload: bytes) -> str:
    if len(payload) < 9 or payload[0] != 0x16:
        return ""
    try:
        record_len = int.from_bytes(payload[3:5], "big")
        body = payload[5 : 5 + record_len]
        if len(body) < 42 or body[0] != 0x01:
            return ""
        pos = 4 + 2 + 32
        session_len = body[pos]
        pos += 1 + session_len
        cipher_len = int.from_bytes(body[pos : pos + 2], "big")
        pos += 2 + cipher_len
        compression_len = body[pos]
        pos += 1 + compression_len
        extensions_len = int.from_bytes(body[pos : pos + 2], "big")
        pos += 2
        end = pos + extensions_len
        while pos + 4 <= end:
            ext_type = int.from_bytes(body[pos : pos + 2], "big")
            ext_len = int.from_bytes(body[pos + 2 : pos + 4], "big")
            pos += 4
            ext_data = body[pos : pos + ext_len]
            pos += ext_len
            if ext_type == 0 and len(ext_data) > 5:
                name_len = int.from_bytes(ext_data[3:5], "big")
                return ext_data[5 : 5 + name_len].decode("idna", errors="ignore")
    except (IndexError, ValueError):
        return ""
    return ""


def tls_record_label(payload: bytes) -> str:
    labels = {
        0x14: "ChangeCipherSpec",
        0x15: "Alert",
        0x16: "Handshake",
        0x17: "Application Data",
    }
    if len(payload) < 5:
        return "TLS over TCP"
    version = f"{payload[1]:02x}{payload[2]:02x}"
    tls_version = {"0301": "TLS 1.0", "0302": "TLS 1.1", "0303": "TLS 1.2/1.3"}.get(version, "TLS")
    return f"{tls_version} {labels.get(payload[0], 'Record')}"


def classify_packet(packet: Any, number: int, started_at: float) -> dict[str, Any] | None:
    layer = ip_layer(packet)
    transport = transport_layer(packet)
    if layer is None or transport is None:
        return None

    segment = packet[transport]
    payload = bytes(packet[Raw].load) if Raw is not None and Raw in packet else b""
    source = packet_endpoint(packet, layer, transport)
    destination = packet_destination(packet, layer, transport)
    elapsed = f"{packet.time - started_at:.6f}"

    if transport is TCP and (segment.sport == 80 or segment.dport == 80):
        text = safe_ascii(payload) if payload else ""
        fields = http_fields(text)
        exposed = ["IP addresses", "Ports", "Timing"]
        if fields["host"]:
            exposed.append("Host")
        if fields["path"]:
            exposed.append("Request path")
        if "?" in fields["path"]:
            exposed.append("Query parameters")
        if fields["cookie"]:
            exposed.append("Cookie")
        if payload:
            exposed.append("Payload")
        risk = "High" if payload else "Medium"
        if "password=" in text.lower() or "authorization:" in text.lower() or fields["cookie"]:
            risk = "Critical"
        return {
            "id": number,
            "time": elapsed,
            "protocol": "HTTP",
            "source": source,
            "destination": destination,
            "host": fields["host"],
            "method": fields["method"],
            "path": fields["path"],
            "info": fields["first_line"] or "HTTP TCP packet",
            "risk": risk,
            "riskReason": "Application data is visible in plaintext" if payload else "Connection metadata is visible",
            "exposedFields": exposed,
            "encryptedFields": [],
            "protections": [],
            "payload": text or "No HTTP payload in this TCP packet.",
            "securityNote": "HTTP traffic can expose URLs, headers, cookies, and form fields to anyone who can capture the traffic.",
        }

    if segment.sport == 443 or segment.dport == 443:
        is_quic = transport is UDP
        sni = parse_sni(payload)
        info = "HTTPS QUIC/HTTP3 UDP packet" if is_quic else tls_record_label(payload) if payload else "HTTPS TCP packet"
        if sni:
            info = f"{info} with SNI {sni}"
        return {
            "id": number,
            "time": elapsed,
            "protocol": "HTTPS",
            "source": source,
            "destination": destination,
            "host": sni,
            "method": "QUIC" if is_quic else "TLS",
            "path": "",
            "risk": "Low",
            "riskReason": "HTTP content is encrypted inside TLS/QUIC",
            "exposedFields": ["IP addresses", "Ports", "Timing", "Packet size", "Transport"] + (["SNI"] if sni else []),
            "encryptedFields": ["HTTP method", "Path", "Headers", "Cookies", "Body"],
            "protections": ["Encryption", "Integrity", "Server authentication"],
            "payload": f"{info}\nRecord bytes: {payload[:80].hex(' ') if payload else 'No TLS payload in this TCP packet.'}",
            "securityNote": "HTTPS hides application content, although metadata such as endpoints, ports, timing, sizes, and sometimes SNI can still be observed.",
        }

    return None


def build_dataset(packets: list[dict[str, Any]], duration: int, iface: str | None) -> dict[str, Any]:
    return {
        "source": "Live Scapy capture",
        "capturedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
        "duration": duration,
        "interface": iface or "default",
        "packets": packets,
        "comparisons": COMPARISONS,
    }


def npcap_name(guid: str) -> str:
    return f"\\Device\\NPF_{guid}"


def capture_interfaces() -> list[dict[str, str]]:
    available = set(get_if_list() if get_if_list else [])
    if get_windows_if_list is None:
        return [{"value": name, "label": name} for name in available]

    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in get_windows_if_list():
        guid = item.get("guid")
        if not guid:
            continue
        value = npcap_name(guid)
        if value not in available:
            continue
        seen.add(value)
        ips = [ip for ip in item.get("ips", []) if not ip.startswith("fe80:") and not ip.startswith("169.254.")]
        ip_text = f" ({', '.join(ips[:2])})" if ips else ""
        label = f"{item.get('name', value)} - {item.get('description', 'Network adapter')}{ip_text}"
        rows.append({"value": value, "label": label})
    if "\\Device\\NPF_Loopback" in available:
        rows.append({"value": "\\Device\\NPF_Loopback", "label": "Npcap Loopback Adapter (localhost traffic)"})
    return rows


def sniff_http_https(duration: int, iface: str | None, on_packet: Any | None = None) -> tuple[list[Any], str]:
    if sniff is None:
        raise RuntimeError("Scapy is not installed. Run: pip install -r requirements.txt")

    store_packets = on_packet is None

    try:
        captured = sniff(
            filter="tcp port 80 or tcp port 443",
            timeout=duration,
            iface=iface or None,
            prn=on_packet,
            store=store_packets,
        )
        return list(captured or []), "pcap"
    except Exception as exc:
        if conf is None or not hasattr(conf, "L3socket"):
            raise
        fallback_note = str(exc)
        try:
            opened_socket = conf.L3socket(iface=iface or None)
        except OSError as fallback_exc:
            raise RuntimeError(
                "Packet capture needs Npcap/WinPcap support or Administrator permission. "
                "Install Npcap with WinPcap-compatible mode, or run this server from an "
                "Administrator PowerShell. "
                f"Original pcap error: {fallback_note}. Native socket error: {fallback_exc}"
            ) from fallback_exc
        try:
            captured = sniff(
                opened_socket=opened_socket,
                timeout=duration,
                prn=on_packet,
                store=store_packets,
            )
        finally:
            try:
                opened_socket.close()
            except Exception:
                pass
        return list(captured or []), f"native L3 fallback after pcap failed: {fallback_note}"


def run_capture(duration: int, iface: str | None) -> None:
    dataset = build_dataset([], duration, iface)
    with capture_lock:
        capture_state["running"] = True
        capture_state["message"] = f"Capturing HTTP and HTTPS traffic for {duration} seconds..."
        capture_state["dataset"] = dataset

    rows: list[dict[str, Any]] = []
    started_at = time.time()
    capture_mode = ""

    def record_packet(packet: Any) -> None:
        if len(rows) >= MAX_PACKET_ROWS:
            return
        row = classify_packet(packet, len(rows) + 1, started_at)
        if not row:
            return
        rows.append(row)
        live_dataset = build_dataset(rows, duration, iface)
        live_dataset["captureMode"] = capture_mode or "capturing"
        with capture_lock:
            capture_state["message"] = f"Capturing... {len(rows)} HTTP/HTTPS packets found."
            capture_state["dataset"] = live_dataset

    try:
        captured_packets, capture_mode = sniff_http_https(duration, iface, record_packet)
        dataset = build_dataset(rows, duration, iface)
        dataset["captureMode"] = capture_mode
        DATA_DIR.mkdir(exist_ok=True)
        LATEST_CAPTURE.write_text(json.dumps(dataset, indent=2), encoding="utf-8")
        message = f"Capture finished with {len(rows)} HTTP/HTTPS packets."
        if not rows:
            message += " Open an HTTP or HTTPS site during capture, or choose your active network interface."
    except Exception as exc:
        dataset = build_dataset(rows, duration, iface)
        dataset["error"] = str(exc)
        message = f"Capture failed: {exc}"

    with capture_lock:
        capture_state["running"] = False
        capture_state["message"] = message
        capture_state["dataset"] = dataset


class DashboardHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean_path = urlparse(path).path.lstrip("/")
        return str(ROOT / clean_path)

    def send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/status":
            with capture_lock:
                self.send_json(capture_state.copy())
            return

        if parsed.path == "/api/interfaces":
            if get_if_list is None:
                self.send_json({"interfaces": [], "error": "Scapy is not installed."}, 500)
                return
            self.send_json({
                "interfaces": capture_interfaces(),
                "default": str(conf.iface) if conf else "",
            })
            return

        if parsed.path == "/api/latest":
            if LATEST_CAPTURE.exists():
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                body = LATEST_CAPTURE.read_bytes()
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            self.send_json({"packets": [], "comparisons": COMPARISONS, "source": "No live capture yet"})
            return

        if parsed.path == "/":
            self.path = "/index.html"
        if Path(self.translate_path(self.path)).suffix:
            super().do_GET()
            return
        self.send_error(404)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/capture":
            self.send_error(404)
            return
        params = parse_qs(parsed.query)
        duration = max(3, min(120, int(params.get("duration", ["15"])[0] or 15)))
        iface = params.get("iface", [""])[0] or None

        with capture_lock:
            if capture_state["running"]:
                self.send_json({"ok": False, "message": "Capture is already running."}, 409)
                return
            capture_state["running"] = True
            capture_state["message"] = "Capture queued..."

        thread = threading.Thread(target=run_capture, args=(duration, iface), daemon=True)
        thread.start()
        self.send_json({"ok": True, "message": f"Capture started for {duration} seconds."})


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the HTTP vs HTTPS Scapy dashboard.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    mimetypes.add_type("application/javascript", ".js")
    server = ThreadingHTTPServer((args.host, args.port), DashboardHandler)
    print(f"Dashboard running at http://{args.host}:{args.port}")
    print("Use an Administrator terminal on Windows if packet capture fails.")
    server.serve_forever()


if __name__ == "__main__":
    main()