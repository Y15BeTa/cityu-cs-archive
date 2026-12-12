# OpenCV 速查表（CS5187 Week 3）

> 范围：`tutorial_opencv_w3.pptx` 涉及的全部 OpenCV 用法。
> 配套 notebook：`week3_opencv.ipynb`（同目录）。
> 验证环境：`opencv-python 4.14.0` / `numpy 2.5.3` / `matplotlib 3.11.2` / Python 3.14。

---

## 0. 安装与环境

```bash
python -m pip install "opencv-python<5" numpy matplotlib
```

| 检查项 | 命令 |
| --- | --- |
| 版本 | `python -c "import cv2; print(cv2.__version__)"` |
| 自带模型目录 | `python -c "import cv2; print(cv2.data.haarcascades)"` |

> ⚠️ **必须用 `opencv-python<5`**。`5.x` 移除了 `objdetect` 模块，
> `cv2.CascadeClassifier` 会直接消失，人脸检测无法运行。

---

## 1. 图像读写

| API | 说明 |
| --- | --- |
| `cv2.imread(path, flag)` | 读图，返回 **numpy 数组** |
| `cv2.imwrite(path, img)` | 写图（**必须是 uint8**） |

### `imread` 的 flag

| flag | 常量名 | 结果 | shape |
| --- | --- | --- | --- |
| 省略 / `1` | `IMREAD_COLOR` | 彩色（**BGR**） | `(H, W, 3)` |
| `0` | `IMREAD_GRAYSCALE` | 灰度 | `(H, W)` |
| `-1` | `IMREAD_UNCHANGED` | 原样（含 alpha） | `(H, W, 3/4)` |

```python
img  = cv2.imread("cat.jpg")        # BGR 彩色
gray = cv2.imread("cat.jpg", 0)     # 灰度
```

> **读图失败不报错**，只返回 `None`。所以路径写错时会以 `NoneType` 报错在后面。
> 养成习惯：`assert img is not None`

---

## 2. 色彩空间

```python
img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
```

| flag | 用途 |
| --- | --- |
| `COLOR_BGR2GRAY` | 转灰度（Haar 检测、边缘检测前置） |
| `COLOR_BGR2RGB` | 给 matplotlib 显示前必须转 |
| `COLOR_BGR2HSV` | 颜色分割（H 色相 / S 饱和 / V 明度分离） |
| `COLOR_GRAY2BGR` | 灰度图拼回 3 通道（要叠彩色框时用） |

> 🔴 **头号大坑**：**OpenCV 是 BGR，matplotlib 是 RGB**。
> `plt.imshow(cv2.imread(...))` → 红蓝互换（人脸变蓝）。
>
> ```python
> plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))   # ✅
> cv2.imshow("win", img)                              # ✅ cv2 自己知道是 BGR
> ```

> 🔴 **颜色参数也是 BGR**：画红框要写 `(0, 0, 255)`，不是 `(255, 0, 0)`。

---

## 3. 滤波

```python
blur = cv2.GaussianBlur(img, (7, 7), 0)
```

| 参数 | 说明 |
| --- | --- |
| `ksize` | 卷积核大小，**必须是奇数** `(w, h)` |
| `sigmaX=0` | 传 0 → 让 OpenCV 根据核大小自动推算标准差 |

| 核大小 | 效果 |
| --- | --- |
| 小 `(3,3)` | 轻微平滑 |
| 大 `(31,31)` | 严重模糊，细节丢失 |
| `None` / 不调用 | 保留噪点（K-means 会被噪点污染） |

> 其他常用：`cv2.medianBlur(img, 5)`（去椒盐噪声）、`cv2.blur`（均值）、`cv2.bilateralFilter`（保边平滑）。

---

## 4. 图像 ↔ 数组（numpy 操作）

