#!/usr/bin/env python3
"""
Entry point for the Inpatient Tracking System web server.
"""

import socketserver
from database import init_database
from handlers import InpatientHandler


def main():
    """Start the web server."""
    PORT = 8504
    init_database()
    with socketserver.TCPServer(("", PORT), InpatientHandler) as httpd:
        print(f"Inpatient Tracking System started!")
        print(f"Open your browser and go to: http://localhost:{PORT}")
        print(f"Press Ctrl+C to stop the server")
        print("-" * 50)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped by user")
            httpd.shutdown()

if __name__ == "__main__":
    main() 