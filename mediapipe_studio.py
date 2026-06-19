import cv2
import numpy as np
import threading
import time
import sys
import os
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
from collections import deque

try:
    from direct.showbase.ShowBase import ShowBase
    from panda3d.core import (
        Texture, CardMaker, TransparencyAttrib,
        TextureStage, AmbientLight, DirectionalLight, LPoint3,
        AntialiasAttrib, WindowProperties, TextNode
    )
    PANDAD3_AVAILABLE = True
except Exception:
    PANDAD3_AVAILABLE = False

# -------- 模型路径 --------
MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models')
POSE_MODEL = os.path.join(MODELS_DIR, 'pose_landmarker.task')
FACE_MODEL = os.path.join(MODELS_DIR, 'face_landmarker.task')
SEGMENT_MODEL = os.path.join(MODELS_DIR, 'selfie_segmenter.tflite')


def _check_models():
    """检查模型文件是否存在。"""
    missing = []
    for name, path in [('pose', POSE_MODEL), ('face', FACE_MODEL), ('segment', SEGMENT_MODEL)]:
        if not os.path.exists(path):
            missing.append(name)
    if missing:
        print(f'Error: 缺少模型文件: {", ".join(missing)}')
        print(f'请将模型文件放到 {MODELS_DIR}/ 目录下。')
        return False
    return True


def _open_capture(source, width=640, height=480):
    """打开摄像头或视频文件，返回 VideoCapture 对象。"""
    if isinstance(source, str):
        cap = cv2.VideoCapture(source)
    else:
        cap = cv2.VideoCapture(int(source))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    if not cap.isOpened():
        print('Error: 无法打开视频源。')
        return None
    return cap


def _create_pose_landmarker():
    base_options = mp_python.BaseOptions(model_asset_path=POSE_MODEL)
    options = vision.PoseLandmarkerOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.VIDEO,
        num_poses=1,
        min_pose_detection_confidence=0.5,
        min_pose_presence_confidence=0.5,
        min_tracking_confidence=0.5,
        output_segmentation_masks=False,
    )
    return vision.PoseLandmarker.create_from_options(options)


def _create_face_landmarker():
    base_options = mp_python.BaseOptions(model_asset_path=FACE_MODEL)
    options = vision.FaceLandmarkerOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.VIDEO,
        num_faces=1,
        min_face_detection_confidence=0.5,
        min_tracking_confidence=0.5,
        output_face_blendshapes=False,
    )
    return vision.FaceLandmarker.create_from_options(options)


def _create_segmenter():
    base_options = mp_python.BaseOptions(model_asset_path=SEGMENT_MODEL)
    options = vision.ImageSegmenterOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.VIDEO,
    )
    return vision.ImageSegmenter.create_from_options(options)


# -------- 骨骼连线常量 --------
POSE_CONNECTIONS = [
    (11, 12), (11, 13), (13, 15), (12, 14), (14, 16),
    (11, 23), (12, 24), (23, 24), (23, 25), (24, 26),
    (25, 27), (26, 28), (27, 29), (28, 30), (29, 31), (30, 32),
]


def run_body_dot_skeleton(source=0, width=640, height=480):
    if not _check_models():
        return

    cap = _open_capture(source, width, height)
    if cap is None:
        return

    output = np.zeros((height, width, 3), dtype=np.uint8)

    try:
        pose_landmarker = _create_pose_landmarker()
        segmenter = _create_segmenter()
        frame_idx = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            timestamp_ms = int(cap.get(cv2.CAP_PROP_POS_MSEC))

            pose_result = pose_landmarker.detect_for_video(mp_image, timestamp_ms)
            seg_result = segmenter.segment_for_video(mp_image, timestamp_ms)

            output[:] = 0

            # 人像分割 → 点云
            if seg_result.confidence_masks:
                mask = np.squeeze(seg_result.confidence_masks[0].numpy_view())
                binary = (mask > 0.5).astype(np.uint8)
                ys, xs = np.where(binary == 1)
                if len(xs) > 0:
                    count = min(3000, len(xs))
                    idx = np.random.choice(len(xs), size=count, replace=False)
                    for i in idx:
                        cv2.circle(output, (int(xs[i]), int(ys[i])), 1, (0, 255, 255), -1)

            # 骨骼绘制
            if pose_result.pose_landmarks:
                h, w = frame.shape[:2]
                for landmarks in pose_result.pose_landmarks:
                    pts = [(int(lm.x * w), int(lm.y * h)) for lm in landmarks]
                    # 连线
                    for a, b in POSE_CONNECTIONS:
                        if a < len(pts) and b < len(pts):
                            cv2.line(output, pts[a], pts[b], (255, 0, 0), 2)
                    # 关键点
                    for pt in pts:
                        cv2.circle(output, pt, 3, (0, 255, 0), -1)

            _draw_hint(output)
            cv2.imshow('Dot Mesh + Skeleton', output)
            frame_idx += 1
            if cv2.waitKey(1) & 0xFF == 27:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


