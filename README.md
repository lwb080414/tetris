# 俄罗斯方块 Tetris

一个用 Python + tkinter 实现的经典俄罗斯方块游戏，**零第三方依赖**，可打包为 Windows 单文件 .exe。

![Tetris](https://img.shields.io/badge/python-3.14-blue) ![GUI](https://img.shields.io/badge/GUI-tkinter-green)

## 功能

- 标准 10×20 棋盘，7 种经典方块
- 左右移动 / 旋转（带踢墙）/ 软降 / 硬降
- 消行计分：1/2/3/4 行分别 100/300/500/800 分 × 等级
- 等级随消行提升，下落速度自动加快
- 下一块预览、暂停、重新开始
- 纯 tkinter 实现，无任何第三方库

## 操作

| 按键 | 功能 |
|------|------|
| ← → | 左右移动 |
| ↑   | 旋转 |
| ↓   | 软降 |
| 空格 | 硬降 |
| P   | 暂停 |
| R   | 重新开始 |

## 运行

需要 Python 3（自带 tkinter，无需安装任何依赖）：

```bash
python tetris.py
```

## 打包为 .exe

使用 PyInstaller：

```bash
pip install pyinstaller
python -m PyInstaller --onefile --windowed --name 俄罗斯方块 tetris.py
```

生成的单文件在 `dist/俄罗斯方块.exe`，双击即可运行，无需安装 Python。

## 文件结构

```
tetris/
├── tetris.py      # 游戏源码（核心逻辑 + tkinter 界面）
└── README.md      # 本说明
```
