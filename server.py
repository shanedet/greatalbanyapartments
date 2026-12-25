"""Static file server for Great Albany Apartments (Railway)."""
import os, sys
from http.server import HTTPServer, SimpleHTTPRequestHandler

PORT = int(os.environ.get("PORT", "8080"))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "site"))


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        SimpleHTTPRequestHandler.end_headers(self)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"Serving site/ on :{PORT}", file=sys.stderr)
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
