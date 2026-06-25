from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json


def get_params(query_string):
    params = parse_qs(query_string)
    try:
        a = float(params["a"][0])
        b = float(params["b"][0])
        return a, b, None
    except KeyError:
        return None, None, "Missing parameter: both 'a' and 'b' are required"
    except ValueError:
        return None, None, "Invalid parameter: 'a' and 'b' must be numbers"


def make_response(a, b, operation, result):
    # Return integers when result is a whole number
    def clean(n):
        return int(n) if isinstance(n, float) and n.is_integer() else n

    return {
        "a": clean(a),
        "b": clean(b),
        "operation": operation,
        "result": clean(result),
    }


class MathHandler(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        body = json.dumps(data, indent=2).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parsed.query

        routes = {
            "/add": self.handle_add,
            "/subtract": self.handle_subtract,
            "/multiply": self.handle_multiply,
            "/divide": self.handle_divide,
        }

        if path in routes:
            routes[path](query)
        else:
            self.send_json(404, {
                "error": "Endpoint not found",
                "available_endpoints": [
                    "/add?a=5&b=3",
                    "/subtract?a=5&b=3",
                    "/multiply?a=5&b=3",
                    "/divide?a=5&b=3",
                ]
            })

    def handle_add(self, query):
        a, b, error = get_params(query)
        if error:
            return self.send_json(400, {"error": error})
        self.send_json(200, make_response(a, b, "addition", a + b))

    def handle_subtract(self, query):
        a, b, error = get_params(query)
        if error:
            return self.send_json(400, {"error": error})
        self.send_json(200, make_response(a, b, "subtraction", a - b))

    def handle_multiply(self, query):
        a, b, error = get_params(query)
        if error:
            return self.send_json(400, {"error": error})
        self.send_json(200, make_response(a, b, "multiplication", a * b))

    def handle_divide(self, query):
        a, b, error = get_params(query)
        if error:
            return self.send_json(400, {"error": error})
        if b == 0:
            return self.send_json(400, {"error": "Division by zero is not allowed"})
        self.send_json(200, make_response(a, b, "division", a / b))

    def log_message(self, format, *args):
        print(f"  {self.address_string()} - {format % args}")


if __name__ == "__main__":
    PORT = 5000
    server = HTTPServer(("", PORT), MathHandler)
    print(f"Math API server running on http://localhost:{PORT}")
    print("Available endpoints:")
    print(f"  GET http://localhost:{PORT}/add?a=5&b=3")
    print(f"  GET http://localhost:{PORT}/subtract?a=5&b=3")
    print(f"  GET http://localhost:{PORT}/multiply?a=5&b=3")
    print(f"  GET http://localhost:{PORT}/divide?a=5&b=3")
    print("\nPress Ctrl+C to stop.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
