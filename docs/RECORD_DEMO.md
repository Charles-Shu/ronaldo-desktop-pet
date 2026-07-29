# 🎥 录制演示 GIF 指南 (How to record a demo GIF)

一个好看的演示 GIF 放在 README 顶部，比静态图更能吸引人 star。下面给你
**三种方法**（从最简单到最专业），任选其一。

录制前的小准备：
- 先运行桌宠：`python pet.py`（或 `dist\RonaldoPet.exe`）。
- 右键 →「大小」调到「大 (0.8)」，动作看得更清楚。
- 找一块干净的桌面区域（或打开一个记事本窗口，好演示"站到窗口上"的效果）。
- 录 **8~15 秒** 就够：让他走一走、单击几次触发 SIUUU / 喝水、拖拽一下、
  等一个葡语台词气泡。GIF 不宜太长（文件会很大）。

---

## 方法一：ScreenToGif（Windows，免费，最简单，强烈推荐）

1. 下载安装 [ScreenToGif](https://www.screentogif.com/)（开源免费）。
2. 打开 → 点「录制器」。
3. 拖动录制框，框住桌宠活动的区域。
4. 点「录制」，操作桌宠 10 秒左右，点「停止」。
5. 在编辑器里可删掉多余帧、裁剪。
6. 「文件 → 另存为 → GIF」，建议：
   - 分辨率宽度 ≤ 800px
   - 帧率 15fps 左右
   - 目标文件 **< 10 MB**（GitHub README 里 GIF 越小加载越快）
7. 命名为 `demo.gif`，放进项目根目录。

---

## 方法二：系统自带 + 转换

1. **录屏**：
   - Windows 11：`Win + Alt + R`（Xbox Game Bar）录一段 MP4。
   - 或用 [OBS Studio](https://obsproject.com/)（免费）。
2. **转 GIF**：把 MP4 拖到在线工具 [ezgif.com/video-to-gif](https://ezgif.com/video-to-gif)，
   裁剪 + 压缩后下载。

---

## 方法三：命令行 ffmpeg（专业、可复现）

已装 [ffmpeg](https://ffmpeg.org/)。先用任意工具录一段 `demo.mp4`，再执行：

```bash
# 生成高质量调色板（颜色更准、文件更小）
ffmpeg -i demo.mp4 -vf "fps=15,scale=720:-1:flags=lanczos,palettegen" palette.png

# 用调色板转成 GIF
ffmpeg -i demo.mp4 -i palette.png -lavfi "fps=15,scale=720:-1:flags=lanczos [x]; [x][1:v] paletteuse" demo.gif
```

如果 GIF 还是太大，把 `fps=15` 降到 `12`、`scale=720` 降到 `600`。

---

## 放进 README

把 `demo.gif` 放到项目根目录后，在 README 顶部把这行：

```markdown
![Preview of all poses](preview.png)
```

改成（或在其上方加一行）：

```markdown
![Demo](demo.gif)
```

> 提示：`demo.gif`（真实动图演示）适合放最上面吸引眼球，`preview.png`
> （全部动作一览）放在功能介绍附近。两者可以并存。

---

## 建议的演示动线（10~12 秒脚本）

1. 桌宠向右走两步（展示走路） →
2. 单击一次 → SIUUU + "Siuuu!" 气泡 →
3. 等 1~2 秒出现葡语台词气泡（如 "Hala Madrid!"）→
4. 用鼠标把他拖到别处，松手看他下落 →
5. 右键弹出菜单快速划过（展示动作很多）→
6. 结束。

这样一条 GIF 就把"会动、会庆祝、会说话、能拖拽、动作丰富"全展示到了。
