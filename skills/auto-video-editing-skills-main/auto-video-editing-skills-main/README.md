# Auto Video Editing Skills

一组可以持续扩展的 Codex 自动剪辑 Skills。

这个仓库不是一个固定模板，而是一个自动剪辑能力库。每一种视频类型拥有
独立的 Skill、审美规则和验收标准，同时共享“完整理解素材、版本化剪辑、
成片验证”的基础原则。

## 当前包含的剪辑能力

| Skill | 适合的内容 | 核心方法 |
|---|---|---|
| [`vehicle-beat-autoedit`](skills/vehicle-beat-autoedit/) | 摩托车、汽车、自行车、卡丁车及其他车辆素材 | BPM/重拍检测、卡点剪辑、运动连续性、360° 重构、音画同步 |
| [`travel-vlog-autoedit`](skills/travel-vlog-autoedit/) | 旅行记录、人物、街景、天气、美食与现场对白 | 旅行叙事、完整动作前置、人声/现场声/BGM 分层、精准文案、情绪化结尾 |

它们是两种并列能力：

```text
Auto Video Editing Skills
├── 车辆卡点剪辑：节奏、速度、运动、视角
└── 旅行 Vlog：故事、人物、环境、声音、文字
```

后续可以继续增加新的目录，例如美食短片、访谈重剪、产品视频、婚礼记录
或活动花絮，而不需要把所有剪辑逻辑塞进一个巨大的 Skill。

## 安装

克隆仓库：

```bash
git clone https://github.com/difanyi/auto-video-editing-skills.git
cd auto-video-editing-skills
```

安装全部 Skills：

```bash
python3 scripts/install.py --all
```

只安装车辆卡点剪辑：

```bash
python3 scripts/install.py vehicle-beat-autoedit
```

只安装旅行 Vlog 剪辑：

```bash
python3 scripts/install.py travel-vlog-autoedit
```

默认安装到 `~/.codex/skills`。可以用 `--destination` 指定其他目录。安装后
重新启动 Codex。

## 使用

车辆卡点视频：

```text
使用 $vehicle-beat-autoedit，把这些摩托车素材和我提供的 BGM
剪成一条 45 秒的卡点视频，保留公路和骑手视角。
```

```text
使用 $vehicle-beat-autoedit，把汽车赛道素材剪成竖屏短片，
切点跟随重拍，保证车辆运动方向连贯。
```

旅行 Vlog：

```text
使用 $travel-vlog-autoedit，把这批旅行素材剪成一条有叙事的 Vlog。
保留人声，字幕匹配天气和地点，完成后直接给我成片。
```

```text
把完整哼唱动作放在开头，加入 0.75 秒黑幕，
正片开始时再播放 BGM，并确保原位置没有重复。
```

## 两个 Skill 的共同原则

- 完整检查用户指定的素材范围
- 不修改原始素材，所有结果版本化
- 复杂动作和声音边界必须逐帧、逐段确认
- 用户提供或明确授权的音乐才能进入成片
- 精准修改，不破坏已经接受的画面
- 技术导出后还要检查解码、音画时长、黑帧和静音
- 自动检测不能替代最终的视觉和听觉检查

## 目录结构

```text
auto-video-editing-skills/
├── README.md
├── skills/
│   ├── vehicle-beat-autoedit/
│   │   ├── SKILL.md
│   │   ├── agents/openai.yaml
│   │   └── references/vehicle-edit-profile.md
│   └── travel-vlog-autoedit/
│       ├── SKILL.md
│       ├── agents/openai.yaml
│       ├── references/
│       └── scripts/verify_video.py
└── scripts/
    └── install.py
```

## 扩展新的剪辑能力

每个新能力放在 `skills/<skill-name>/`，至少包含：

```text
skills/<skill-name>/
├── SKILL.md
└── agents/openai.yaml
```

详细的剪辑语言放进 `references/`，确定性的分析或验证工具放进
`scripts/`。保持每个 Skill 职责单一，让 Codex 能根据用户请求准确选择。

## License

MIT
