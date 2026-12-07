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
- **Only stable releases can be pinned as AppImages**: the nightly AppImage is replaced every day. (Superseded on 2026-12-07: the images now build a fixed master commit from source; see below.)
- **Image-dependent defaults**: the defaults of temperature and channelmixerrgb depend on the camera and the image, and rgbcurve holds point arrays. pack.py cannot rebuild them, so those modules are not allowed.
- **Terminal-Bench agents only have a terminal**: the darktable MCP was used only in the pilot. Tasks use `render.py` + `darktable-cli`.
- **Separate verifier**: tests/Dockerfile must COPY into /tests and `mkdir -p` every artifact's parent directory (lint rule separate-verifier). The verifier needs its own copy of the RAWs; `scripts/sync.py` makes it.
- **Bash heredoc**: in an unquoted heredoc, a backslash at the end of a line joins the lines. This broke the Dockerfile line continuations; use a quoted heredoc or an editor.

## 2026-12-07 Building the task images

- **The AppImage is not self-contained**: on `python:3.12-slim-bookworm`, darktable-cli failed with `libX11.so.6: not found`. The AppImage expects X11, xcb, wayland, fontconfig/freetype/harfbuzz/fribidi, drm/gbm, asound, expat and libusb from the host. Both Dockerfiles install them with apt, unpinned (lint rule apt-pinning). To find every missing library at once, run `ldd` over every `.so` under `/opt/darktable/usr` with darktable's `LD_LIBRARY_PATH` and grep `not found`.
- **`--version` proves little**: it does not load the pipeline. Check a real render; on CPU, two renders of the same look were byte-identical.
- **Docker Desktop auto-update kills builds**: an update quit the engine mid-build (`failed to receive status: rpc error ... EOF`). Look for `POST /app/quit` in `%LOCALAPPDATA%\Docker\log\host\com.docker.backend.exe.log`. Turn off automatic updates before long builds or calibration runs.

## 2026-12-07 Film-emulation ground truth (spektrafilm experiment)

- **No darktable release has spektrafilm yet**: the module is only in master/nightly (absent from release-5.6.2). The first experiment used the standalone Python package (`spektrafilm` v0.3.3, Python ~3.13) on a linear export from 5.6.2. That breaks docs/task-guidelines.md (ground truth must come from the task's own `render.py`), so the images now build darktable from source, which includes the module.
- **Linear input**: export with a disabled sigmoid entry in the XMP, `--icc-type LIN_REC2020` and `plugins/imageio/format/tiff/bpp=32`; pass `io.input_color_space = "ITU-R BT.2020"`. Highlights go above 1.0 (p99 ≈ 1.6), so do not clip before spektrafilm.
- **Scene-dependent and random parts**: the defaults turn on `camera.auto_exposure` (depends on the image), grain and halation. Set `auto_exposure = False` and `debug.deactivate_spatial_effects` / `deactivate_stochastic_effects = True`; the output is then byte-identical across runs and containers, and runs with `--network none` (profiles ship inside the package).
- **Install**: install the core dependencies by hand and the package with `--no-deps`; the default dependencies pull PySide6 and napari for the GUI.
- **Small margins**: mean ΔE00 between darktable's default render and Portra 400 is only 2.8–5.5 on the pilot RAWs, and Portra 400 vs Gold 200 is under 2. Pick stocks far from the default (Ektar ≈ 6–9.5) or the gap between nop and oracle is too small to set a threshold.
- **Licenses**: spektrafilm code is GPL-3.0, profiles are CC BY-SA 4.0; rendered photos belong to the user, but shipping a LUT made from a profile is a CC BY-SA derivative.
- **apt over plain HTTP is throttled by the local proxy** (~20 KB/s vs ~1 MB/s for HTTPS): a darktable build stalled 30+ minutes in `apt-get install`. Switch `/etc/apt/sources.list.d/debian.sources` to `https://deb.debian.org` before `apt-get update`.
- **Background shell commands default to a short timeout**: a 10-minute limit killed the first build. Give long Docker builds an explicit 2-hour timeout.

## 2026-12-07 darktable from source (fixed master commit)

- **Pin a commit, not a nightly**: both task Dockerfiles build `DARKTABLE_COMMIT` (5.7.0+2556, `e577330ea3`) in a `darktable` stage. The stages are identical, so Docker builds it once; a cold build is ~4.5 min on 32 cores (compile ~90 s). The AppImage notes above no longer apply to the task images.
- **Skip `src/tests/integration`**: `git submodule update --recursive` pulls darktable's large test-image repo and failed with a TLS error. Name the needed submodules: rawspeed, OpenCL, whereami, LibRaw.
- **`BINARY_PACKAGE_BUILD=ON`**: otherwise darktable compiles with `-march=native` and the binary depends on the build host's CPU.
- **Runtime libraries**: the final stage installs 20 unpinned runtime packages; found by running `ldd` over `/opt/darktable/bin/*` and every plugin `.so` in a clean base image, then `dpkg -S` in the build stage.
- **PNG bytes differ between renders, pixels do not**: darktable embeds EXIF/XMP with timestamps. Compare decoded pixels, not file hashes.
- **`darktable-mcp` comes with the build** (`USE_MCP` defaults to ON): use it for `dump_modules.py --tag <commit>` and for the `test_pack.py` blobs. With the build and modules.json from the same commit, sigmoid's last field no longer has to be cut off.
- **Check the lint really ran**: `harbor lint` prints nothing on success. Inject a known violation (a pinned apt package) once to confirm the dataset rules load; run it on the real path, a copy under /tmp fails with ValueError.
- **spektrafilm without its data pack does nothing, silently**: the module loads, runs and returns the image unchanged (identical pixels to the default render, exit code 0). The verifier image installs pack 0.3.3 from `darktable-org/darktable-spektrafilm` at a fixed commit into `$XDG_DATA_HOME/darktable/spektrafilm` (the hand-install folder, which is used without any network lookup), checking every file against the pinned `manifest.json`. After any change, confirm a spektrafilm render differs from the default render under `--network none`.
- **spektrafilm sits after sigmoid in the pipe**: with darktable's default workflow, sigmoid stays on and the film simulation tone-maps already tone-mapped data (much darker). A ground-truth look must disable sigmoid.
- **spektrafilm renders are repeatable**: with default params (grain on), two renders in separate containers had identical pixels.
