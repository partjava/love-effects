# 💖 表白特效合集

一个多语言、多平台的表白/节日特效项目集合，包含 Python、C++、Java、Web 前端等多种实现。

> ✍️ **原创部分**：`mediapipe_studio.py`、`warm_tips.py`、C++ 元旦烟花、Java 烟花特效
> 📦 **收集部分**：`python/` 目录下大部分脚本、`web/` 目录下前端项目（来源网络，仅供学习）

---

## 📁 项目结构

```
example/
├── python/                 # Python 特效脚本（25+ 个）
├── web/                    # Web 前端特效（12 个）
├── c++/                    # C++ 控制台烟花特效
├── java/                   # Java GUI 烟花特效
├── 圣诞树/                 # HTML 圣诞树动画
├── models/                 # MediaPipe AI 模型文件
├── mediapipe_studio.py     # AI 视觉特效工具（主程序）
└── warm_tips.py            # 温馨提示弹窗
```

---

## 🚀 快速开始

### 环境要求

- **Python 3.8+**
- **pip** 包管理器

### 安装依赖

```bash
pip install mediapipe opencv-python numpy
```

如需 Panda3D 效果（可选）：
```bash
pip install panda3d
```

### 启动主程序

```bash
python mediapipe_studio.py
```

启动后弹出菜单选择模式，按 **ESC** 返回菜单。

---

## 🎬 mediapipe_studio.py — AI 视觉特效

基于 MediaPipe + OpenCV 的实时视觉特效工具，支持 5 种模式：

| 模式 | 说明 | 效果 |
|------|------|------|
| **像素化人像** | 人像分割 + 像素化处理 | 人物区域马赛克，背景深色 |
| **人体骨骼 + 点云** | 人体关键点检测 + 随机点云 | 绿色骨骼连线 + 黄色点云 |
| **面部特征点（对比）** | 面部 468 个特征点 | 左右对比：原图 vs 特征点图 |
| **面部特征点（黑底）** | 面部特征点 | 黑色背景上的特征点 |
| **静态图片四宫格** | 选择本地图片生成效果对比 | 原图 / 抠图 / 像素化 / 黑白 |

### 命令行参数

```bash
# 直接指定模式（跳过菜单）
python mediapipe_studio.py --mode body
python mediapipe_studio.py --mode face_compare

# 指定摄像头
python mediapipe_studio.py --mode body --camera 1

# 使用视频文件
python mediapipe_studio.py --mode pixelation --video test.mp4

# 指定分辨率
python mediapipe_studio.py --mode body --width 1280 --height 720
```

### 模型文件

程序需要 3 个 MediaPipe 模型文件，放在 `models/` 目录下：

```
models/
├── pose_landmarker.task      # 人体骨骼（~30MB）
├── face_landmarker.task      # 面部特征点（~3.7MB）
└── selfie_segmenter.tflite   # 人像分割（~250KB）
```

首次运行会自动从 Google 下载，也可手动下载放到 `models/` 目录。

---

## 🐍 python/ — Python 特效脚本

| 文件 | 说明 | 依赖 |
|------|------|------|
| `爱心弹窗.py` | tkinter 弹窗显示爱心 | tkinter |
| `爱心代码.py` | 控制台输出心形字符画 | 无 |
| `爱心泡泡.py` | 爱心泡泡动画 | turtle |
| `彩色爱心.py` | 彩色心形图案 | turtle |
| `红色爱心.py` | 红色心形绘制 | turtle |
| `画爱心.py` | 画笔绘制爱心 | turtle |
| `粒子爱心.py` | 粒子效果爱心 | pygame |
| `python爱心.py` | 终端心形输出 | 无 |
| `可改love.py` | 可自定义文字的爱心 | turtle |
| `小人爱心.py` | 小人发射爱心动画 | turtle |
| `终端爱心.py` | 终端彩色爱心 | 无 |
| `射心.py` | 发射爱心效果 | turtle |
| `发射爱心.py` | 爱心发射动画 | turtle |
| `动感光波.py` | 动感光波动画 | turtle |
| `多线条.py` | 多线条心形图案 | turtle |
| `升级版.py` | 升级版爱心效果 | turtle |
| `草莓熊.py` | 草莓熊图案 | turtle |
| `Hello kitty.py` | Hello Kitty 图案 | turtle |
| `生日快乐.py` | 生日快乐动画 | turtle |
| `屏幕弹窗.py` | 屏幕弹窗效果 | tkinter |
| `python元旦祝福.py` | 元旦祝福特效 | turtle |
| `love.py` | 爱心动画 | turtle |
| `main.py` | 爱心主程序 | turtle |
| `a.py` | 爱心辅助脚本 | 无 |
| `pyhton会动的爱心代码.py` | 动态爱心 | turtle |

