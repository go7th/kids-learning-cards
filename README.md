# 儿童学习卡片生成器（5-7 岁幼小衔接）

输入一个学习对象（汉字 / 中文词 / 英语单词 / 拼音 / 数字），生成一张包含 AI 插画 + 标准发音 + 阅读阶梯 + 亲子互动的学习卡（HTML），并自动入库管理。

支持 **本地** 和 **云端** 两条 AI 路径，可按需切换：本地路径完全离线、零成本；云端路径无需高配硬件、5 分钟上手。

设计参考魏智渊识字方法论 + 左民安字源考据 + 自然拼读法 + 5-7 岁认知发展规律，融合本地 AI（mflux + IndexTTS-2）和云端 AI（pollinations / 智谱 / edge-tts）双栈。

## 效果展示

5 种卡片类型各取一张实际渲染（点开查看大图）：

| 🀄 识字 · 山 | 📝 词语 · 苹果 | 📕 英语 · cat |
|:---:|:---:|:---:|
| ![hanzi 山](img/preview-hanzi-shan.png) | ![word 苹果](img/preview-word-pingguo.png) | ![english cat](img/preview-english-cat.png) |
| 字源故事 + 字形演变 | 词义概括 + 同类家族 | 自然拼读 + 同音族 |

| 🔤 拼音 · b | 🔢 数字 · 5 | 🀄 识字 · 八 |
|:---:|:---:|:---:|
| ![pinyin b](img/preview-pinyin-b.png) | ![number 5](img/preview-number-5.png) | ![hanzi 八](img/preview-hanzi-ba.png) |
| 四线三格 + 拼读组合 | 数感点子 + 数的分解 | 双向链接：自动连到 b 卡 |

> 5 类卡片共用同一套设计语言（卡片式布局、温暖配色、移动端 440px 宽），按类型区分主色——识字卡红、词语卡绿、英语卡橙红、拼音卡橙、数字卡蓝。所有卡都包含 AI 插画 + 标准发音（IndexTTS-2 / Edge TTS） + 阅读阶梯 + 爸妈 3 分钟带法 + 自动生成的「相关卡片」双向链接。

## 五种卡片

| 类型 | 触发示例 | 模块亮点 |
|------|---------|---------|
| 🀄 **识字卡** hanzi | 「字卡：山」 | 字源故事 / 字形演变 / 偏旁家族 / 汉字叔叔外链 |
| 📝 **词语卡** word | 「词卡：苹果」 | 词义概括 / 同类词族 / 词由字组成 |
| 📕 **英语卡** english | 「英语卡：apple」 | 自然拼读 / 同 rime 族 / 双语阶梯 |
| 🔤 **拼音卡** pinyin | 「拼音卡：b」 | SVG 四线三格 / 形象口诀 / 拼读组合 |
| 🔢 **数字卡** number | 「数字卡：5」 | 数感点子 / 分解 / 比较 / 双语 |

## 快速上手（5 分钟，云端版）

最低门槛：**任意 Mac/Linux/Windows，Python 3.10+，8GB 内存**。

```bash
# 1. 克隆 + 进目录
cd kids-learning-cards
pip install jinja2 pyyaml requests edge-tts

# 2. 生成第一张卡（云端 image + 云端 audio，全免费无 key）
export IMAGE_PROVIDER=pollinations
export AUDIO_PROVIDER=edge
python3 tools/batch_generate.py cards/english/cat.yaml

# 3. 看效果
open index.html
```

详见：[docs/HARDWARE.md](docs/HARDWARE.md) 配置要求 · [docs/CLOUD_API.md](docs/CLOUD_API.md) 云端 API 申请。

## 项目结构

```
kids-learning-cards/
├── README.md
├── docs/
│   ├── HARDWARE.md          # 硬件配置要求（本地/云端）
│   └── CLOUD_API.md         # 云端 API 申请指南（含 zhipu）
├── shared/
│   ├── image_generator.py   # 图片 dispatcher（mflux / pollinations / zhipu）
│   ├── audio_generator.py   # 音频 dispatcher（indextts / edge）
│   ├── db.py                # SQLite 注册表
│   ├── cross_links.py       # 卡间双向链接逻辑
│   └── providers/           # provider 实现
│       ├── image_mflux.py
│       ├── image_pollinations.py
│       ├── image_zhipu.py
│       ├── audio_indextts.py
│       └── audio_edge.py
├── templates/               # Jinja2 卡片模板（5 种类型）
│   ├── _base_css.j2
│   ├── english.html.j2
│   ├── hanzi.html.j2
│   ├── word.html.j2
│   ├── pinyin.html.j2
│   └── number.html.j2
├── cards/                   # 卡片定义 YAML（声明式）
│   ├── english/cat.yaml
│   ├── hanzi/...
│   ├── word/...
│   ├── pinyin/...
│   └── number/...
├── tools/
│   ├── batch_generate.py    # 批量生成（YAML → 完整卡）
│   ├── inject_links.py      # 注入卡间链接
│   ├── build_index.py       # 生成索引页
│   └── export_pdf.py        # 导出 PDF
├── english-card/SKILL.md    # 各类型方法论说明（Claude Code Skill 格式）
├── hanzi-card/SKILL.md
├── word-card/SKILL.md
├── pinyin-card/SKILL.md
├── number-card/SKILL.md
├── *-card/output/           # 生成的 HTML / 图 / 音频
├── exports/                 # 导出的 PDF（type/subject.pdf）
├── index.html               # 全部卡片索引（自动生成）
└── cards.db                 # SQLite 注册表
```