```python
H, W = img.shape[:2]              # 取高宽，丢掉通道维
flat = img.reshape(-1, 3)         # (H,W,3) -> (H*W, 3)   每行一个像素
back = flat.reshape(img.shape)    # 还原
roi  = img[y:y+h, x:x+w]          # 切片取 ROI（注意是 [y, x]！）
```

| 要点 | 说明 |
| --- | --- |
| `shape[:2]` | 切掉第 3 维（通道） |
| `reshape(-1, N)` | `-1` = 这一维自动推导 |
| 坐标顺序 | **`img[y, x]`**，不是 `img[x, y]` |
| 切片 | `img[y0:y1, x0:x1]` → 行在前、列在后 |
| 类型 | `imread` 给 `uint8`；`imwrite` 只接受 `uint8` |
| 转类型 | `img.astype(np.uint8)` / `np.float32(img)` |

---

## 5. K-means 聚类（图像分割）

```python
cv2.kmeans(data, K, bestLabels, criteria, attempts, flags)
    -> retval, bestLabels, centers
```

### 参数

| 参数 | 要求 | 说明 |
| --- | --- | --- |
| `data` | **`np.float32`** | 每行一个样本，每列一个特征 |
| `K` | int | 簇数 |
| `bestLabels` | — | 传 `None` 自动创建 |
| `criteria` | tuple | `(类型, 最大迭代, 精度阈值)` |
| `attempts` | int | 跑几遍取最优（对初始质心敏感） |
| `flags` | — | 初始质心策略，如 `KMEANS_RANDOM_CENTERS` |

### 输出

| 输出 | 含义 |
| --- | --- |
| `retval` | 点到质心的距离平方和（**越小越好**） |
| `bestLabels` | shape `(N, 1)`，每个样本的簇编号 `0..K-1` |
| `centers` | shape `(K, C)`，每簇的中心 |

### 终止条件

```python
criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
#           └── 两个条件满足任一即停 ──┘                     │   └ 精度阈值
#                                                        最大迭代次数
```

### 标准三段式

```python
# ① 预处理
img_b = cv2.GaussianBlur(img, (7, 7), 0)
v = np.float32(img_b.reshape(-1, 3))          # 必须 float32！

# ② 聚类
crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
_, label, center = cv2.kmeans(v, 2, None, crit, 10, cv2.KMEANS_RANDOM_CENTERS)

# ③ 还原
out = center[label.flatten()].reshape(img.shape).astype(np.uint8)
cv2.imwrite("segmented.jpg", out)
```

> **原理**：把「分割」变成「在 3 维颜色空间里聚类」。`center[label]` 是**查表**——
> 把每个像素替换成它所属簇的平均颜色。

---

## 6. 特征检测与匹配

### 检测器 / 描述子

| 方法 | 特点 |
| --- | --- |
| **SIFT** | 经典、精度高；曾受专利限制（OpenCV 4.4+ 已回归主库） |
| **ORB** | 免费替代品，快；= **FAST**（检测）+ **BRIEF**（描述） |
| `cv2.AKAZE` / `cv2.BRISK` | 其他二进制描述子 |

```python
orb = cv2.ORB_create()                            # 默认最多 500 个特征点
kp, des = orb.detectAndCompute(img, None)         # kp=坐标, des=描述子
```

| 概念 | 回答 | 输出 |
| --- | --- | --- |
| **keypoint** | 在哪里 | 坐标、size、angle |
| **descriptor** | 长什么样 | ORB → `(N, 32)` **uint8 二进制** |

### 匹配器

```python
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
matches = sorted(bf.match(des1, des2), key=lambda x: x.distance)
```

| 参数 | 说明 |
| --- | --- |
| `NORM_HAMMING` | 二进制描述子（ORB/BRISK）**必须**用它 |
| `NORM_L2` | 浮点描述子（SIFT/SURF）用 |
| `crossCheck=True` | 双向校验：A↔B 互为最佳才算数 |

> 🔴 **用错距离度量不报错，但结果无意义。** ORB 是二进制 → 只能 HAMMING。

