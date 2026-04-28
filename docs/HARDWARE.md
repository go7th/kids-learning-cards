# 硬件配置要求

按你打算走的路径选一档。**云端路径门槛最低**，连普通笔记本都能跑。

## 路径速选

| 你的硬件 | 推荐路径 | 配置 |
|---------|---------|------|
| 普通笔记本 / 老 Mac / Win / Linux | **全云端** | image=`pollinations`/`zhipu` · audio=`edge` |
| Apple Silicon Mac 16GB | 混合：图本地 + 音云端 | image=`mflux` · audio=`edge` |
| Apple Silicon Mac 32GB+ | **全本地**（隐私 + 零成本） | image=`mflux` · audio=`indextts` |
| 任何 GPU 服务器 | 暂不支持，欢迎 PR | — |

---

## 档位 A：全云端（最低门槛）

**适合**：任何能开浏览器的电脑、零硬件投资、不在乎一次几秒延迟。

| 项目 | 最低 | 推荐 |
|------|------|------|
| OS | macOS / Linux / Windows | 任意 |
| 内存 | **4 GB** | 8 GB |
| 磁盘 | 500 MB（脚本 + 生成内容） | 2 GB |
| Python | 3.10+ | 3.12 |
| 网络 | 能访问公网 | 稳定 5 Mbps+ |
| GPU | **不需要** | — |

**依赖**：
```bash
pip install jinja2 pyyaml requests edge-tts
```

**provider 选择**：
- 图片：`pollinations`（免费免 key）或 `zhipu`（免费送额度，详见 [CLOUD_API.md](CLOUD_API.md)）
- 音频：`edge`（免费免 key）

**单张卡耗时**：~10-20 秒（图 5-15s + 音 1-3s × 几个）

---

## 档位 B：图本地 + 音云端

**适合**：M2/M3 Mac 16GB，想省云端图片成本但不想配本地 TTS。

| 项目 | 最低 | 推荐 |
|------|------|------|
| 芯片 | M1 / M2 / M3 / M4 / M5（Apple Silicon） | M2 Pro 起 |
| 内存 | **16 GB** | 24 GB+ |
| 磁盘 | 30 GB（FLUX.1-schnell 模型 + 缓存） | 50 GB SSD |
| Python | 3.10+ | 3.12 |
| 网络 | 首次下载模型需要 24GB | 稳定 |
| GPU | Apple Metal（自动用） | — |

**依赖**：
```bash
pip install jinja2 pyyaml requests edge-tts
uv tool install --upgrade mflux
```

**首次跑会自动下载 FLUX.1-schnell（约 24GB）**到 `~/.cache/huggingface`。可用 `du -sh ~/.cache/huggingface/hub/models--black-forest-labs--FLUX.1-schnell` 查看。

**单张卡耗时**：图本地 ~25-35s（M5）/ ~50-90s（M1）+ 音云端 1-3s

---

## 档位 C：全本地（推荐 32GB Mac）

**适合**：M2 Pro+ 32GB / M3 Pro+ / M4 / M5；要离线可用、隐私敏感、要做几百张卡省钱。

| 项目 | 最低 | 推荐 |
|------|------|------|
| 芯片 | M2 Pro / M3 / M4 / M5 | M4 Pro / M5 |
| 内存 | **32 GB**（同时跑 image + audio 模型） | 32-64 GB |
| 磁盘 | 50 GB | 100 GB SSD |
| Python | 3.12（IndexTTS 强依赖） | — |
| 网络 | 首次下载模型 ~30 GB | — |
| GPU | Apple Metal | — |

**额外依赖**：
- IndexTTS-2 仓库需单独 clone + 设置 venv（任意路径，记录到环境变量）
- 准备一段 5-10 秒清晰参考音频（声音克隆 ref，最好是温柔老师/家长的录音）
- 配置环境变量 + 启动 HTTP API 服务：

```bash
# 1. 一次性配置（写入 ~/.zshrc 或 ~/.bashrc）
export INDEXTTS_REPO_DIR=/path/to/your/index-tts
export INDEXTTS_REF_AUDIO_ZH=/path/to/your-chinese-ref.wav
export INDEXTTS_REF_AUDIO_EN=/path/to/your-english-ref.wav  # 可选，没设会回落到 ZH
export INDEXTTS_API_URL=http://127.0.0.1:9876/tts            # 可选，默认值

# 2. 每次开机后启动服务（推荐写成 alias）
cd $INDEXTTS_REPO_DIR
.venv/bin/python <path-to>/indextts_api.py --port 9876
```

**单张卡耗时**：图 ~25s + 音 ~3-5s/段（首次加载模型多 30s）

**省钱估算**：
- 100 张卡（每张 1 图 + 4 音），云端 zhipu 约 RMB 5-15；本地零成本，但要先有合规硬件。

---

## 实测数据（M5 32GB）

| 流程 | 耗时 |
|------|------|
| FLUX.1-schnell 首次模型下载 | ~10-15 分钟（24GB） |
| FLUX.1-schnell 单张图（512×512, 4 步, 8bit） | ~25-35 秒 |
| Z-Image-Turbo 单张（备选模型） | ~15 秒 |
| IndexTTS-2 首次模型加载 | ~30 秒 |
| IndexTTS-2 单段中文音频 | ~3-8 秒 |
| edge-tts 单段（云端） | ~1-2 秒 |
| pollinations.ai 单图（云端） | ~5-15 秒 |
| zhipu cogview-3-flash 单图 | ~3-8 秒 |

---

## 性能 / 成本对比

| 维度 | 全云端 | 图本地+音云端 | 全本地 |
|------|--------|---------------|--------|
| 单张卡时间 | 10-20s | 25-40s | 30-45s |
| 100 张成本 | RMB 0-15 | RMB 0-3 | RMB 0 |
| 离线可用 | ❌ | 部分 | ✅ |
| 首次启动 | 30 秒 | 15 分钟（下模型） | 20-30 分钟 |
| 内存占用 | <1 GB | ~6-12 GB | ~12-20 GB |
| 隐私 | 文本 / prompt 上传 | 仅文本上传（音频走云） | 完全本地 |

---

## 常见问题

**Q：我用的 Intel Mac / 没有 GPU 的 Linux 服务器，能跑本地吗？**
A：mflux 仅支持 Apple Silicon。请走档位 A 全云端。

**Q：M1 Air 8GB 能跑 mflux 吗？**
A：勉强能跑 4-bit 量化版（`-q 4`），但内存压力大、容易 swap，速度 1-2 分钟/张。建议升级或走云端。

**Q：能用 OpenAI / Gemini 替代 zhipu 吗？**
A：能。在 `shared/providers/` 加一个 `image_openai.py` 实现 `generate(prompt, output_path, ...)` 即可。架构已抽象。

**Q：一定要 IndexTTS-2 吗？**
A：不一定。`edge-tts` 的 `zh-CN-XiaoxiaoNeural` 中文女声很好听，对儿童卡片完全够用。除非你有特定老师/家长声音想克隆，否则推荐 `edge`。
