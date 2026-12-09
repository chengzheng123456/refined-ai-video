# refined-ai-video

WorkBuddy 技能：用「静态图先锁质感 → 图生视频」的两段式路径，解决 AI 画面呆板、塑料感、示意图感。

## 它解决什么

纯文生视频同时要决定「画面长什么样」和「画面怎么动」，空间自由度高，容易糊成示意图。先出照片级静帧锁死材质/光影/构图，再把这张图当首帧只让它动，出错率大幅下降。

## 文件

- SKILL.md：主技能（触发条件、三段式工作流、成本铁律、三关口、诚实边界）
- references/prompt-templates.md：模板 A 静帧 / B 图生视频 / C 角色卡 / D 负面词固定串
- references/asset-ledger.md：场景/道具/角色锚点登记表
- references/local-toolchain.md：ImageGen/VideoGen 参数实测、剪映 ffmpeg 命令、踩坑
- scripts/assemble.py：拼接＋烧字幕＋抽帧核验脚本（Pillow + 剪映 ffmpeg）

## 安装

把本仓库下载到 WorkBuddy 技能目录：

`~/.workbuddy/skills/refined-ai-video/`

保留目录结构即可。

## 注意

- references/local-toolchain.md 记录的是作者本机实测路径（剪映版本、D 盘目录等），换机器请按实际重探。
- 文生图/图生视频会消耗积分：静帧约 5–10 积分/张，5 秒视频约 50–100 积分/条；生成前先告知用户预估总量。
- 本技能产出多为验证片段，未完成后期与本人验收前不要标「可发布」。

## 来源

2026-12-08 在 WorkBuddy 中用 ImageGen + VideoGen 实跑验证：首帧质感完整继承、无崩坏。
