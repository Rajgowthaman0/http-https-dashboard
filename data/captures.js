window.captureDataset = {
  "packets": [],
  "comparisons": [
    {
      "title": "Confidentiality",
      "http": "Captured HTTP headers, paths, cookies, and bodies can be read directly.",
      "https": "Captured HTTPS application content appears as encrypted TLS records."
    },
    {
      "title": "Integrity",
      "http": "HTTP has no built-in traffic tamper detection.",
      "https": "TLS record protection detects modification before the browser accepts data."
    },
    {
      "title": "Authentication",
      "http": "HTTP alone does not prove the server identity.",
      "https": "TLS certificates allow clients to verify the server during connection setup."
    },
    {
      "title": "Visible Metadata",
      "http": "Network metadata and application content are visible.",
      "https": "Endpoints, ports, timing, sizes, and sometimes SNI remain visible."
    }
  ],
  "source": "No live capture yet"
};
