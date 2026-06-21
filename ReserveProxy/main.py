'''from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.client import HTTPConnection, HTTPSConnection
from urllib import parse
import ssl

target_url = "https://www.baidu.com"
proxy_url = "http://127.0.0.1:20171"
chunk_size = 65536

print("Prepare data")
proxy_enable = bool(proxy_url)
if proxy_enable:
    print("Using proxy on", proxy_url)
    proxy_parse = parse.urlparse(proxy_url)
    proxy_host = proxy_parse.hostname
    proxy_port = proxy_parse.port
else:
    print("No proxy support")
target_parse = parse.urlparse(target_url)
target_host = target_parse.hostname
target_port = target_parse.port or (443 if target_parse.scheme == "https" else 80)
print("Target host", target_host)
target_scheme = target_parse.scheme
target_https = target_scheme == "https"
print("HTTPS enabled" if target_https else "HTTPS disabled")

target_header_pass = ()
target_header_replace = {}

forward_header_pass = ("Location", "Server", "Date")
forward_header_replace = {
    "Connection": "close"
}

class HTTPReserveProxyHandler(BaseHTTPRequestHandler):
    def parse_headers(self):
        headers = {}
        for key, value in self.headers.items():
            headers[key] = value
        return headers

    def do_GET(self):
        try:
            print("GET", self.path)
            headers = self.parse_headers()
            for key in list(headers.keys()):
                if key in target_header_replace:
                    print("Replace", key)
                    headers[key] = target_header_replace[key]

            def forward_request(url, target_scheme=target_scheme, target_host=target_host, target_port=target_port):
                if proxy_enable:
                    connection = HTTPSConnection(proxy_host, proxy_port) if target_https else HTTPConnection(proxy_host, proxy_port)
                    connection.set_tunnel(target_host, target_port)
                    connection.connect()
                    path = url  # Proxy requires full URL in the request line
                else:
                    connection = HTTPSConnection(target_host, target_port) if target_https else HTTPConnection(target_host, target_port)
                    path = self.path  # Direct request only needs the path part

                connection.request("GET", path, headers=headers)
                return connection.getresponse()

            url = f"{target_scheme}://{target_host}{self.path}"
            print("Forwarding to", url)
            response = forward_request(url)

            while response.status == 302:
                location = response.getheader('Location')
                print("Redirected to", location)
                url_parse = parse.urlparse(location)
                response = forward_request(location, url_parse.scheme, url_parse.hostname, url_parse.port)

            self.send_response(response.status)

            forward_header = {}
            for key, value in response.getheaders():
                if key in forward_header_pass or key in forward_header_replace:
                    forward_header[key] = forward_header_replace.get(key, value)
                else:
                    forward_header[key] = value

            for key, value in forward_header.items():
                self.send_header(key, value)
            self.end_headers()

            size = 0
            while True:
                buffer = response.read(chunk_size)
                if not buffer:
                    break
                size += self.wfile.write(buffer)

            print("Forwarded %i bytes\n\n" % size)
        except ssl.SSLError as ssl_error:
            print("SSL error occurred:", ssl_error)
            self.send_response(502)
            self.end_headers()
            self.wfile.write(b"Bad Gateway: SSL error\n")
        except Exception as error:
            print("Error occurred:", error)
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"Server Error\n")
            import traceback
            traceback.print_exc()
        finally:
            try:
                response.close()
            except Exception:
                pass

print("\n")
server = ThreadingHTTPServer(("", 7004), HTTPReserveProxyHandler)
server.serve_forever()
'''

from twisted.internet import reactor
from twisted.web import proxy, server


class HttpReverseServer(object):
    def __init__(self, listen_port=8080):
        self.port = listen_port
        self.remote_server = None
        self.remote_port = 80

    def set_remote_server(self, r_server: str):
        self.remote_server = r_server

    def start(self):
        site = server.Site(proxy.ReverseProxyResource(self.remote_server, self.remote_port, b''))
        reactor.listenTCP(self.port, site)
        reactor.run()

if __name__ == "__main__":
    s = HttpReverseServer()
    s.set_remote_server('www.gov.cn')
    s.start()
