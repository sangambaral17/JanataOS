"""Local Pages-like static server: root index canonicalization and deployment headers."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=="/preview/dist/pwa/index.html":
            self.send_response(308)
            self.send_header("Location","/preview/dist/pwa/")
            self.end_headers()
            return
        if path=="/directory.css":
            self.path="/preview/dist/cloudflare-pages/directory.css"
        if path.startswith("/preview/dist/pwa/"):
            self.path=self.path.replace("/preview/dist/pwa/","/preview/dist/cloudflare-pages/",1)
        super().do_GET()
    def end_headers(self):
        if self.path.startswith("/preview/dist/cloudflare-pages/"):
            for line in Path("preview/cloudflare/_headers").read_text().splitlines()[1:]:
                if line.strip():
                    key,value=line.strip().split(":",1)
                    self.send_header(key,value.strip())
        if urlsplit(self.path).path.endswith("/icon.svg"):
            self.send_header("X-Robots-Tag","noindex, nofollow")
        super().end_headers()
if __name__=="__main__":ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
