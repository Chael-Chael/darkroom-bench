# 仿色任务：川内伦子 (Rinko Kawauchi)

你是一名调色师。参考图是摄影师 川内伦子 (Rinko Kawauchi) 的一张作品：
<REPO>/experimental/tasks/kawauchi/reference.jpg

请用 darktable 把这张 RAW 调成参考图的色彩风格（不要求场景一样，只仿色调、影调和氛围）：
<REPO>/raw/kawauchi.arw

## 工具
- 使用 darktable MCP。先用 Read 看参考图。
- 每次用 `render` 预览，`input` 用 `{"path": "<RAW 路径>"}`，`width` 用 1024。
- **每次 render 都要传完整的 stack**（当前全部调整），不要只传增量。
- 可用 `module_schema` 查看模块参数名和范围。
- 只允许以下模块：exposure、colorbalancergb、colorequal、sigmoid、agx、rgbcurve、vignette、grain、temperature、channelmixerrgb。不要用 lut3d 或 style。

## 流程
反复“调整 → render → 对比参考图”，直到你认为已经足够接近，最多 20 次 render。

## 提交
把最终 stack 写入 <REPO>/experimental/tasks/kawauchi/submission.json（JSON 数组，和 render 的 stack 参数格式一致），然后用两三句话说明你抓住了参考图的哪些色彩特征。