### `matches` 里有什么

| 属性 | 含义 |
| --- | --- |
| `m.queryIdx` | 在 `img1`（query）里的关键点下标 |
| `m.trainIdx` | 在 `img2`（train）里的关键点下标 |
| `m.distance` | 匹配距离（越小越像） |

> ⚠️ `query` / `train` 与机器学习训练**无关**，只是「被搜索的库」的意思。

### 并排画匹配线

```python
h1, w1 = img1.shape[:2]; h2, w2 = img2.shape[:2]
canvas = np.zeros((max(h1, h2), w1 + w2, 3), np.uint8)
canvas[:h1, :w1] = img1
canvas[:h2, w1:] = img2

for m in matches[:10]:
    p1 = (int(kp1[m.queryIdx].pt[0]), int(kp1[m.queryIdx].pt[1]))
    p2 = (int(kp2[m.trainIdx].pt[0] + w1), int(kp2[m.trainIdx].pt[1]))   # ← +w1 ！
    cv2.line(canvas, p1, p2, (0, 255, 0), 2)
```

> 🔴 右图坐标必须 **`+ w1`**（它在画布右侧），否则线全画错。

---

## 7. 绘图

| API | 用法 |
| --- | --- |
| `cv2.rectangle(img, pt1, pt2, color, thickness)` | 画框，pt1=左上、pt2=右下 |
| `cv2.circle(img, center, radius, color, thickness)` | 画圆 |
| `cv2.line(img, pt1, pt2, color, thickness)` | 画线 |
| `cv2.putText(img, txt, org, font, scale, color, thickness)` | 写字 |
| `cv2.drawKeypoints(img, kp, out, color=...)` | 画关键点 |

```python
cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
#                     └左上┘  └──右下──┘   BGR    线宽
```

> `thickness=-1` 表示**填充**。

---

## 8. 视频读写

```python
cap = cv2.VideoCapture("input.mp4")     # 或 VideoCapture(0) 用摄像头
fps = cap.get(cv2.CAP_PROP_FPS)
W   = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
H   = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

fourcc = cv2.VideoWriter_fourcc(*"mp4v")          # 4 字符编码
out = cv2.VideoWriter("output.mp4", fourcc, fps, (W, H))

while True:
    ret, frame = cap.read()
    if frame is None:                              # 读完就退出
        break
    out.write(frame)

cap.release()                                      # 必须释放！
out.release()
```

### fourcc 怎么选

| 容器 | 推荐 fourcc | 备注 |
| --- | --- | --- |
| `.mp4` | `mp4v` | 讲义用 `XVID` + `.mp4`，会警告 fallback |
| `.avi` | `XVID` | 经典组合 |
| `.avi` | `MJPG` | 无损、文件大 |

> `*"mp4v"` 的 `*` 是把字符串拆成 4 个字符参数。

### `CAP_PROP_*` 常用属性

| 属性 | 含义 |
| --- | --- |
| `CAP_PROP_FPS` | 帧率 |
| `CAP_PROP_FRAME_WIDTH/HEIGHT` | 分辨率 |
| `CAP_PROP_FRAME_COUNT` | 总帧数 |
| `CAP_PROP_POS_FRAMES` | 当前帧位置（可 `set` 跳转） |

> 🔴 **`VideoWriter` 的尺寸必须和实际帧一致**，否则输出视频损坏或空白。
> 最稳的写法：从 `cap` 里读 `W/H`，不要硬编码。

---

## 9. Haar 级联目标检测

```python
faceCascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)
gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)      # 必须灰度！
faces = faceCascade.detectMultiScale(gray, 1.3, 5)
```

| 参数 | 含义 | 调大 | 调小 |
| --- | --- | --- | --- |
| `scaleFactor` | 每次窗口放大倍数 | 更快、易漏 | 更慢、更全 |
| `minNeighbors` | 至少被检出几次才算真 | 更严格、少误检 | 更宽松、多误检 |

