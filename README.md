# 出差助手演示视频

根目录是 15 个 MP4 成片，制作脚本、图层、图片和音频在 `production/`。

## 在 Windows 上修改并导出

在仓库根目录打开 PowerShell，使用 Python 3.12 和 Windows 微软雅黑字体。以下示例会重新生成普通高度的三阶段进度顶栏，覆盖根目录的同名 MP4。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python production/render_progress_header.py
```

将最后一行的文件名替换为下表中的脚本即可制作其他视频。改文案或节奏时，先在对应脚本中搜索屏幕文字、时间或帧数。

| 成片 | production 下的渲染脚本 |
| --- | --- |
| 开场动效 | render_video.py |
| 语音提计划演示 | render_video2.py |
| 无出差计划演示 | render_video3.py |
| 三阶段进度顶栏、加高版 | render_progress_header.py、render_progress_header_tall.py |
| 出差中随时记 | render_trip_matched.py |
| 隔天补记出差情况 | render_backfill_matched.py，文案和字段来自 render_trip_backfill.py |
| 本周出差总结 | render_week.py |
| 本周出差总结与自动填报 | render_week_skill.py，读取根目录的本周出差总结 MP4 |
| 等你来聊（片尾） | render_chat_outro.py |
| Agent 自动填报与 OA 流程 | agent_report_scene.py |
| 电脑头像版和电脑屏幕版 | agent_report_desktop.py，一次导出两个版本 |
| 笔记本头像版和笔记本屏幕版 | agent_report_pc_editions.py，一次导出两个版本 |

两组电脑版本复用基础 OA 视频的音轨。修改音轨后先运行 agent_report_scene.py，再运行两个版本脚本。

## 修改界面素材

渲染直接读取已提交的 PNG 图层。需要调整图层中的文字或布局时，在对应的生成脚本里修改 HTML/CSS，再运行该脚本和对应的渲染脚本。图层生成使用 Windows 上的 Google Chrome，安装路径不同可修改脚本开头的 Chrome 路径。

| 图层目录 | 制作脚本 |
| --- | --- |
| layers | generate_ui_layers.py；局部更新见 update_phone_shell.py、update_screens.py、regen_titles.py、regen_updated_layers.py |
| layers_v2 | gen_video2_layers.py |
| layers_v3 | gen_video3_layers.py |
| layers_backfill | gen_backfill_layers.py |
| layers_week | gen_week_layers.py |

inputs 保存素材预处理使用的两张原图，assets 保存裁好的图标和头像。修改裁切时先运行 prep_assets.py，再运行 fix_assets.py。render_trip_note.py 和 render_trip_backfill.py 也保留了早期独立渲染版本，运行它们会覆盖对应的同名成片。