## 工作流程

```
   YAML 卡定义
       │
       ▼
batch_generate.py
       │
       ├──→ image_generator → 选 provider → mflux / pollinations / zhipu
       ├──→ audio_generator → 选 provider → indextts / edge
       ├──→ Jinja2 模板渲染 → HTML
       ├──→ db.register → cards.db
       │
       ▼
post-processing
       ├──→ inject_links.py（添加"相关卡片"模块）
       └──→ build_index.py（重建 index.html）
       │
       ▼ (可选)
export_pdf.py → exports/*.pdf
```

## Provider 切换

### 命令行参数（最高优先级）

```bash
python3 tools/batch_generate.py cards/english/cat.yaml \
  --image-provider zhipu \
  --audio-provider edge
```

### 环境变量

```bash
export IMAGE_PROVIDER=pollinations  # mflux | pollinations | zhipu
export AUDIO_PROVIDER=edge          # indextts | edge
```

### YAML 字段（每卡独立）

```yaml
type: english
subject: cat
image:
  prompt: "a cute cat"
  provider: zhipu     # 这张卡用云端
audio_provider: edge  # 这张卡用云端音频
```

### 优先级

CLI 参数 > YAML 字段 > 环境变量 > 默认值（mflux + indextts）

## 核心命令速查

```bash
# 批量生成
python3 tools/batch_generate.py cards/english/cat.yaml          # 单张
python3 tools/batch_generate.py cards/english/*.yaml            # 一类
python3 tools/batch_generate.py --all                           # 全部
python3 tools/batch_generate.py --type english --all            # 单类全部
python3 tools/batch_generate.py cards/X.yaml --force            # 强制重做

# 后处理
python3 tools/inject_links.py                                   # 刷新双向链接
python3 tools/build_index.py                                    # 重建索引页

# 导出
python3 tools/export_pdf.py                                     # 全部导出 PDF
python3 tools/export_pdf.py --type hanzi                        # 只导某类
python3 tools/export_pdf.py --type word --subject 苹果           # 单张

# 直接调用 generator（脚本中）
python3 shared/image_generator.py "a red apple" out.png pollinations
python3 shared/audio_generator.py "你好" out.wav edge zh
```

## 依赖（最少集合）

```bash
# 必装（任何 provider 都需要）
pip install jinja2 pyyaml requests

# 用云端 audio（推荐起步）
pip install edge-tts

# 用本地 image（mflux）
uv tool install --upgrade mflux

# 本地 audio（IndexTTS-2）需要单独装服务，详见 docs/HARDWARE.md
```

## 设计哲学

融合多家方法论：

- **魏智渊识字方法论**："词是一种概括"、字源识字法、字族迁移、阅读自动化
- **左民安《细说汉字》**：字源考据、本义/引申义、字形演变
- **自然拼读 (Phonics)**：音素分解、韵母家族、可解码 vs sight word
- **皮亚杰数感发展论 + CPA 学习路径**：具象 → 图像 → 抽象
- **5-7 岁认知发展规律**：句长 ≤8 词、听说先行、形象记忆优先

由此提炼出 5 条铁律：

1. **儿童可理解** — 5 岁能复述，7 岁能造句
2. **家长可操作** — 3 分钟带法，不讲大道理
3. **画面 + 故事 + 语境 + 互动** — 不机械识记
4. **类内迁移、类间链接** — 学一个连一族（同 rime / 同偏旁 / 同水果）
5. **本地优先、云端兜底** — 离线可用、低配可云端

## 已知限制

- **FLUX.1-schnell 数数不准**：不要让它画"5 个苹果"，改画"数字 5 + 几个装饰物"
- **IndexTTS-2 默认参考音是中文**：英文卡发音可用但不够地道，建议自录英文老师音替换 `shared/providers/audio_indextts.py` 中的 `DEFAULT_REFS["en"]`，或切到 `audio_edge`（en-US-JennyNeural 是儿童友好的英文女声）
- **Zhipu 免费额度**：新账号有 RMB ~50 体验额度，用完需要充值或切回本地/Pollinations

## License

本项目采用 **[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0)**（SPDX: `PolyForm-Noncommercial-1.0.0`）。

- ✅ **个人 / 教育 / 科研 / 公益机构 / 政府机构 / 业余爱好** — 免费使用、修改、分发（保留许可证 + Required Notice）
- ❌ **任何商业用途** — 包括集成付费产品、SaaS、付费课程、转售、应用商店收费上架等

商业授权请邮件 **go7thxin@gmail.com** 获取。完整条款见 [LICENSE](LICENSE)。

第三方资源（hanzi_freq.csv / mflux / IndexTTS-2 / edge-tts / Pollinations / Zhipu 等）按各自原始许可使用，本许可证不覆盖。
