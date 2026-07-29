<div align="center">

# ⚽ Ronaldo Desktop Pet · 罗纳尔多桌面宠物

A transparent, always-on-top **desktop pet of Cristiano Ronaldo** in a red
Manchester United kit. He walks along the bottom of your screen, strikes his
iconic poses (SIUUU, meditation, knee-slide, bicycle kick…), reacts to your
mouse, and even climbs onto your other windows.

一个透明、置顶的 **C 罗桌面宠物**（红色曼联球衣）。他会在屏幕底部走动、做各种
招牌动作（SIUUU、冥想、滑跪、倒钩……）、响应鼠标，还能站到你其他窗口的边缘上。

![Demo](demo.gif)
![Preview of all poses](preview.png)

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![PyQt5](https://img.shields.io/badge/GUI-PyQt5-41CD52)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)
[![Stars](https://img.shields.io/github/stars/Charles-Shu/ronaldo-desktop-pet?style=social)](https://github.com/Charles-Shu/ronaldo-desktop-pet/stargazers)

[English](#english) · [中文](#中文说明)

</div>

---

## 中文说明

### ✨ 功能特性

| 功能 | 说明 |
|---|---|
| 透明无边框窗口 | 逐像素透明、无标题栏、不占任务栏 |
| 总在最前 | 默认置顶，可在右键菜单开关 |
| 自主行走 | 在当前屏幕底部（**避开任务栏**）走动，以静态招牌姿势为主、动态为辅 |
| 丰富动作 | 站立 / 坐 / 走 / 跑 / SIUUU / 冥想 / 滑跪 / 倒钩 / 嘘 / 指天 / 喝水 / 擦汗 / 抱胸 / 叉腰 / 鼓掌 / 伸展 |
| 连贯步态 | 走路、跑步均为 **3 帧循环**（落地→过渡→落地），朝向正确不抖动 |
| 台词气泡 | 偶尔弹出葡语台词（见下表）；SIUUU 时喊 “Siuuu!” |
| 鼠标拖拽 | 按住左键拎起移动，松手后受重力下落 |
| 点击互动 | 单击随机触发：SIUUU / 喝水 / 擦汗 / 掉头 |
| 右键菜单 | 全部动作、大小、速度、置顶、退出 |
| 窗口障碍互动 | *(Windows)* 站到其他窗口顶边、被窗口侧边挡住会掉头、窗口移开会下落 |
| 可打包 EXE | 附一键打包脚本，生成独立可执行文件 |

### 🚀 快速开始

> 需先安装 [Python 3.9+](https://www.python.org/downloads/)（安装时勾选
> **Add python.exe to PATH**）。

**方式一：从源码运行**
```bash
git clone https://github.com/Charles-Shu/ronaldo-desktop-pet.git
cd ronaldo-desktop-pet
pip install -r requirements.txt
python pet.py
```
Windows 用户也可直接双击 `run.bat`（首次会自动建虚拟环境并装依赖）。

**方式二：打包成独立 EXE（Windows）**

双击 `BUILD.bat`，等待完成后在 `dist\RonaldoPet.exe` 找到程序。

> ⚠️ **重要**：项目请放在**纯英文路径**下（如 `D:\RonaldoPet`）。
> 含中文的路径会导致 PyInstaller + PyQt5 打包失败（`BUILD.bat` 会自动检测并提示）。

### 🎮 操作方式

| 操作 | 效果 |
|---|---|
| 左键单击 | 随机：SIUUU 庆祝 / 喝水 / 擦汗 / 掉头 |
| 左键拖动 | 拎起移动，松手下落 |
| 右键 | 打开菜单（动作 / 大小 / 速度 / 置顶 / 退出） |

设置（大小、速度、是否置顶）自动保存在
`C:\Users\<你>\.ronaldo_pet_config.json`。

### 💬 葡语台词对照

| 台词 | 中文意思 |
|---|---|
| Siuuu! | 招牌庆祝呐喊 |
| Vamos! | 我们上！/ 加油！ |
| Hala Madrid! | 皇马口号“前进马德里！” |
| Trabalho! | 努力！——他常挂嘴边的信条 |
| Foco e fe. | 专注与信念 |
| Obrigado! | 谢谢！ |
| O melhor! | 最棒的！ |
| Red Devils! | 曼联绰号“红魔” |
| Dedicacao total! | 全心投入！ |
| Historia! | 历史（我要创造历史）！ |

---

## English

### ✨ Features

- Transparent, frameless, **always-on-top** window (not shown in the taskbar).
- Autonomously **walks** along the bottom of the active screen (respects the
  taskbar), mostly **standing / striking iconic poses**, movement as accent.
- **17 actions**: idle, sit, walk, run, SIUUU, meditation, knee-slide, bicycle
  kick, "calm down", point-to-sky, drink, wipe sweat, arms-crossed, hands-on-
  hips, clap, stretch.
- Smooth **3-frame walk & run cycles** with correct left/right facing.
- Occasional **Portuguese speech bubbles** (see table above).
- **Left-click** → random reaction (SIUUU / drink / wipe / turn around).
- **Left-drag** → pick him up; he falls with gravity on release.
- **Right-click** → context menu (actions, size, speed, always-on-top, quit).
- Adjustable **size & speed**, persisted to a config file.
- *(Windows only)* Uses other visible windows as **obstacles**: stands on their
  top edges, is blocked by their sides, and falls when they move away.
- One-click **PyInstaller** packaging into a standalone `.exe`.

### 🚀 Quick Start

Requires [Python 3.9+](https://www.python.org/downloads/) (tick *Add python.exe
to PATH* on Windows).

```bash
git clone https://github.com/Charles-Shu/ronaldo-desktop-pet.git
cd ronaldo-desktop-pet
pip install -r requirements.txt
python pet.py
```

Build a standalone Windows executable by double-clicking `BUILD.bat`
(output: `dist/RonaldoPet.exe`). Keep the project in an **ASCII-only path**.

### 🗂️ Project Structure

```
ronaldo-desktop-pet/
├─ pet.py               # main application (all logic)
├─ assets/              # 21 transparent sprite PNGs
├─ icon.ico / icon.png  # app icon
├─ requirements.txt     # dependencies
├─ RonaldoPet.spec      # PyInstaller build config
├─ BUILD.bat            # one-click build -> dist/RonaldoPet.exe (Windows)
├─ run.bat              # one-click run from source (Windows)
├─ docs/                # release notes + how to record a demo GIF
├─ LICENSE              # MIT
└─ README.md
```

### 🤝 Contributing

Contributions are welcome! Feel free to open an issue or a pull request to add
new poses, phrases, or platform fixes. Please keep new sprites consistent with
the existing flat, faceless, red-Man-United style and the same canvas size.

### 📄 License

Source code is released under the [MIT License](LICENSE).

### ⚠️ Disclaimer

This is an **unofficial, non-commercial fan project** made for learning and
fun. "Cristiano Ronaldo", "Manchester United", "Real Madrid" and related
names, kits and logos belong to their respective owners and are used for
identification / fan purposes only. This project is **not affiliated with,
endorsed by, or sponsored by** any of them. If you are a rights holder with a
concern about any asset, please open an issue and it will be addressed
promptly. / 本项目为非官方、非商业的粉丝作品，仅供学习娱乐；相关名称与标志版权
归各自所有者，如有侵权请提 issue，会尽快处理。

<div align="center">

**SIUUUU!** ⚽ · If you like it, give it a ⭐ on GitHub!

</div>
