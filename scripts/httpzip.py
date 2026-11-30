"""Đọc từng tệp trong zip ở xa bằng HTTP Range, không tải cả zip."""
import io, urllib.request, zipfile

class HttpFile(io.RawIOBase):
    def __init__(self, url, block=1 << 18):
        self.url, self.pos, self.block, self.cache = url, 0, block, {}
        r = urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60)
        self.size = int(r.headers["Content-Length"])
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, o, w=0):
        self.pos = o if w == 0 else self.pos + o if w == 1 else self.size + o
        return self.pos
    def _blk(self, i):
        if i not in self.cache:
            a = i * self.block
            b = min(a + self.block, self.size) - 1
            for k in range(4):
                try:
                    q = urllib.request.Request(self.url, headers={"Range": f"bytes={a}-{b}"})
                    self.cache[i] = urllib.request.urlopen(q, timeout=60).read()
                    break
                except Exception:
                    if k == 3: raise
            if len(self.cache) > 64: self.cache.pop(next(iter(self.cache)))
        return self.cache[i]
    def read(self, n=-1):
        if n < 0: n = self.size - self.pos
        n = min(n, self.size - self.pos)
        out = bytearray()
        while len(out) < n:
            p = self.pos + len(out)
            d = self._blk(p // self.block)
            o = p % self.block
            out += d[o:o + n - len(out)]
        self.pos += len(out)
        return bytes(out)
    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d; return len(d)

def open_zip(url): return zipfile.ZipFile(HttpFile(url))
