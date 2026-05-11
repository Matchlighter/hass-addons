#!/usr/bin/env python3
"""
HTTP proxy for Kopia server that injects HTTP Basic authentication.

Listens on a public port and forwards requests to a local Kopia server,
automatically injecting HTTP Basic authentication credentials.
Assumes inbound connections are implicitly authenticated.
"""

import argparse
import base64
import http.server
import socketserver
import urllib.request
import urllib.error
import sys


class AuthProxyHandler(http.server.BaseHTTPRequestHandler):
    """HTTP request handler that proxies and injects basic auth to upstream."""

    target_host = "127.0.0.1"
    target_port = 51515
    username = "kopia"
    password = ""

    def do_GET(self):
        self._proxy_request("GET")

    def do_POST(self):
        self._proxy_request("POST")

    def do_PUT(self):
        self._proxy_request("PUT")

    def do_DELETE(self):
        self._proxy_request("DELETE")

    def do_HEAD(self):
        self._proxy_request("HEAD")

    def do_OPTIONS(self):
        self._proxy_request("OPTIONS")

    def _proxy_request(self, method):
        """Proxy an HTTP request to the target Kopia server with injected auth."""
        # Build target URL
        target_url = f"http://{self.target_host}:{self.target_port}{self.path}"

        # Build the request
        req = urllib.request.Request(target_url, method=method)

        # Copy headers from client
        for header, value in self.headers.items():
            if header.lower() not in ("host", "connection", "content-length"):
                req.add_header(header, value)

        # Inject HTTP Basic auth into upstream request
        if self.username and self.password:
            credentials = f"{self.username}:{self.password}"
            encoded = base64.b64encode(credentials.encode("utf-8")).decode("ascii")
            req.add_header("Authorization", f"Basic {encoded}")

        # Copy request body if present
        if method in ("POST", "PUT"):
            content_length = self.headers.get("Content-Length")
            if content_length:
                body = self.rfile.read(int(content_length))
                req.data = body

        try:
            # Forward the request
            with urllib.request.urlopen(req, timeout=30) as response:
                self.send_response(response.status)
                for header, value in response.headers.items():
                    if header.lower() not in ("transfer-encoding",):
                        self.send_header(header, value)
                self.end_headers()
                self.wfile.write(response.read())
        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            for header, value in e.headers.items():
                if header.lower() not in ("transfer-encoding",):
                    self.send_header(header, value)
            self.end_headers()
            try:
                self.wfile.write(e.read())
            except Exception:
                pass
        except Exception as e:
            print(f"[ERROR] Proxy error: {e}", file=sys.stderr)
            self.send_response(502)
            self.send_header("Content-type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Bad Gateway\n")

    def log_message(self, format, *args):
        """Log HTTP requests."""
        print(f"[{self.client_address[0]}] {format % args}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(
        description="HTTP proxy for Kopia server with upstream auth injection"
    )
    parser.add_argument(
        "--listen-port", type=int, default=51516, help="Port to listen on"
    )
    parser.add_argument(
        "--target-host", default="127.0.0.1", help="Target host to proxy to"
    )
    parser.add_argument(
        "--target-port", type=int, default=51515, help="Target port to proxy to"
    )
    parser.add_argument(
        "--username", default="kopia", help="HTTP Basic auth username for upstream"
    )
    parser.add_argument(
        "--password", default="", help="HTTP Basic auth password for upstream"
    )

    args = parser.parse_args()

    AuthProxyHandler.target_host = args.target_host
    AuthProxyHandler.target_port = args.target_port
    AuthProxyHandler.username = args.username
    AuthProxyHandler.password = args.password

    listen_addr = ("0.0.0.0", args.listen_port)
    print(
        f"[Info] Starting auth proxy on {listen_addr[0]}:{listen_addr[1]} "
        f"-> {args.target_host}:{args.target_port}"
    )
    if args.username and args.password:
        print(f"[Info] Injecting HTTP Basic auth to upstream (user: {args.username})")
    else:
        print("[Info] No upstream auth configured")

    with socketserver.TCPServer(
        (listen_addr[0], listen_addr[1]), AuthProxyHandler
    ) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("[Info] Shutting down...")
            sys.exit(0)


if __name__ == "__main__":
    main()
