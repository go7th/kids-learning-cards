# 云端免费 API 申请指南

适合：本地配置不够 / 想要更快出图 / 嫌 mflux 24GB 模型太大。

按"申请难度"由易到难排：

---

## 1. Pollinations.ai（图） — ⭐ 0 步申请

**无需 API key、无需注册、无需付费**。直接 HTTP GET。

**用法**：
```bash
export IMAGE_PROVIDER=pollinations
python3 tools/batch_generate.py cards/english/cat.yaml
```

**特点**：
- 免费、无配额限制（合理使用）
- 模型：FLUX、SDXL、Stable Diffusion
- 单图约 5-15 秒
- 不保证 SLA，偶尔慢或超时

**适合**：起步试用、低频生成、demo 演示。

**不适合**：商业批量、对画质有强一致性要求。

---

## 2. Microsoft Edge TTS（音） — ⭐ 0 步申请

**无需 API key、调用微软 Edge 浏览器内置语音**（非官方 API，但稳定多年）。

**用法**：
```bash
pip install edge-tts
export AUDIO_PROVIDER=edge
python3 tools/batch_generate.py cards/english/cat.yaml
```

**推荐 voice**（已预设在 `shared/providers/audio_edge.py`）：

| 语言 | Voice ID | 风格 |
|------|---------|------|
| 中文女 | `zh-CN-XiaoxiaoNeural` | 温柔，**儿童卡首选** |
| 中文男 | `zh-CN-YunxiNeural` | 自然 |
| 中文儿童感 | `zh-CN-XiaoyiNeural` | 软糯 |
| 英文女 | `en-US-JennyNeural` | 温柔老师 |
| 英文男 | `en-US-GuyNeural` | 标准 |
| 英国英文 | `en-GB-SoniaNeural` | 英式 |

切 voice：YAML 里加 `voice: en-US-JennyNeural`。

---

## 3. 智谱 AI BigModel（图） — ⭐⭐ 注册送额度

**新用户注册送 RMB ~50 体验金**，足够生成几百张图。模型 CogView 系列对中文 prompt 友好。

### 申请步骤

1. 打开 https://open.bigmodel.cn/
2. 点 **登录/注册**，用手机号 + 验证码
3. 登录后进入 **API Keys** 页面：https://open.bigmodel.cn/usercenter/apikeys
4. 点 **添加新的 API Key**，复制生成的 key
5. 设置环境变量：
   ```bash
   export ZHIPU_API_KEY="你的key"
   ```
6. 跑一张测试：
   ```bash
   python3 shared/image_generator.py "a cute cat" /tmp/cat.png zhipu
   ```

### 模型选择

| 模型 | 价格 | 特点 |
|------|------|------|
| `cogview-3-flash` | **免费** | 速度快（3-8s），质量足够卡片用，**默认** |
| `cogview-3-plus` | 付费 | 质量更高，~RMB 0.05/张 |
| `cogview-4` | 付费 | 最新最强，~RMB 0.10/张 |

切模型：YAML 里 `image: { provider: zhipu, model: cogview-3-plus }`。

### 优势
- 中文 prompt 理解强
- API 接口稳定、有 SLA
- 速度快（3-8 秒）
- 新用户额度足够 100+ 卡

### 限制
- 只支持几个固定尺寸（512/768/1024/1440/2048）
- 免费版 `cogview-3-flash` 偶尔有限速

---

## 4. Cloudflare Workers AI（图，备选） — ⭐⭐ 免费

每天 1 万次免费调用，包含 FLUX.1-schnell。

### 申请步骤
1. 注册 https://dash.cloudflare.com/sign-up
2. 进入 **AI** → **Workers AI** → **Get Started**
3. 创建 API token：**My Profile** → **API Tokens** → **Create Token** → 选 "Workers AI"
4. 拿到 `CF_API_TOKEN` 和 `CF_ACCOUNT_ID`

> 当前项目暂未实现该 provider，需要的话在 `shared/providers/image_cloudflare.py` 加一个文件，照 `image_zhipu.py` 抄写 `generate()` 即可（大概 30 行）。

API: `https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/@cf/black-forest-labs/flux-1-schnell`

---

## 5. Google AI Studio Gemini（图） — ⭐⭐ 免费配额

每分钟 / 每日有配额，对个人用户基本够用。

### 申请步骤
1. 打开 https://aistudio.google.com/
2. Google 账号登录
3. 顶部 **Get API Key** → **Create API Key**
4. 拿到 key，设 `GEMINI_API_KEY=...`

> 暂未实现，加 provider 文件即可。Gemini 2.0 Flash Image 可用。

---

## 6. OpenAI / DALL-E（图） — ⭐⭐⭐ 付费

无免费额度（旧账号有 $5 试用，新账号已无）。每张 GPT-Image-1 约 $0.04。

不推荐儿童卡日常生成，但画质最稳定。

---

## 7. 阿里通义万相（图） — ⭐⭐ 注册送额度

阿里云 DashScope。新用户送试用包。

申请：https://dashscope.console.aliyun.com/

> 暂未实现 provider。

---

## 切换 provider 的最简流程

```bash
# 临时切换：env var
export IMAGE_PROVIDER=zhipu
export AUDIO_PROVIDER=edge
export ZHIPU_API_KEY="..."
python3 tools/batch_generate.py cards/english/cat.yaml

# 永久切换：写到 ~/.zshrc
echo 'export IMAGE_PROVIDER=pollinations' >> ~/.zshrc
echo 'export AUDIO_PROVIDER=edge' >> ~/.zshrc

# 单卡 override：YAML
# cards/english/dog.yaml
type: english
subject: dog
image:
  prompt: "a friendly dog"
  provider: zhipu       # 这张卡用 zhipu，其他卡按全局
audio_provider: edge
```

---

## 推荐组合

| 场景 | 图 | 音 | 月成本 |
|------|---|---|-------|
| 第一次试 | pollinations | edge | RMB 0 |
| 日常 100 张以内 | zhipu cogview-3-flash | edge | RMB 0（用免费额度） |
| 100-1000 张追求画质 | zhipu cogview-3-plus | edge | RMB ~30-100 |
| 隐私敏感 + 有 Mac 32GB | mflux 本地 | indextts 本地 | RMB 0 |
| 想克隆特定声音 | 任意 | indextts + 自录 ref | 视图选 |

---

## 给云端 provider 加一个新选择（开发者）

在 `shared/providers/` 创建新文件，比如 `image_my_provider.py`：

```python
NAME = "my_provider"

def generate(prompt: str, output_path, *, seed=42, size=512, **_) -> Path:
    # 调你的 API
    response = requests.post(...)
    output_path.write_bytes(response.content)
    return output_path
```

然后在 `shared/image_generator.py` 顶部 `from providers import image_my_provider` 并加进 `PROVIDERS` 字典。

完事。`PROVIDERS["my_provider"]` 就能用了，YAML / CLI / env 全部支持。
