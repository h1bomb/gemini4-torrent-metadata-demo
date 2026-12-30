#!/usr/bin/env python3
"""生成一个通用的「仅元数据」演示种子，用来说明：种子里声明的文件名和大小只是文字，不代表真的有这些数据。

- 文件名、种子名都明确标注 DEMO-NOT-REAL，不模仿任何真实项目或泄露事件
- 不写 creation date，不伪造任何时间
- 分片哈希全部填 0，任何客户端校验都会立刻失败，无法被当成真实资源
只用 Python 标准库，不联网、不连接 tracker。
"""

def bencode(x):
    if isinstance(x, int): return f"i{x}e".encode()
    if isinstance(x, bytes): return f"{len(x)}:".encode() + x
    if isinstance(x, str): return bencode(x.encode())
    if isinstance(x, list): return b"l" + b"".join(bencode(i) for i in x) + b"e"
    if isinstance(x, dict):
        items = sorted(x.items(), key=lambda kv: kv[0])
        return b"d" + b"".join(bencode(k) + bencode(v) for k, v in items) + b"e"

NUM_FILES = 16
FILE_SIZE = 64 * 1024**3          # 每个文件「声明」64 GiB
PIECE_LEN = 64 * 1024**2          # 64 MiB 一片

files = [{"length": FILE_SIZE, "path": [f"DEMO_NOT_REAL_{i:02d}.bin"]} for i in range(NUM_FILES)]
total = NUM_FILES * FILE_SIZE
num_pieces = (total + PIECE_LEN - 1) // PIECE_LEN

torrent = {
    "comment": "EDUCATIONAL DEMO ONLY - metadata only, no real data exists. 仅用于科普演示",
    "created by": "whycallqq metadata demo",
    "info": {
        "name": "DEMO-NOT-REAL-metadata-only",
        "piece length": PIECE_LEN,
        "pieces": b"\x00" * (num_pieces * 20),   # 全 0 占位，不对应任何数据
        "files": files,
    },
}

out = "demo-not-real.torrent"
data = bencode(torrent)
with open(out, "wb") as f:
    f.write(data)
print(f"[+] 已生成 {out}：声明 {NUM_FILES} 个文件、共 {total / 1024**4:.2f} TiB，种子本身只有 {len(data) / 1024:.0f} KiB")
