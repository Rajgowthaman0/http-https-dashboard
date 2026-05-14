# HTTP vs HTTPS Traffic Security Dashboard

A browser-based educational tool that captures and compares HTTP and HTTPS network traffic in real-time. This dashboard demonstrates how HTTPS encrypts application data while HTTP exposes it in plaintext, with interactive packet inspection and security analysis.

## Features

✅ **Live Packet Capture** — Capture real HTTP and HTTPS traffic from your network interface  
✅ **Protocol Filtering** — View all, HTTP-only, or HTTPS-only packets  
✅ **Packet Inspector** — Examine readable payloads, TLS records, and metadata  
✅ **Risk Analysis** — Color-coded risk levels (Low/Medium/High/Critical)  
✅ **Search & Filter** — Find packets by host, method, path, headers, cookies, or content  
✅ **Security Comparison** — Side-by-side analysis of HTTP vs HTTPS security properties  
✅ **Responsive Design** — Works on desktop and tablet browsers  

## Quick Start

### Prerequisites
- Python 3.9+
- Windows, macOS, or Linux
- **Windows only**: Administrator terminal for packet capture

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/http-https-dashboard.git
cd http-https-dashboard
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Start the server:**
```bash
python server.py
```

4. **Open in browser:**
```
http://127.0.0.1:8000
```

### Important: Administrator Required (Windows)

Scapy needs elevated privileges to capture packets on Windows. Run PowerShell as Administrator:

```powershell
# Right-click PowerShell → "Run as Administrator"
cd C:\Users\YourUsername\Documents\project
python server.py
```

If packet capture still fails, install **Npcap**:
- Download: https://npcap.com/
- Install with **"WinPcap-compatible mode"** enabled
- Restart the server

## How It Works

### HTTP Traffic (Port 80)
When HTTP traffic is captured, the dashboard shows:
- ✗ **Exposed**: URLs, headers, cookies, form data, query parameters, authentication headers
- **Risk**: High or Critical (if credentials/passwords detected)
- **Visible to**: Network administrators, ISPs, VPNs (if not using one), malicious actors on the network

### HTTPS Traffic (Port 443)
When HTTPS traffic is captured, the dashboard shows:
- ✓ **Encrypted**: HTTP method, path, headers, cookies, body
- ✓ **Protected by**: TLS encryption, integrity checking, server certificates
- ✗ **Still visible**: IP addresses, ports, packet timing, packet sizes, SNI (Server Name Indication)
- **Risk**: Low (application content is encrypted)

## Project Structure

```
http-https-dashboard/
├── index.html              # Main dashboard UI
├── styles.css              # Responsive styling
├── app.js                  # Frontend logic (filtering, rendering, polling)
├── server.py               # Backend server (packet capture, HTTP API)
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── data/
│   ├── captures.js         # Sample packet data
│   └── latest-capture.json # Live capture results (created after first capture)
└── docs/
    └── capture-guide.md    # Detailed capture tutorial
```

## API Reference

### GET /api/status
Returns current capture status:
```json
{
  "running": false,
  "message": "Capture finished with 42 packets.",
  "dataset": { "packets": [...], "comparisons": [...] }
}
```

### GET /api/interfaces
Lists available network interfaces:
```json
{
  "interfaces": [
    { "value": "\\Device\\NPF_{GUID}", "label": "Wi-Fi - Realtek..." },
    { "value": "\\Device\\NPF_Loopback", "label": "Npcap Loopback (localhost)" }
  ],
  "default": "\\Device\\NPF_{default_guid}"
}
```

### POST /api/capture?duration=15&iface=%5CDevice%5CNPF_...
Starts a new packet capture:
- `duration` (3-120 seconds, default 15)
- `iface` (network interface, omit for default)

Returns:
```json
{ "ok": true, "message": "Capture started for 15 seconds." }
```

### GET /api/latest
Returns the most recent capture as JSON.

## Educational Use Cases

1. **Network Security Courses** — Demonstrate plaintext vs encrypted traffic
2. **Lab Reports** — Generate evidence for "HTTP is insecure" conclusions
3. **Student Assignments** — Compare HTTP/HTTPS exposure with real captures
4. **Security Awareness** — Show visible metadata in HTTPS (TLS is not magic)
5. **Viva/Oral Exams** — Interactive demonstration of encryption benefits

## Example Workflow

1. Open dashboard at `http://127.0.0.1:8000`
2. Click **"Start Capture"** for 15 seconds
3. In another browser tab, visit `http://example.com` (HTTP) and `https://example.com` (HTTPS)
4. Watch packets appear in the table
5. Click rows to inspect payload visibility
6. Use filters to compare HTTP vs HTTPS risk levels
7. Take screenshots for reports

## What Gets Captured?

### Captured
- ✓ HTTP requests/responses (headers, URLs, query params, bodies)
- ✓ HTTPS TLS handshakes and encrypted records
- ✓ Source/destination IP addresses and ports
- ✓ Timing and packet sizes

### Not Captured
- ✗ HTTPS application content (encrypted)
- ✗ DNS queries (not on port 80/443)
- ✗ Other protocols (not HTTP/HTTPS)
- ✗ VPN traffic (if using a VPN)

## Security Warning ⚠️

**Only use with test traffic on networks you own or have permission to test.**

HTTP traffic can expose:
- Login credentials
- Session cookies
- Personal information
- API keys and tokens

Use only harmless test data when demonstrating this tool.

## Requirements

- **scapy** >= 2.5.0 — Packet manipulation library
- **Python** >= 3.9
- **Windows**: Npcap (optional but recommended for better capture)

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "404 Not Found" on startup | Run `python server.py` from project directory |
| "Permission denied" capturing packets | Run terminal as Administrator (Windows) |
| No packets captured | Check interface selection; visit HTTP/HTTPS sites during capture |
| "Scapy is not installed" | Run `pip install -r requirements.txt` |
| Capture fails with socket error | Install Npcap with WinPcap-compatible mode |

## File Descriptions

- **index.html** — Dashboard markup with metric cards, packet table, inspector panel, and comparison cards
- **styles.css** — Responsive grid layout, dark theme for terminal output, color-coded risk badges
- **app.js** — Frontend state management, polling for capture status, real-time table updates
- **server.py** — ThreadingHTTPServer, Scapy packet capture, packet classification (HTTP vs HTTPS), JSON API
- **requirements.txt** — Python package list for easy setup

## Performance

- Stores up to **250 packets** per capture
- Polls every 500ms during active captures
- Handles multiple concurrent HTTP requests
- Responsive UI with client-side filtering/search

## Future Enhancements

- [ ] Export captures as PCAP files
- [ ] Detailed TLS certificate inspection
- [ ] DNS query logging
- [ ] Custom capture filters
- [ ] Dark/light theme toggle
- [ ] Packet statistics and charts

## Contributing

Found a bug? Have an idea? Open an issue or submit a pull request.

## License

MIT License — Use freely for educational purposes.

## Author

Created for network security education and demonstrations.

---

**Questions?** Check the logs in `server.out.log.txt` and `server.err.log.txt`, or review the packet inspector for detailed packet metadata.
