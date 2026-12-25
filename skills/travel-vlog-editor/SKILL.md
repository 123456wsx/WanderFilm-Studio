# travel-vlog-editor

## 目标
基于人工精选素材，规划并渲染一支 3–5 分钟、Cinematic 电影感旅行 Vlog。

## 工作流程
1. 读取 `manifest.json`，检查素材路径、视频时长、关键帧与分析异常。
2. 按开场、环境建立、旅途过渡、核心高光、人物/细节、收尾组织叙事。
3. 使用 `wanderfilm review <manifest.json> --asset-id <ID> --status selected|rejected` 标记精选素材。
4. 运行 `wanderfilm plan-edit <manifest.json> --output <计划目录> --duration 240`，生成 `timeline.json` 与 `edl.json`。
5. 人工检查时间线镜头顺序、素材入出点和叙事节奏；必要时直接编辑 timeline JSON。
6. 使用 `wanderfilm render <timeline.json> --output <output.mp4>` 生成 MP4。
7. 可通过 `--music` 添加用户提供/授权音乐，通过 `--subtitles` 添加 SRT，通过 `--title` 添加片头标题；按需设置分辨率和帧率。

## 输出约束
- 原始素材目录只读，不复制、不移动、不改名、不删除。
- 分析、剪辑计划、最终视频必须写入独立输出目录；默认拒绝覆盖已有输出。
- 当前转场为硬切；复杂叠化、自动卡点和语义 AI 评分不属于当前已实现能力。
- 音乐必须由用户提供或明确授权；不自动下载版权音乐。
- 未配置真实视觉模型时，不得声称完成 AI 场景理解或审美评分。
