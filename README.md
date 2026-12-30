# BitTorrent 元数据演示

本仓库是「为什么叫QQ」频道视频《Gemini 4 圣诞被盗与 5.02TB 种子真伪》的配套代码，仅用于科普演示 BitTorrent 元数据（`.torrent`）的结构。

核心结论：种子文件里的文件名、文件大小和分片哈希都只是可以随手填写的文字和字节。一个「声明」有 1 TiB 内容的种子，本身只有几百 KB，而且不需要硬盘上真的有这些数据。所以**种子显示的大小和目录结构，本身不能证明任何数据真的存在**。看到网传的「泄露种子」，别好奇下载，以防钓鱼。

为避免被滥用，本演示刻意做了去敏处理：

- 种子名和文件名都明确标注 `DEMO-NOT-REAL`，不模仿任何真实项目、模型或泄露事件的目录结构；
- 不写入创建时间，不伪造任何时间戳；
- 分片哈希全部填 0，任何 BT 客户端校验都会立即失败；
- 代码只在本地生成和读取元数据，不联网，不连接 tracker 或其他节点，不包含任何真实数据或模型权重。

This is a de-identified educational demo of BitTorrent `.torrent` metadata. File names are clearly marked DEMO-NOT-REAL, no timestamp is set, piece hashes are all zeros, and nothing connects to the network.

## 文件

- `make_demo_torrent.py`：生成 `demo-not-real.torrent`，声明 16 个文件、共 1 TiB。
- `verify_torrent.py`：解析种子文件，输出文件数、声明总大小、分片数量、infohash 和目录结构。也可以用来检查你手上任何 `.torrent` 的元数据。

## 依赖

Python 3.8 或更高版本，只用标准库。

## 运行方式

```bash
python3 make_demo_torrent.py
python3 verify_torrent.py demo-not-real.torrent
```

预期输出：

```text
[+] 已生成 demo-not-real.torrent：声明 16 个文件、共 1.00 TiB，种子本身只有 321 KiB
```

清理：

```bash
rm demo-not-real.torrent
```

## 许可证

[MIT](LICENSE)
