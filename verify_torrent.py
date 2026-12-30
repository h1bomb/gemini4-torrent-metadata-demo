#!/usr/bin/env python3
"""解析 .torrent（仅元数据），核对总大小、文件数、目录结构。只用标准库。"""
import sys, os, hashlib, collections, datetime, unicodedata

def bdecode(data, i=0):
    c = data[i:i+1]
    if c == b"i":
        j = data.index(b"e", i); return int(data[i+1:j]), j+1
    if c == b"l":
        i += 1; out = []
        while data[i:i+1] != b"e":
            v, i = bdecode(data, i); out.append(v)
        return out, i+1
    if c == b"d":
        i += 1; out = {}
        while data[i:i+1] != b"e":
            k, i = bdecode(data, i); v, i = bdecode(data, i); out[k] = v
        return out, i+1
    j = data.index(b":", i); n = int(data[i:j]); return data[j+1:j+1+n], j+1+n

def info_span(data):
    # 找到顶层字典里 "4:info" 的值的原始字节范围，用于计算 infohash
    i = 1
    while data[i:i+1] != b"e":
        k, i = bdecode(data, i); start = i; _, i = bdecode(data, i)
        if k == b"info": return start, i
    raise ValueError("no info")

def row(label, value):
    w = sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in label)
    print(label + " " * max(1, 18 - w) + ": " + value)

path = sys.argv[1] if len(sys.argv) > 1 else "demo-not-real.torrent"
raw = open(path, "rb").read()
t, end = bdecode(raw)
info = t[b"info"]
files = info.get(b"files")
if files is None:
    sizes = [info[b"length"]]; paths = [[info[b"name"].decode()]]
else:
    sizes = [f[b"length"] for f in files]
    paths = [[info[b"name"].decode()] + [p.decode() for p in f[b"path"]] for f in files]
total = sum(sizes)
s, e = info_span(raw)
piece_len = info[b"piece length"]
n_pieces = len(info[b"pieces"]) // 20

row("种子文件", os.path.basename(path))
row("种子文件大小", f"{len(raw):,} 字节 ({len(raw)/1024/1024:.2f} MiB)")
row("bencode 解析", f"{'完整' if end == len(raw) else '有多余字节'}，顶层键 {[k.decode() for k in t]}")
row("info.name", info[b"name"].decode())
if b"comment" in t:
    row("comment", t[b"comment"].decode())
if b"creation date" in t:
    row("creation date", f"{t[b'creation date']} ({datetime.datetime.fromtimestamp(t[b'creation date'], datetime.timezone.utc):%Y-%m-%d %H:%M:%S} UTC)")
row("infohash (SHA1)", hashlib.sha1(raw[s:e]).hexdigest())
row("文件数", f"{len(sizes):,}")
row("声明总大小", f"{total:,} 字节 = {total/1024**4:.4f} TiB = {total/1000**4:.4f} TB")
row("piece length", f"{piece_len/1024/1024:.0f} MiB，pieces {n_pieces:,} 个（应为 {(total+piece_len-1)//piece_len:,}）")
cnt = collections.Counter(sizes)
row("单文件大小分布", "")
for sz, n in sorted(cnt.items(), reverse=True):
    print(f"    {sz:>15,} 字节 = {sz/1024**3:.3f} GiB = {sz/1000**3:.3f} GB  x {n:,}")
depth = collections.Counter(len(p) for p in paths)
row("路径层数", f"{sorted(depth)}，各层目录名：")
for lvl in range(max(depth)):
    vals = collections.Counter(p[lvl] for p in paths if len(p) > lvl)
    if len(vals) > 3:
        print(f"    第{lvl+1}层: {len(vals):,} 种，例如 " + ", ".join(v[:16] + "…" if len(v) > 16 else v for v, n in vals.most_common(3)))
    else:
        print(f"    第{lvl+1}层: " + ", ".join(f"{v} ({n})" for v, n in vals.most_common()))
row("示例路径", "")
for p in paths[:3]:
    print("    " + "/".join(p))