def run_face_landmarks(mode: str = 'compare', source=0, width=640, height=480):
    if not _check_models():
        return

    cap = _open_capture(source, width, height)
    if cap is None:
        return

    output = np.zeros((height, width, 3), dtype=np.uint8)

    try:
        face_landmarker = _create_face_landmarker()

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            timestamp_ms = int(cap.get(cv2.CAP_PROP_POS_MSEC))

            result = face_landmarker.detect_for_video(mp_image, timestamp_ms)

            output[:] = 0

            if result.face_landmarks:
                h, w = frame.shape[:2]
                for face in result.face_landmarks:
                    for lm in face:
                        x, y = int(lm.x * w), int(lm.y * h)
                        cv2.circle(output, (x, y), 1, (0, 255, 255), -1)

            if mode == 'compare':
                combined = np.hstack((frame, output))
                cv2.putText(combined, 'Original', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(combined, 'Face Landmarks', (frame.shape[1] + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
                _draw_hint(combined)
                cv2.imshow('FaceMesh Compare', combined)
            else:
                _draw_hint(output)
                cv2.imshow('FaceMesh Points', output)

            if cv2.waitKey(1) & 0xFF == 27:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if PANDAD3_AVAILABLE:
    # -------- Panda3D live segmentation pixelation demo --------
    class LivePixelationApp(ShowBase):
        def __init__(self, source=0, width=640, height=480):
            super().__init__()
            self.frame_queue = deque(maxlen=1)
            self.stop_event = threading.Event()
            self.texture = None
            self._source = source
            self._width = width
            self._height = height
            self._setup_scene()
            self.video_thread = threading.Thread(target=self._video_capture_thread, daemon=False)
            self.video_thread.start()
            self.taskMgr.add(self._update_texture_task, 'update_texture_task')
            self.accept('escape', self.safe_quit)

        def _setup_scene(self):
            self.setBackgroundColor(0.1, 0.1, 0.1, 1)
            self.cam.setPos(0, -5, 0)
            self.cam.lookAt(0, 0, 0)
            self.camLens.setFov(60)

            cm = CardMaker('main_card')
            cm.setFrame(-2.0, 2.0, -1.5, 1.5)
            card = self.render.attachNewNode(cm.generate())
            card.setTwoSided(True)

            self.texture = Texture('LiveTexture')
            self.texture.setup2dTexture(640, 480, Texture.T_unsigned_byte, Texture.F_rgba)
            stage = TextureStage('MainStage')
            card.setTexture(stage, self.texture)
            card.setTransparency(TransparencyAttrib.MAlpha)

        def _video_capture_thread(self):
            if not _check_models():
                self.stop_event.set()
                return

            # 等待 Panda3D 窗口完全就绪，避免 OpenGL 和 mediapipe 冲突
            time.sleep(2)

            cap = _open_capture(self._source, self._width, self._height)
            if cap is None:
                self.stop_event.set()
                return

            w, h = self._width, self._height
            dilate_kernel = np.ones((3, 3), np.uint8)
            bg_rgb = np.full((h, w, 3), (25, 25, 25), dtype=np.uint8)

            try:
                segmenter = _create_segmenter()
                frame_idx = 0

                while not self.stop_event.is_set():
                    ret, frame = cap.read()
                    if not ret:
                        break

                    frame = cv2.flip(frame, 1)
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
                    timestamp_ms = int(cap.get(cv2.CAP_PROP_POS_MSEC))

                    seg_result = segmenter.segment_for_video(mp_image, timestamp_ms)

                    if seg_result.confidence_masks:
                        mask = np.squeeze(seg_result.confidence_masks[0].numpy_view())
                        alpha_mask = (mask > 0.7).astype(np.uint8) * 255
                        alpha_mask = cv2.dilate(alpha_mask, dilate_kernel, iterations=1)
                    else:
                        alpha_mask = np.zeros((h, w), dtype=np.uint8)

                    scale = 0.25
                    small = (max(1, int(w * scale)), max(1, int(h * scale)))
                    shrunk_rgb = cv2.resize(rgb_frame, small, interpolation=cv2.INTER_LINEAR)
                    shrunk_mask = cv2.resize(alpha_mask, small, interpolation=cv2.INTER_LINEAR)
                    pixelated_rgb = cv2.resize(shrunk_rgb, (w, h), interpolation=cv2.INTER_NEAREST)
                    pixelated_mask = cv2.resize(shrunk_mask, (w, h), interpolation=cv2.INTER_NEAREST)

                    final_rgb = bg_rgb.copy()
                    final_rgb[pixelated_mask > 100] = pixelated_rgb[pixelated_mask > 100]
                    final_rgba = np.dstack((final_rgb, pixelated_mask))

                    if self.frame_queue:
                        self.frame_queue[0] = final_rgba
                    else:
                        self.frame_queue.append(final_rgba)

                    frame_idx += 1
                    if cv2.waitKey(1) & 0xFF == 27:
                        self.stop_event.set()
                        break
            finally:
                cap.release()
                cv2.destroyAllWindows()

        def _update_texture_task(self, task):
            if self.frame_queue and not self.stop_event.is_set():
                rgba_frame = self.frame_queue[0]
                self.texture.setRamImage(rgba_frame.tobytes(), Texture.F_rgba)
            return task.cont

        def safe_quit(self):
            self.stop_event.set()
            if self.video_thread.is_alive():
                self.video_thread.join(timeout=2.0)
            sys.exit(0)

    # -------- Panda3D static image effect demo --------
    class ImageEffectsApp(ShowBase):
        def __init__(self, frames):
            super().__init__()
            self.frames = frames
            self.textures = {}
            self._setup_scene()
            self.accept('escape', sys.exit)

        def _setup_scene(self):
            props = WindowProperties()
            props.setTitle('MediaPipe 图像效果对比')
            props.setSize(1280, 720)
            self.win.requestProperties(props)
            self.render.setAntialias(AntialiasAttrib.MAuto)
            self.setBackgroundColor(0.2, 0.2, 0.2, 1)

            titles = ['原始图像', '抠图效果', '像素化效果', '黑白化效果']
            positions = [(-4.0, 0, 1.5), (4.0, 0, 1.5), (-4.0, 0, -1.5), (4.0, 0, -1.5)]

            for i, title in enumerate(titles):
                cm = CardMaker(f'card_{i}')
                cm.setFrame(-2.5, 2.5, -2, 2)
                card = self.render.attachNewNode(cm.generate())
                card.setPos(positions[i])
                tex = Texture(f'tex_{i}')
                tex.setup2dTexture(640, 480, Texture.T_unsigned_byte, Texture.F_rgba)
                card.setTexture(tex)
                card.setTransparency(TransparencyAttrib.MAlpha)
                self.textures[title] = tex
                self._set_texture(title, self.frames[i])

                text = TextNode(f'text_{i}')
                text.setText(title)
                text.setShadow(0.1, 0.1)
                text.setAlign(TextNode.ACenter)
                text_np = card.attachNewNode(text)
                text_np.setPos(0, 0, 2.2)
                text_np.setScale(0.5)
                text_np.setBillboardPointEye()

            ambient = AmbientLight('ambient_light')
            ambient.setColor((0.6, 0.6, 0.6, 1))
            self.render.setLight(self.render.attachNewNode(ambient))

            directional = DirectionalLight('directional_light')
            directional.setColor((0.4, 0.4, 0.4, 1))
            directional.setDirection(LPoint3(-1, -1, -1))
            self.render.setLight(self.render.attachNewNode(directional))

            self.disableMouse()
            self.cam.setPos(0, -10, 3)
            self.cam.lookAt(0, 0, 0)

        def _set_texture(self, title, frame):
            self.textures[title].setRamImage(frame.tobytes())


def build_image_frames(image_path: str):
    if not _check_models():
        raise FileNotFoundError('缺少模型文件')

    frame = cv2.imread(image_path)
    if frame is None:
        raise FileNotFoundError(f'无法读取图片: {image_path}')

    width, height = 640, 480
    frame = cv2.resize(frame, (width, height))
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    segmenter = _create_segmenter()
    seg_result = segmenter.segment(mp_image)
    if seg_result.confidence_masks:
        mask = np.squeeze(seg_result.confidence_masks[0].numpy_view())
        alpha_mask = (mask > 0.5).astype(np.uint8) * 255
    else:
        alpha_mask = np.zeros((height, width), dtype=np.uint8)

    original_rgba = cv2.cvtColor(frame, cv2.COLOR_BGR2BGRA)
    transparent_frame = np.dstack((frame, alpha_mask))

    small = (max(1, int(width * 0.1)), max(1, int(height * 0.1)))
    shrunk_rgb = cv2.resize(rgb_frame, small, interpolation=cv2.INTER_LINEAR)
    pixelated_rgb = cv2.resize(shrunk_rgb, (width, height), interpolation=cv2.INTER_NEAREST)
    pixelated_frame = cv2.cvtColor(pixelated_rgb, cv2.COLOR_RGB2BGRA)
    pixelated_frame[:, :, 3] = alpha_mask

    gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    bw_frame = cv2.cvtColor(gray_frame, cv2.COLOR_GRAY2BGRA)
    bw_frame[:, :, 3] = alpha_mask

    return [original_rgba, transparent_frame, pixelated_frame, bw_frame]


def _draw_hint(frame):
    """在画面右下角绘制 ESC 提示。"""
    text = 'ESC: Back'
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.5
    thickness = 1
    (tw, _), _ = cv2.getTextSize(text, font, scale, thickness)
    x = frame.shape[1] - tw - 10
    y = frame.shape[0] - 10
    cv2.putText(frame, text, (x, y), font, scale, (0, 0, 0), thickness + 2)
    cv2.putText(frame, text, (x, y), font, scale, (255, 255, 255), thickness)


def run_pixelation_cv(source=0, width=640, height=480):
    """纯 OpenCV 版像素化人像分割，不依赖 Panda3D。"""
    if not _check_models():
        return

    cap = _open_capture(source, width, height)
    if cap is None:
        return

    dilate_kernel = np.ones((3, 3), np.uint8)
    bg_rgb = np.full((height, width, 3), (25, 25, 25), dtype=np.uint8)

    try:
        segmenter = _create_segmenter()

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            timestamp_ms = int(cap.get(cv2.CAP_PROP_POS_MSEC))

            seg_result = segmenter.segment_for_video(mp_image, timestamp_ms)

            if seg_result.confidence_masks:
                mask = np.squeeze(seg_result.confidence_masks[0].numpy_view())
                alpha_mask = (mask > 0.7).astype(np.uint8) * 255
                alpha_mask = cv2.dilate(alpha_mask, dilate_kernel, iterations=1)
            else:
                alpha_mask = np.zeros((height, width), dtype=np.uint8)

            # 像素化：缩小再放大
            scale = 0.25
            small = (max(1, int(width * scale)), max(1, int(height * scale)))
            shrunk_rgb = cv2.resize(rgb_frame, small, interpolation=cv2.INTER_LINEAR)
            shrunk_mask = cv2.resize(alpha_mask, small, interpolation=cv2.INTER_LINEAR)
            pixelated_rgb = cv2.resize(shrunk_rgb, (width, height), interpolation=cv2.INTER_NEAREST)
            pixelated_mask = cv2.resize(shrunk_mask, (width, height), interpolation=cv2.INTER_NEAREST)

            # 人像区域显示像素化，背景显示深色
            final = bg_rgb.copy()
            final[pixelated_mask > 100] = pixelated_rgb[pixelated_mask > 100]

            _draw_hint(final)
            cv2.imshow('Pixelation', final)
            if cv2.waitKey(1) & 0xFF == 27:
                break
    finally:
        segmenter.close()
        cap.release()
        cv2.destroyAllWindows()


def show_mode_selector():
    """弹出按钮菜单选择模式，返回选中的模式名。"""
    import tkinter as tk

    result = [None]

    root = tk.Tk()
    root.title('MediaPipe Studio')
    root.resizable(False, False)
    root.attributes('-topmost', True)

    # 居中显示
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    w, h = 360, 320
    root.geometry(f'{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}')

    tk.Label(root, text='选择特效模式', font=('微软雅黑', 16, 'bold')).pack(pady=(15, 10))

    modes = [
        ('像素化人像', 'pixelation'),
        ('人体骨骼 + 点云', 'body'),
        ('面部特征点（对比）', 'face_compare'),
        ('面部特征点（黑底）', 'face_black'),
        ('静态图片四宫格', 'image_effects'),
    ]

    def choose(mode):
        result[0] = mode
        root.destroy()

    for label, mode in modes:
        btn = tk.Button(
            root, text=label, font=('微软雅黑', 12), width=22, height=1,
            command=lambda m=mode: choose(m)
        )
        btn.pack(pady=4)

    root.mainloop()
    return result[0]


def main():
    import sys

    # 如果命令行指定了 --mode，直接运行
    if '--mode' in sys.argv:
        import argparse
        parser = argparse.ArgumentParser()
        parser.add_argument('--mode', default='pixelation')
        parser.add_argument('--camera', type=int, default=0)
        parser.add_argument('--video', default=None)
        parser.add_argument('--width', type=int, default=640)
        parser.add_argument('--height', type=int, default=480)
        args = parser.parse_args()
        mode = args.mode
        source = args.video if args.video else args.camera
        w, h = args.width, args.height
    else:
        # 没有命令行参数 → 弹出按钮菜单
        mode = show_mode_selector()
        if mode is None:
            return
        source = 0
        w, h = 640, 480

    # 循环：选模式 → 运行 → ESC 返回菜单
    while True:
        if mode == 'pixelation':
            run_pixelation_cv(source=source, width=w, height=h)
        elif mode == 'body':
            run_body_dot_skeleton(source=source, width=w, height=h)
        elif mode == 'face_compare':
            run_face_landmarks(mode='compare', source=source, width=w, height=h)
        elif mode == 'face_black':
            run_face_landmarks(mode='black', source=source, width=w, height=h)
        elif mode == 'image_effects':
            # 弹出文件选择对话框
            import tkinter as tk
            from tkinter import filedialog
            file_root = tk.Tk()
            file_root.withdraw()
            file_root.attributes('-topmost', True)
            image_path = filedialog.askopenfilename(
                title='选择一张图片',
                filetypes=[('图片文件', '*.jpg *.jpeg *.png *.bmp *.webp'), ('所有文件', '*.*')]
            )
            file_root.destroy()

            if not image_path:
                # 用户取消选择，回到菜单
                mode = show_mode_selector()
                if mode is None:
                    break
                continue

            if not PANDAD3_AVAILABLE:
                print('Panda3D 未安装，无法运行 image_effects 模式。')
                return
            try:
                frames = build_image_frames(image_path)
            except FileNotFoundError as exc:
                print(str(exc))
                return
            app = ImageEffectsApp(frames)
            app.run()
            return  # Panda3D 模式不支持返回

        # ESC 退出窗口后回到选择菜单
        mode = show_mode_selector()
        if mode is None:
            break


if __name__ == '__main__':
    main()
