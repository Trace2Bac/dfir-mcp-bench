"""Extract a ZIP read from stdin, entry by entry, without keeping the archive.

The Szechuan desktop image is published as one 6.8 GB ZIP of E01 segments;
reading it as a stream needs disk space for the segments only.

Usage: curl -fsSL URL | python3 streamunzip.py OUTDIR
Prints "<sha256>  <size>  <name>" for each entry, then the archive's own
sha256 and MD5 (the MD5 is the value the publisher lists).
"""

import hashlib
import os
import struct
import sys
import zlib

CHUNK = 1 << 20


class Stream:
    """stdin with a pushback buffer, hashing every byte read."""

    def __init__(self, src):
        self.src = src
        self.buf = bytearray()
        self.sha256 = hashlib.sha256()
        self.md5 = hashlib.md5()

    def fill(self, n):
        while len(self.buf) < n:
            chunk = self.src.read(CHUNK)
            if not chunk:
                return False
            self.sha256.update(chunk)
            self.md5.update(chunk)
            self.buf.extend(chunk)
        return True

    def take(self, n):
        if not self.fill(n):
            raise SystemExit("archive ended early")
        data = bytes(self.buf[:n])
        del self.buf[:n]
        return data

    def drain(self):
        self.buf.clear()
        while self.fill(1):
            self.buf.clear()


def extract(s, out):
    while s.fill(4) and bytes(s.buf[:4]) == b"PK\x03\x04":
        _, _, flags, method, _, _, _, csize, usize, nlen, xlen = struct.unpack("<IHHHHHIIIHH", s.take(30))
        name = s.take(nlen).decode("utf-8", "replace")
        extra = s.take(xlen)
        i = 0
        while i + 4 <= len(extra):  # ZIP64 sizes
            hid, hsz = struct.unpack("<HH", extra[i : i + 4])
            if hid == 1 and hsz >= 16:
                usize, csize = struct.unpack("<QQ", extra[i + 4 : i + 20])
            i += 4 + hsz
        rel = os.path.normpath(name).lstrip("/")
        if rel.startswith(".."):
            raise SystemExit(f"refusing to write {name}")
        dst = os.path.join(out, rel)
        if name.endswith("/"):
            os.makedirs(dst, exist_ok=True)
            continue
        os.makedirs(os.path.dirname(dst) or out, exist_ok=True)
        h, n = hashlib.sha256(), 0
        with open(dst + ".part", "wb") as f:
            if method == 0:
                left = csize
                while left:
                    part = s.take(min(left, CHUNK))
                    f.write(part)
                    h.update(part)
                    n += len(part)
                    left -= len(part)
            elif method == 8:
                d = zlib.decompressobj(-15)
                while not d.eof:
                    if not s.buf and not s.fill(1):
                        raise SystemExit(f"archive ended inside {name}")
                    part = d.decompress(bytes(s.buf))
                    s.buf.clear()
                    s.buf.extend(d.unused_data)
                    f.write(part)
                    h.update(part)
                    n += len(part)
            else:
                raise SystemExit(f"{name}: unsupported compression method {method}")
        os.replace(dst + ".part", dst)
        if flags & 8:  # data descriptor
            s.fill(4)
            if bytes(s.buf[:4]) == b"PK\x07\x08":
                s.take(4)
            s.take(20 if max(usize, n) >= 0xFFFFFFFF else 12)
        print(f"{h.hexdigest()}  {n}  {name}", flush=True)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    s = Stream(sys.stdin.buffer)
    extract(s, out)
    s.drain()
    print(f"{s.sha256.hexdigest()}  md5 {s.md5.hexdigest()}  (archive)", flush=True)


if __name__ == "__main__":
    main()
