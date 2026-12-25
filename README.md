# WanderFilm Studio

**WanderFilm Studio（旅迹）** 是一套本地优先的 AI 辅助旅行影像制作工作流，覆盖素材盘点、照片去重、视频镜头分析、技术质量检查、故事规划、时间线编辑和 FFmpeg 渲染。原始照片与视频可保留在 D 盘或其他磁盘，不需要复制到代码仓库。

> 当前阶段以可靠的素材分析、人工精选和基础渲染为主。Skill 提供工作规范；只有实际存在并通过验证的脚本或模型才算已集成能力。

## 1. 环境准备

- Python 3.11+
- FFmpeg / FFprobe
- Pillow

```powershell
cd E:\Git\project\WanderFilm-Studio
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,heic]"
```

将 FFmpeg 的 bin 目录加入 Windows PATH，或指定绝对路径：

```powershell
$env:TRAVEL_VLOG_FFMPEG = "E:\Download\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"
$env:TRAVEL_VLOG_FFPROBE = "E:\Download\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffprobe.exe"
ffmpeg -version
ffprobe -version
```

## 2. 推荐素材工作区

```text
D:\Picture\Shakers\2026-12-川西\
├── Original/                 原始照片、视频、音乐（只读）
└── WanderFilm-Output/
    ├── 01_Asset_Inventory/
    ├── 02_Photo_Analysis/
    ├── 03_Video_Analysis/
    ├── 04_Storyboards/
    ├── 05_Audio_Analysis/
    ├── 06_Timeline/
    ├── 07_Preview/
    └── 08_Final/
```

项目代码放在 E 盘。素材不需要复制进项目目录，分析工具可直接读取 D 盘路径。不要把输出目录放进 Original 内部。

## 3. 基础 CLI 工作流

### 第一步：扫描和分析

```powershell
wanderfilm analyze "D:\Picture\Shakers\2026-12-川西\Original" --output "D:\Picture\Shakers\2026-12-川西\WanderFilm-Output\01_Asset_Inventory"
```

### 第二步：人工精选

先查看输出目录中的 overview.md、assets.csv、manifest.json 和关键帧，再按素材 ID 标记：

```powershell
wanderfilm review "D:\path\manifest.json" --asset-id asset-00001 --status selected
wanderfilm review "D:\path\manifest.json" --asset-id asset-00002 --status rejected
```

支持 selected、rejected、needs_visual_review、needs_clip_review。

### 第三步：生成剪辑计划

```powershell
wanderfilm plan-edit "D:\path\manifest.json" --output "D:\path\06_Timeline" --duration 240
```

### 第四步：渲染 MP4

```powershell
wanderfilm render "D:\path\06_Timeline\timeline.json" --output "D:\path\08_Final\WanderFilm-01.mp4" --width 1920 --height 1080 --fps 30 --title "川西 · 一路风雪"
```

可选参数：
- `--music`：仅使用用户提供或已获授权的音乐。
- `--subtitles`：烧录 SRT。
- `--width 1080 --height 1920`：竖屏导出。
- `--ffmpeg`：指定 FFmpeg 路径。

已有输出文件不会被覆盖。

## 4. Skills 使用顺序

1. **photo-dedup**：照片完全重复和近似重复聚类，人工选择代表照片。
2. **footage-analyzer**：视频全片抽帧、场景分段、镜头清单和可用时间段。
3. **qc-video**：检查黑帧、冻结、模糊、音频异常等技术问题。
4. **人工复核**：决定照片和视频片段是否保留。
5. **travel-cinematic-edit**：规划旅行叙事、镜头顺序、音乐和节奏。
6. **wanderfilm plan-edit / render**：生成时间线并渲染成片。

### 当前三个外部 Skill 的集成状态

- photo-dedup：上传文件是 Skill 指令；它引用的 scripts/dedup.py 和 scripts/review_server.py 未随文件提供。
- footage-analyzer：上传文件定义了视频分析流程，没有附带可执行分析脚本或视觉模型。
- qc-video：Skill 引用 scripts/qc-scan.py、setup.ps1 和 requirements.txt，但这些脚本文件未包含在上传内容中。

因此，这三个 Skill 目前已整理为项目工作规范，尚不能全部视为可直接执行的工具。补齐脚本并通过测试后才能标记为已集成。

## 5. 当前能力和边界

- 支持 JPG/JPEG/PNG/WEBP/HEIC 与 MP4/MOV/M4V/AVI。
- 已有照片元数据、缩略图、视频元数据和定时关键帧提取。
- 已有人工精选、3–5 分钟时间线规划和 FFmpeg 基础渲染。
- 当前镜头间采用硬切；复杂叠化、节拍自动卡点、AI 语义镜头评分仍属于后续增强项。
- 当前 Python 导入包仍叫 travel_vlog，以保持现有代码和测试兼容；对外项目名和推荐命令已改为 WanderFilm Studio / wanderfilm。
- 原 travel-vlog 命令保留为兼容别名。修改 pyproject.toml 后需重新执行 pip install -e ".[dev,heic]" 注册命令。
- 未接入真实视觉模型时，不声称完成 AI 场景理解或审美评分；不自动下载音乐。

## 6. 协作方式

- ChatGPT：架构方案、算法设计、代码示例与代码审查。
- DSH Agent：本地文件操作、依赖核验、代码修改和测试执行。
- dsh-drawai：分镜、素材联系表和时间线可视化。
- 用户：素材选择、风格确认和成片验收。

同一任务只指定一个代码执行者。原始素材只读，分析结果和渲染输出写入独立目录。

## 7. 开发验证

```powershell
python -m pip install -e ".[dev,heic]"
python -m pytest -q
ruff check src tests
wanderfilm --help
travel-vlog --help  # 兼容命令入口
```

