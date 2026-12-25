# 外部 Skill 与工具接入

用户稍后可将已下载的 Skill 项目复制到本目录，建议保留其原始目录名与许可证文件，不要直接覆盖 `skills/travel-media-organizer/` 或 `skills/travel-vlog-editor/`。

接入步骤：
1. 复制外部项目到 `integrations/<项目名>/`。
2. 阅读其 `SKILL.md`、依赖、脚本入口和许可证，确认适用范围。
3. 将外部 Skill 作为专项能力调用：素材理解/镜头评价归素材分析阶段；镜头排序/节奏/时间线归剪辑规划阶段。
4. 先通过小样本验证，再将稳定的调用方式封装为本项目 provider 或 adapter。
5. 不重复实现已有能力，不允许外部 Skill 绕过原始素材只读和输出不覆盖规则。

当前预留两个参考接入位置：`auto-video-editing-skills`（剪辑工作流参考）以及 Filmora AI 视频分析能力（仅作为功能参考，不代表已集成）。
