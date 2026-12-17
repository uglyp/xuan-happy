"""仅在本机提供生日网页预览，允许同时加载不同尺寸的美术素材。"""
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit
from pack import ROOT


class Preview(ThreadingHTTPServer):
    request_queue_size = 128


class BirthdayPage(SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def send_head(self):
        path = unquote(urlsplit(self.path).path)
        target = (ROOT / path.lstrip('/')).resolve()
        public = target.parent == ROOT and target.suffix in ('.css', '.js', '.html')
        if path != '/' and not public and target.parent not in (ROOT / 'assets', ROOT / 'dist'):
            self.send_error(404)
            return None
        return super().send_head()

    def list_directory(self, path):
        self.send_error(404)


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4173
    with Preview(('127.0.0.1', port), partial(BirthdayPage, directory=str(ROOT))) as server:
        print(f'生日派对已打开 http://127.0.0.1:{port}/', flush=True)
        server.serve_forever()
