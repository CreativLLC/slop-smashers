#!/usr/bin/env python3
"""Piano recorder page. The phone sits at the piano and sends each song to music/takes/.
Only for this PC and your own devices: it listens on 127.0.0.1, and `tailscale serve` gives it https."""
import http.server, os, re, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('TAKES', os.path.join(HERE, 'takes')); PORT = int(os.environ.get('PORT', 8490)); BIG = 80_000_000


class H(http.server.BaseHTTPRequestHandler):
    def reply(self, code, body, kind='text/plain; charset=utf-8'):
        body = body if isinstance(body, bytes) else body.encode(); self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        if self.path.split('?')[0] != '/': return self.reply(404, 'no')
        with open(os.path.join(HERE, 'recorder.html'), 'rb') as f: self.reply(200, f.read(), 'text/html; charset=utf-8')

    def do_POST(self):          # the extra header stops other web sites from sending files here
        m = re.fullmatch(r'/save/(title|play|boss|win|other)/(mid|webm|m4a|ogg)', self.path); n = int(self.headers.get('Content-Length') or 0)
        if not m or self.headers.get('X-Piano') != '1' or not 0 < n < BIG: return self.reply(400, 'no')
        data = self.rfile.read(n); os.makedirs(OUT, exist_ok=True); i = 1
        while any(os.path.exists(os.path.join(OUT, '%s-%02d.%s' % (m[1], i, e))) for e in ('mid', 'webm', 'm4a', 'ogg')): i += 1
        name = '%s-%02d.%s' % (m[1], i, m[2])
        with open(os.path.join(OUT, name), 'xb') as f: f.write(data)
        print(time.strftime('%H:%M:%S'), 'saved', name, len(data), flush=True)
        try: subprocess.run(['notify-send', '-t', '5000', 'Piano', 'Saved ' + name], timeout=3, check=False)
        except Exception: pass
        self.reply(200, name)

    def log_message(self, *a): pass


if __name__ == '__main__': print('piano recorder on http://127.0.0.1:%d' % PORT, flush=True); http.server.ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
