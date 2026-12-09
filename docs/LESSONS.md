# LESSONS

## 2026-12-07 第一轮试跑（Claude Code 无头，3 个摄影师风格）

- **agent 收手太早**：上限 20 次 render，实际只用了 4–8 次，每题 30–50 秒就提交了。题目里只写“直到你认为足够接近”太宽松。
- **预览和提交可能不一致**：川内伦子那题，agent 预览时开了 `disable_tone_mappers: true`，但 submission.json 只存了 stack。提交格式必须包含所有渲染选项，验证器要用同样的选项重新渲染。记录代理已改为把这些选项写进 `options` 字段。
- **分区 ΔE 不能代表“像不像”**：Liam Wong 的结果（ΔE 18.9）看起来比川内伦子的（ΔE 15.3）更接近参考。跨场景的风格题，评分不能只靠这个数，要人眼看或者 2AFC 盲测。
- **场景要能承载风格**：Todd Hido 的核心是“窗里透出的灯光”，原片没有亮窗，agent 自己也说做不出来。选原片时要先确认风格的关键元素在原片里有。
- **Google 图片抓取**：缩略图点开后，预览面板里的原图 URL 要等 2–8 秒才出现，需要轮询；直接用 curl 抓 Artsy 返回 403，用 Bing 抓的结果是垃圾。
- **端口**：8765 被别的程序占用，回放服务用 8931。
- **darktable-mcp 配置目录是独占锁**：同一个配置目录只能有一个 MCP 进程，多个 agent 必须串行跑，或者各用各的配置目录。

## 2026-12-07 Building the repository

- **darktable versions differ in parameter layout**: in the 5.7 nightly, sigmoid is v4 and agx is v8. In the 5.6.2 release they are v3 and v7, with fewer fields at the end. `modules.json` must come from the release the images pin, so `dump_modules.py` checks the dump against that tag's source code.
- **Only stable releases can be pinned**: the nightly AppImage is replaced every day. The task images use the 5.6.2 AppImage with a SHA-256 check.
- **Image-dependent defaults**: the defaults of temperature and channelmixerrgb depend on the camera and the image, and rgbcurve holds point arrays. pack.py cannot rebuild them, so those modules are not allowed.
- **Terminal-Bench agents only have a terminal**: the darktable MCP was used only in the pilot. Tasks use `render.py` + `darktable-cli`.
- **Separate verifier**: tests/Dockerfile must COPY into /tests and `mkdir -p` every artifact's parent directory (lint rule separate-verifier). The verifier needs its own copy of the RAWs; `scripts/sync.py` makes it.
- **Bash heredoc**: in an unquoted heredoc, a backslash at the end of a line joins the lines. This broke the Dockerfile line continuations; use a quoted heredoc or an editor.

## 2026-12-07 Building the task images

- **The AppImage is not self-contained**: on `python:3.12-slim-bookworm`, darktable-cli failed with `libX11.so.6: not found`. The AppImage expects X11, xcb, wayland, fontconfig/freetype/harfbuzz/fribidi, drm/gbm, asound, expat and libusb from the host. Both Dockerfiles install them with apt, unpinned (lint rule apt-pinning). To find every missing library at once, run `ldd` over every `.so` under `/opt/darktable/usr` with darktable's `LD_LIBRARY_PATH` and grep `not found`.
- **`--version` proves little**: it does not load the pipeline. Check a real render; on CPU, two renders of the same look were byte-identical.
- **Docker Desktop auto-update kills builds**: an update quit the engine mid-build (`failed to receive status: rpc error ... EOF`). Look for `POST /app/quit` in `%LOCALAPPDATA%\Docker\log\host\com.docker.backend.exe.log`. Turn off automatic updates before long builds or calibration runs.

## 2026-12-09 Look-transfer fixtures and calibration

- **Screen candidate RAWs with per-module ablation**: a dim monochrome scene (e.g. indoor beige shelf) can leave `colorequal` and `vignette` below the grading threshold, letting partial recipes pass. Verify that every core module in `gt_look.json` produces clear ΔE00 separation on both A and B, and that an A-only overfit fails on B.
- **PR changelog lint rule**: changing task files triggers `terminal-bench/task-changelog`, which requires a PR link and bumped `X.Y.Z` version under `## Change Log` in the task README.