### 运行方式

```bash
cd python
python 爱心弹窗.py
python 粒子爱心.py
```

---

## 🌐 web/ — Web 前端特效

| 文件 | 说明 | 技术 |
|------|------|------|
| `2025.html` | 2025 新年快乐烟花 | HTML5 Canvas |
| `3d照片墙/` | 3D 照片墙旋转展示 | CSS3 3D |
| `heart-flutter.html` | 爱心飘零效果 | HTML5 Canvas |
| `代码爱心.html` | 代码表达爱 + 粒子爱心 | HTML5 Canvas |
| `代码雨.html` | 黑客帝国代码雨 | HTML5 Canvas |
| `播报.html` | 2025 计协招新播报 | HTML5 Canvas |
| `星空.html` | 旋转星空效果 | HTML5 Canvas |
| `爱心.html` | 爱心拖尾效果 | HTML5 Canvas |
| `爱心流星雨.html` | 爱心流星雨效果 | HTML5 Canvas |
| `爱心红.html` | 跳动爱心 + 打字效果 | HTML5 + CSS3 |
| `粒子风暴.html` | 3D 粒子风暴 | HTML5 Canvas |
| `花瓣雨.html` | 花瓣雨效果 | HTML5 Canvas |

### 运行方式

直接用浏览器打开对应的 HTML 文件即可。

---

## ☕ java/ — Java 烟花特效

基于 Swing/AWT 的元旦烟花动画，窗口 1600×1200，支持：
- 10000 个烟花粒子同时存在
- 物理模拟：抛物线 + 重力下坠
- 6 种随机颜色
- 屏幕中央显示 "2025元旦快乐!!!"

```bash
cd java
javac -d out src/com/java622p/wenzhi/*.java src/Main.java
java -cp out com.java622p.wenzhi.MissileDemo
```

---

## 💻 c++/ — C++ 控制台烟花

Windows 控制台烟花特效，支持：
- 元旦倒计时（天/时/分/秒）
- "元旦快乐" 字符矩阵烟花
- 全屏彩色粒子绽放
- 5 秒后自动清除

需要 MSVC 编译器，Visual Studio 打开 `c++.sln` 直接编译运行。

---

## 🎄 圣诞树/

HTML 圣诞树动画，直接浏览器打开 `tree.html` 或 `treepro.html`。

---

## 📝 warm_tips.py — 温馨提示

300 个随机位置的温馨提示弹窗，带 ESC 一键关闭功能。

```bash
python warm_tips.py
# 按 ESC 关闭全部
```

---

## ⚠️ 注意事项

1. **摄像头权限**：部分模式需要摄像头，确保有可用摄像头且已授权
2. **模型文件**：首次运行 mediapipe_studio.py 会自动下载模型（约 34MB）
3. **Panda3D 兼容性**：如遇 OpenGL 报错，程序会自动回退到 OpenCV 模式
4. **Python 版本**：建议 Python 3.8+，mediapipe 0.10.35+
5. **Windows 系统**：C++ 版本仅支持 Windows（使用了 Windows API）

---

## 🔒 安全声明

1. **无外部链接**：所有代码均为本地运行，不包含任何外部网络请求或 API 调用
2. **无恶意代码**：项目中不存在病毒、木马、后门等恶意程序
3. **无数据收集**：程序不会收集、存储或传输任何用户数据
4. **无广告植入**：所有文件已清除广告代码和无关链接
5. **学习用途**：本项目仅供学习交流，请勿用于商业用途

---

## 📄 License

- 原创部分（`mediapipe_studio.py`、`warm_tips.py`、C++、Java）：MIT License
- 收集部分（`python/`、`web/`）：版权归原作者所有，仅用于学习交流
