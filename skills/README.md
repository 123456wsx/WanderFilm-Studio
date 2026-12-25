# WanderFilm Studio Skills

本目录包含项目自有工作流、外部引入的分析 Skill 和题材参考 Skill。

## 外部引入的三个 Skill

| 目录 | Skill | 用途 | 当前集成状态 |
|---|---|---|---|
| photo-dedup/ | photo-dedup | pHash 相似照片聚类与人工挑选 | 已整理指令；文档引用的 dedup.py / review_server.py 未随文件提供 |
| footage-analyzer/ | footage-analyzer | 视频抽帧、场景分段、镜头清单 | 已整理指令；没有随附可执行分析脚本或视觉模型 |
| qc-video/ | qc-video | FFmpeg/FFprobe 视频音频技术 QC | 已整理指令；文档引用的 qc-scan.py / setup.ps1 等脚本未随文件提供 |

## 项目自有 Skill

- travel-media-organizer/：素材扫描、manifest 与人工盘点。
- travel-vlog-editor/：精选素材后的时间线与渲染流程。
- travel-cinematic-edit/：统筹三个外部 Skill 和项目 CLI 的总工作流。

## 参考 Skill

auto-video-editing-skills-main/ 保留上游仓库、LICENSE 和参考内容：
- travel-vlog-autoedit 适用于旅行叙事、现场声、人声、字幕与成片验证。
- vehicle-beat-autoedit 面向车辆/骑行题材，不应直接作为川西风景旅行片的默认规则。

## 调用原则

先阅读对应 SKILL.md，核对其引用的脚本路径和依赖，再执行。外部 Skill 的脚本未补齐前，仅把它们作为工作规范使用，不得声称已完成可执行集成。
