# Spatial Acoustics — 3D RIR 声源模拟

基于 [pyroomacoustics](https://github.com/LCAV/pyroomacoustics) 的三维房间脉冲响应（Room Impulse Response, RIR）模拟项目。在 3D 鞋盒房间中放置不同类型的声源，使用 4 通道正四面体麦克风阵列（参考 STARSS23 数据集）采集空间音频，用于空间声源定位与检测（SELD）研究。

> **AI 辅助声明**: 本项目在 [Claude Code](https://claude.ai/code) + DeepSeek-v4-pro 的协助下完成。所有代码、可视化、文档均由 AI 根据需求描述生成，人工进行审核与调整。

* * *

## 项目背景

本项目是空间声学学习的实践环节，旨在：

1. 掌握 pyroomacoustics 库的 RIR 模拟方法（图像源法 ISM）
2. 理解不同声源类型（语声、键盘、脚步）在三维空间中的声场特性
3. 生成可用于后续 Spatial Audio-CoT 标注的模拟空间音频数据
4. 参考 [STARSS23 数据集](https://dcase.community/challenge2023/task-sound-event-localization-and-detection-evaluated-in-real-spatial-sound-scenes) 的麦克风配置（4-Mic 阵列）

相关任务文件见 `tasks/` 目录。

* * *

## 技术方案

| 组件  | 说明  |
| --- | --- |
| RIR 模拟引擎 | pyroomacoustics v0.10.1，图像源法（ISM） |
| 房间模型 | 6m × 5m × 3m 鞋盒房间（ShoeBox） |
| ISM 反射阶数 | max_order = 5 |
| 目标 RT60 | ~0.3 s（通过 Sabine 公式反算吸声系数） |
| 采样率 | 16000 Hz |
| 音频时长 | 3 秒 |
| 声源最小间距 | ≥ 2m |
| 麦克风阵列 | 4-Mic 正四面体，间距 ~8.4 cm，位于房间中央 (3, 2.5, 1.5) |

### 声源类型

| 类型  | 标识  | 合成方式 |
| --- | --- | --- |
| 谈话声 | `speech` | 300–3400 Hz 带通滤波噪声 + 音节包络调制 |
| 键盘敲击声 | `keyboard` | 高频短脉冲串（~6 次/秒），指数衰减 |
| 脚步声 | `footsteps` | 低频脉冲（~1.5 Hz），模拟行走节奏 |

* * *

## 项目结构

    spatial-acoustics/
    ├── README.md                      # 本文件
    ├── .gitignore
    ├── acoustics-requirement.docx     # 需求文档
    ├── example.py                     # pyroomacoustics 官方 2D 示例
    ├── tasks/
    │   ├── week1.txt                  # 第一周任务说明
    │   └── week2.txt                  # 第二周任务说明
    └── demos/
        ├── README.md                  # Demo 详细说明（中文）
        ├── common.py                  # 公共模块：房间、信号生成、RIR、3D 可视化
        ├── run_all.py                 # 一键运行所有 10 个 Demo
        ├── demo1/                     # 1× 谈话声
        │   ├── simulate.py
        │   └── output/                # 生成的音频与图像（.gitignore 排除）
        ├── demo2/                     # 1× 键盘敲击声
        │   ├── simulate.py
        │   └── output/
        ├── demo3/                     # 1× 脚步声
        ├── demo4/                     # 2× 谈话声
        ├── demo5/                     # 2× 键盘敲击声
        ├── demo6/                     # 2× 脚步声
        ├── demo7/                     # 谈话声 + 键盘敲击声
        ├── demo8/                     # 谈话声 + 脚步声
        ├── demo9/                     # 键盘敲击声 + 脚步声
        └── demo10/                    # 谈话声 + 键盘敲击声 + 脚步声

* * *

## 10 个 Demo 一览

| Demo | 声源数 | 声源类型 | 声源间距 |
| --- | --- | --- | --- |
| 1   | 1   | 谈话声 | —   |
| 2   | 1   | 键盘敲击声 | —   |
| 3   | 1   | 脚步声 | —   |
| 4   | 2   | 谈话声 × 2（同种） | ~4.03m |
| 5   | 2   | 键盘敲击声 × 2（同种） | ~3.95m |
| 6   | 2   | 脚步声 × 2（同种） | ~4.00m |
| 7   | 2   | 谈话声 + 键盘敲击声（非同种） | ~4.03m |
| 8   | 2   | 谈话声 + 脚步声（非同种） | ~3.92m |
| 9   | 2   | 键盘敲击声 + 脚步声（非同种） | ~4.25m |
| 10  | 3   | 谈话声 + 键盘敲击声 + 脚步声 | 3.00m / 3.35m / 3.35m |

* * *

## 快速开始

### 环境要求

    pip install pyroomacoustics numpy scipy matplotlib pillow

### 运行单个 Demo

    cd demos/demo1
    python simulate.py

### 运行全部 Demo

    cd demos
    python run_all.py

* * *

## 输出说明

每个 Demo 运行后在 `output/` 目录生成：

### 音频文件

| 文件  | 格式  | 说明  |
| --- | --- | --- |
| `*_mic1~4.wav` | mono, 16kHz | 4 个独立麦克风通道 |
| `*_stereo.wav` | stereo, 16kHz | 立体声混音（mic1+2 → L, mic3+4 → R） |
| `*_4ch.wav` | 4ch interleaved | 4 通道空间音频 |

### 可视化文件

| 文件  | 说明  |
| --- | --- |
| `*_3d_scene.png` | 3D 场景图：房间线框 + 4-Mic 阵列 + 声源位置（红/蓝/绿区分类型）+ 直达路径射线 + 图例与信息面板 |
| `*_rirs.png` | RIR 脉冲响应图：每个声源到每个麦克风的 RIR 波形矩阵（前 80ms） |

### 元数据

| 文件  | 说明  |
| --- | --- |
| `*_metadata.json` | 声源类型、位置坐标、间距、房间参数等结构化元数据 |

### 可视化颜色映射

* 🔴 **红色** — 谈话声 (speech)
* 🔵 **蓝色** — 键盘敲击声 (keyboard)
* 🟢 **绿色** — 脚步声 (footsteps)
* ⬛ **黑色 ✕** — 麦克风 (Mic1–Mic4)

* * *

## 参考资源

* [pyroomacoustics (LCAV/EPFL)](https://github.com/LCAV/pyroomacoustics)
* [STARSS23 — DCASE 2023 Challenge](https://dcase.community/challenge2023/task-sound-event-localization-and-detection-evaluated-in-real-spatial-sound-scenes)
* [Spatial Audio LLM (arXiv:2402.01591)](https://arxiv.org/abs/2402.01591)
* [空间音频综述 (arXiv:2508.10924)](https://arxiv.org/html/2508.10924v1)

* * *

## AI 辅助开发记录

本项目在 AI 辅助下完成开发：

* **AI 工具**: Claude Code (Anthropic)
* **底层模型**: DeepSeek-v4-pro
* **开发日期**: 2026-05-19