- 返回：`(x, y, w, h)` 数组（**左上角 + 宽高**，不是两个角点）；
- 常用值：`scaleFactor=1.1~1.3`，`minNeighbors=3~6`。

### 自带的常用模型

```
haarcascade_frontalface_default.xml    正面人脸
haarcascade_eye.xml                    眼睛
haarcascade_smile.xml                  微笑
haarcascade_profileface.xml            侧脸
haarcascade_fullbody.xml               全身
```

**级联（cascade）思想**：多阶段筛选，**早期阶段快速淘汰背景**，只有少数窗口走完全部阶段 → 总计算量大幅降低。

---

## 10. 常见报错速查

| 报错 / 现象 | 原因 | 解决 |
| --- | --- | --- |
| `NoneType has no attribute 'shape'` | 路径错，`imread` 返回 `None` | 检查路径 / `assert img is not None` |
| `Unsupported depth of input image` | kmeans 收到 uint8 | `np.float32(...)` |
| `cv2.error: ... layout of the output array` | `imwrite` 收到 float | `.astype(np.uint8)` |
| `module 'cv2' has no attribute 'CascadeClassifier'` | 装了 opencv 5.x | 降级 `pip install "opencv-python<5"` |
| 红蓝颜色互换 | BGR 直接给了 matplotlib | `cvtColor(BGR2RGB)` |
| 匹配结果全是乱线 | ORB 用了 `NORM_L2` | 改 `NORM_HAMMING` |
| `SyntaxError: invalid character '’'` | 从 PPT 复制到**中文弯引号** | 改成英文 `'` |
| 输出视频打不开 / 全黑 | `VideoWriter` 尺寸与帧不符 | 从 `cap` 读 `W/H` |
| `FFMPEG: tag XVID is not supported` | `.mp4` 容器配 XVID | 改用 `mp4v`（或输出 `.avi`） |
| 摄像头打不开 | 被其他程序占用 | 关掉其他程序；检查 `cap.isOpened()` |

---

## 11. 通用工具片段

```python
# 并排显示（BGR 自动转 RGB）
def show(*images, titles=None, figsize=(14, 5)):
    n = len(images); titles = titles or [""] * n
    fig, axes = plt.subplots(1, n, figsize=figsize)
    axes = [axes] if n == 1 else list(axes)
    for ax, im, t in zip(axes, images, titles):
        if im.ndim == 2:
            ax.imshow(im, cmap="gray", vmin=0, vmax=255)
        else:
            ax.imshow(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
        ax.set_title(t); ax.axis("off")
    plt.tight_layout(); plt.show()
```

```python
# 找 haarcascade（兼容不打包模型的版本）
def find_cascade(name="haarcascade_frontalface_default.xml"):
    p = os.path.join(cv2.data.haarcascades, name)
    if os.path.exists(p):
        return p
    raise FileNotFoundError(name)
```

```python
# 逐帧处理视频的通用骨架
def process_video(in_path, out_path, fn):
    cap = cv2.VideoCapture(in_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    while True:
        ret, frame = cap.read()
        if frame is None:
            break
        out.write(fn(frame))          # fn: frame -> frame
    cap.release(); out.release()
```

---

## 12. 一句话记忆

```
读图   imread(path, flag)          flag: 1彩 / 0灰 / -1原样
颜色   cvtColor(img, COLOR_xxx)    OpenCV 是 BGR！颜色参数也是 BGR
数组   img[y, x]  reshape(-1, 3)   imwrite 只吃 uint8
分割   kmeans(float32data, K, ...) center[label] 查表还原
匹配   ORB + BFMatcher(HAMMING)    二进制描述子不能用 L2
画图   rectangle(img, 左上, 右下, BGR, 线宽)
视频   VideoCapture → read 循环 → VideoWriter → release
检测   CascadeClassifier + 灰度图 + detectMultiScale
```
