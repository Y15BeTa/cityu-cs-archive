# 【CS5187 视觉与图像 / Vision and Image】 生词表

## Lecture 1: Introduction, Image Filtering and Edge Detection（绪论、图像滤波与边缘检测）
> 来源文件：Lecture1-1.pptx, Lecture1-2.pptx, Lecture1-3.pptx

### 一、计算机视觉基础（Computer Vision Basics）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| --- | --- | --- | --- | --- |
| ⭐ **segmentation** | /ˌseɡmenˈteɪʃn/ | 图像分割；把图像划分成若干对象 | 科研 | partition into objects；semantic segmentation 语义分割 |
| ⭐ **recognition** | /ˌrekəɡˈnɪʃn/ | 识别；判定图像中对象所属类别 | CET-4 | face/object/digit recognition 人脸/物体/数字识别 |
| ⭐ **tracking** | /ˈtrækɪŋ/ | 跟踪；跨帧定位目标 | CET-4 | object/feature tracking 目标/特征跟踪 |
| ⭐ **reconstruction** | /ˌriːkənˈstrʌkʃn/ | 重建；由多视图恢复三维结构 | CET-6 | 3D reconstruction 三维重建 |
| ⭐ **structure from motion (SfM)** | /ˈstrʌktʃə(r) frəm ˈməʊʃn/ | 从运动恢复结构 | 科研 | 由单相机图像序列构造 3D 结构 |
| ⭐ **feature** | /ˈfiːtʃə(r)/ | 特征；特征点 | CET-4 | 本课指图像中高对比度的显著点 |
| correspondence | /ˌkɒrəˈspɒndəns/ | 对应关系；匹配 | CET-4 | feature correspondence 特征对应 |
| perspective | /pəˈspektɪv/ | 透视的；透视投影 | CET-4 | multiple perspective images 多透视图像 |
| calibration | /ˌkælɪˈbreɪʃn/ | 标定 | 考研 | camera calibration 相机标定 |
| pose | /pəʊz/ | 位姿（位置＋姿态） | 考研 | camera pose 相机位姿 |
| clustering | /ˈklʌstərɪŋ/ | 聚类 | 科研 | 分割的基本技术之一 |
| ⭐ **vector quantization** | /ˈvektə(r) ˌkwɒntɪˈzeɪʃn/ | 矢量量化 | 科研 | 分割常用方法，缩写 VQ |
| boundary detection | /ˈbaʊndri dɪˈtekʃn/ | 边界检测 | 科研 | 与 edge detection 近义 |
| salient | /ˈseɪliənt/ | 显著的；突出的 | 考研 | salient features 显著特征 |
| discontinuity | /ˌdɪskəntɪˈnjuːəti/ | 不连续（性） | 科研 | depth/color discontinuity 深度/颜色不连续 |

### 二、视觉难点与挑战（Challenges in Vision）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| --- | --- | --- | --- | --- |
| viewpoint variation | /ˈvjuːpɔɪnt ˌveəriˈeɪʃn/ | 视角变化 | 科研 | 同一物体不同拍摄角度外观不同 |
| illumination | /ɪˌluːmɪˈneɪʃn/ | 光照；照明 | 科研 | 光照变化是视觉难点之一 |
| scale | /skeɪl/ | 尺度；大小 | CET-4 | 本课指物体远近造成的大小变化 |
| intra-class variation | /ˌɪntrəˈklɑːs ˌveəriˈeɪʃn/ | 类内差异 | 科研 | 同类别物体之间的外观差异 |
| background clutter | /ˈbækɡraʊnd ˈklʌtə(r)/ | 背景杂乱 | 科研 | clutter 杂乱干扰物 |
| occlusion | /əˈkluːʒn/ | 遮挡 | 科研 | 目标被前景部分挡住 |
| noise | /nɔɪz/ | 噪声 | CET-4 | 传感器/环境引入的随机扰动 |
| artifact | /ˈɑːtɪfækt/ | 伪影；非真实的人为结构 | 考研 | 处理过程引入的错误结构 |

### 三、应用与相关领域（Applications and Related Fields）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| --- | --- | --- | --- | --- |
| surveillance | /sɜːˈveɪləns/ | 监控；监视 | 考研 | surveillance system 监控系统 |
| unmanned aerial vehicle (UAV) | /ˌʌnmænd ˈeəriəl ˈviːəkl/ | 无人机 | 科研 | 另有无人地面/水下载具 |
| industrial inspection | /ɪnˈdʌstriəl ɪnˈspekʃn/ | 工业检测 | 科研 | 制造业自动质检 |
| ⭐ **human computer interaction (HCI)** | /ˈhjuːmən kəmˈpjuːtə(r) ˌɪntərˈækʃn/ | 人机交互 | 科研 | 缩写 HCI |
| virtual reality (VR) | /ˈvɜːtʃuəl riˈæləti/ | 虚拟现实 | 科研 | 缩写 VR |
| augmented reality (AR) | /ɔːɡˈmentɪd riˈæləti/ | 增强现实 | 科研 | 缩写 AR；与 VR 对比记忆 |
| image retrieval | /ˈɪmɪdʒ rɪˈtriːvl/ | 图像检索 | 科研 | 在图像库中按内容查找 |
| rendering | /ˈrendərɪŋ/ | 渲染 | 科研 | image-based rendering 基于图像的渲染 |
| synthetic | /sɪnˈθetɪk/ | 合成的；人造的 | CET-6 | synthetic scenes 合成场景 |
| hologram | /ˈhɒləɡræm/ | 全息图 | 科研 | simulate 3D hologram 模拟三维全息 |
| mosaicing | /məˈzeɪɪkɪŋ/ | 图像拼接（马赛克化） | 科研 | image mosaicing 全景拼接 |
| morphing | /ˈmɔːfɪŋ/ | 图像变形 | 科研 | image morphing 图像渐变变形 |
| alignment | /əˈlaɪnmənt/ | 对齐；配准 | CET-4 | image alignment 图像对齐 |
| computational photography | /ˌkɒmpjuˈteɪʃənl fəˈtɒɡrəfi/ | 计算摄影 | 科研 | 与图形学/视觉交叉领域 |
| scene understanding | /siːn ˌʌndəˈstændɪŋ/ | 场景理解 | 科研 | 高层视觉任务 |
| syllabus | /ˈsɪləbəs/ | 课程大纲 | CET-6 | 复数 syllabi |
| grading | /ˈɡreɪdɪŋ/ | 评分；成绩评定 | CET-4 | grading policy 评分标准 |

### 四、图像与滤波（Images and Filtering）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| --- | --- | --- | --- | --- |
| intensity | /ɪnˈtensəti/ | 强度；（像素）灰度值 | CET-4 | intensity value 像素亮度值 |
| grayscale | /ˈɡreɪskeɪl/ | 灰度（的） | 科研 | grayscale image 灰度图 |
| discrete | /dɪˈskriːt/ | 离散的 | CET-6 | 与 continuous 连续相对 |
| sampled | /ˈsɑːmpld/ | 采样的 | 科研 | sampled version 采样后的版本 |
| quantized | /ˈkwɒntaɪzd/ | 量化的 | 科研 | 幅度离散化 |
| pixel | /ˈpɪksl/ | 像素 | CET-4 | picture element 的缩合 |
| ⭐ **convolution** | /ˌkɒnvəˈluːʃn/ | 卷积 | 科研 | 线性滤波的核心运算 |
| ⭐ **cross-correlation** | /krɒs ˌkɒrəˈleɪʃn/ | 互相关 | 科研 | 与卷积仅差核是否翻转 |
| ⭐ **kernel** | /ˈkɜːnl/ | 核；卷积核 | 科研 | 又称 mask / filter |
| mask | /mɑːsk/ | 掩膜；滤波模板 | 考研 | 与 kernel 同义 |
| filter | /ˈfɪltə(r)/ | 滤波器；滤波 | CET-4 | 本课指线性滤波器 |
| neighborhood | /ˈneɪbəhʊd/ | 邻域 | CET-6 | local neighborhood 局部邻域 |
| linear combination | /ˈlɪniə ˌkɒmbɪˈneɪʃn/ | 线性组合 | 科研 | weighted sum 加权和 |
| dot product | /dɒt ˈprɒdʌkt/ | 点积 | 科研 | 邻域与核逐点相乘再求和 |
| commutative | /kəˈmjuːtətɪv/ | 可交换的 | 科研 | 卷积满足交换律 F*G=G*F |
| associative | /əˈsəʊʃiətɪv/ | 可结合的 | 科研 | 卷积满足结合律 |
| flip | /flɪp/ | 翻转 | CET-4 | 卷积需将核水平＋垂直翻转 |
| mean filtering | /miːn ˈfɪltərɪŋ/ | 均值滤波 | 科研 | 又称 moving average |
| moving average | /ˈmuːvɪŋ ˈævərɪdʒ/ | 滑动平均 | 科研 | 局部窗口内取平均 |
| blur | /blɜː(r)/ | 模糊；使模糊 | CET-4 | blurring 模糊化 |
| sharpen | /ˈʃɑːpən/ | 锐化 | CET-4 | sharpening filter 锐化滤波 |
| Gaussian | /ˈɡaʊsiən/ | 高斯的 | 科研 | Gaussian kernel 高斯核 |
| normalize | /ˈnɔːməlaɪz/ | 归一化 | 科研 | 使权重和为 1 |
| high-frequency | /haɪ ˈfriːkwənsi/ | 高频（分量） | 科研 | 对应细节与边缘 |
| low-pass filter | /ləʊ pɑːs ˈfɪltə(r)/ | 低通滤波器 | 科研 | 抑制高频、保留低频 |
| denoising | /diːˈnɔɪzɪŋ/ | 去噪 | 科研 | 图像复原任务之一 |
| deblurring | /diːˈblɜːrɪŋ/ | 去模糊 | 科研 | 与 denoising 并列 |
| compression | /kəmˈpreʃn/ | 压缩 | CET-4 | JPEG / MPEG 等 |
| optical flow | /ˈɒptɪkl fləʊ/ | 光流 | 科研 | 描述像素运动场 |
| disparity | /dɪˈspærəti/ | 视差 | 科研 | 双目立体匹配的关键量 |
| contour | /ˈkɒntʊə(r)/ | 轮廓 | 考研 | extract contours 提取轮廓 |
| corner | /ˈkɔːnə(r)/ | 角点 | CET-4 | 一类结构特征 |
| restoration | /ˌrestəˈreɪʃn/ | 复原；修复 | CET-6 | image restoration 图像复原 |
| thresholding | /ˈθreʃhəʊldɪŋ/ | 阈值化 | 科研 | 按阈值把像素分类/二值化 |
| suppress | /səˈpres/ | 抑制 | CET-6 | suppress noise 抑制噪声 |
| enhancement | /ɪnˈhɑːnsmənt/ | 增强 | CET-6 | image enhancement 图像增强 |
| operator | /ˈɒpəreɪtə(r)/ | 算子 | 科研 | 本课指作用于图像的算子 |
| local | /ˈləʊkl/ | 局部的 | CET-4 | local image data 局部图像数据 |

### 五、边缘检测（Edge Detection）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| --- | --- | --- | --- | --- |
| ⭐ **edge detection** | /edʒ dɪˈtekʃn/ | 边缘检测 | 科研 | 把图像转成曲线集合 |
| ⭐ **gradient** | /ˈɡreɪdiənt/ | 梯度 | 科研 | 指向强度增长最快的方向 |
| derivative | /dɪˈrɪvətɪv/ | 导数；微商 | CET-6 | first derivative 一阶导数 |
| finite difference | /ˈfaɪnaɪt ˈdɪfrəns/ | 有限差分 | 科研 | 离散地近似导数 |
| magnitude | /ˈmæɡnɪtjuːd/ | 幅值；大小 | CET-6 | gradient magnitude 梯度幅值 |
| orientation | /ˌɔːriənˈteɪʃn/ | 方向；朝向 | CET-4 | 梯度方向 |
| extrema | /ɪkˈstriːmə/ | 极值（extremum 的复数） | 科研 | 导数的极值处对应边缘 |
| scanline | /ˈskænlaɪn/ | 扫描线 | 科研 | 沿水平扫描线看强度变化 |
| semantic | /sɪˈmæntɪk/ | 语义的 | 考研 | semantic info 语义信息 |
| ⭐ **Sobel operator** | /ˈsəʊbl ˈɒpəreɪtə(r)/ | Sobel 算子 | 科研 | 高斯导数的常用近似 |
| ⭐ **Laplacian** | /ləˈplɑːsiən/ | 拉普拉斯（算子） | 科研 | 二阶微分算子 |
| ⭐ **Laplacian of Gaussian (LoG)** | /ləˈplɑːsiən əv ˈɡaʊsiən/ | 高斯拉普拉斯算子 | 科研 | 通过过零点定位边缘 |
| zero-crossing | /ˈzɪərəʊ ˈkrɒsɪŋ/ | 过零点 | 科研 | LoG 找边缘的依据 |
| ⭐ **non-maximum suppression** | /nɒn ˈmæksɪməm səˈpreʃn/ | 非极大值抑制 | 科研 | 边缘细化，缩写 NMS |
| hysteresis | /ˌhɪstəˈriːsɪs/ | 滞后（现象） | 科研 | 双阈值边缘连接 |
| threshold | /ˈθreʃhəʊld/ | 阈值 | 科研 | high/low threshold 高/低阈值 |
| localization | /ˌləʊkəlaɪˈzeɪʃn/ | 定位；定位精度 | 考研 | good localization 定位准确 |
| Canny | /ˈkæni/ | Canny（算法/人名） | 科研 | Canny edge detector 最常用边缘检测器 |
| thinning | /ˈθɪnɪŋ/ | 细化 | 科研 | 使边缘变为单像素宽 |
| steep | /stiːp/ | 陡峭的 | CET-4 | edges look like steep cliffs 边缘像陡崖 |
| peak | /piːk/ | 峰值 | CET-4 | look for peaks 寻找峰值 |
| adjacent | /əˈdʒeɪsnt/ | 相邻的 | CET-6 | adjacent pixels 相邻像素 |
| cue | /kjuː/ | 线索 | 考研 | cues of edge detection 边缘检测线索 |
| continuity | /ˌkɒntɪˈnjuːəti/ | 连续性 | 考研 | continuity and closure 连续与闭合 |
| closure | /ˈkləʊʒə(r)/ | 闭合 | 考研 | 边缘构成闭合轮廓 |
| texture | /ˈtekstʃə(r)/ | 纹理 | 科研 | 边界处纹理发生变化 |
| smooth | /smuːθ/ | 平滑；使平滑 | CET-4 | smooth first 先去噪平滑 |
| convolve | /kənˈvɒlv/ | 做卷积 | 科研 | convolve image with filter |

## Lecture 2: Image Sampling, Resizing, Color and Texture（图像采样与缩放、颜色与纹理）
> 来源文件：Lecture2-1.ppt, Lecture2-2.pptx

### 一、采样与重建（Sampling and Reconstruction）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| --- | --- | --- | --- | --- |
| uniform sampling | /ˈjuːnɪfɔːm ˈsɑːmplɪŋ/ | 均匀采样 | 科研 | 等间隔取样 |
| sampling interval | /ˈsɑːmplɪŋ ˈɪntəvl/ | 采样间隔 | 科研 | Δx、Δy |
| sampling frequency | /ˈsɑːmplɪŋ ˈfriːkwənsi/ | 采样频率 | 科研 | fs = 1/Δ |
| sampling rate | /ˈsɑːmplɪŋ reɪt/ | 采样率 | 科研 | 与 sampling frequency 近义 |
| orthonormal decomposition | /ˌɔːθəʊˈnɔːml ˌdiːkɒmpəˈzɪʃn/ | 正交分解 | 科研 | uniform sampling 的性质 |
| decomposition | /ˌdiːkɒmpəˈzɪʃn/ | 分解 | CET-6 | 与 reconstruction 相对 |
| reconstruction | /ˌriːkənˈstrʌkʃn/ | 重建；重构 | CET-6 | 由离散样本恢复连续信号 |
| interpolation | /ɪnˌtɜːpəˈleɪʃn/ | 插值 | 科研 | 由样本估计任意点取值 |
| synthesis | /ˈsɪnθəsɪs/ | 合成；综合 | 考研 | 与 interpolation 同义使用 |
| spatial invariant | /ˈspeɪʃl ɪnˈveəriənt/ | 空间不变的 | 科研 | 插值核只依赖距离 |
| separable | /ˈsepərəbl/ | 可分离的 | 科研 | h(x,y)=hx(x)hy(y) |
| ⭐ **Nyquist rate** | /ˈnaɪkwɪst reɪt/ | 奈奎斯特频率 | 科研 | 采样频率须≥最高频率的 2 倍 |
| ⭐ **aliasing** | /ˈeɪliəsɪŋ/ | 混叠 | 科研 | 采样不足导致频率失真 |
| alias | /ˈeɪliəs/ | 混叠（分量）；别名 | 科研 | 频谱的重复副本 |
| frequency domain | /ˈfriːkwənsi dəˈmeɪn/ | 频域 | 科研 | 与空间域相对 |
| spectrum | /ˈspektrəm/ | 频谱；光谱 | 科研 | 复数 spectra |
| replica | /ˈreplɪkə/ | 副本；复制品 | 考研 | spectrum replicas 频谱副本 |
| Fourier transform | /ˈfʊrieɪ ˈtrænsfɔːm/ | 傅里叶变换 | 科研 | 时域↔频域 |
| wavelet transform | /ˈweɪvlɪt ˈtrænsfɔːm/ | 小波变换 | 科研 | 与傅里叶变换类比 |
| pulse sequence | /pʌls ˈsiːkwəns/ | 脉冲序列 | 科研 | 采样脉冲串 |
| impulse train | /ˈɪmpʌls treɪn/ | 冲激串 | 科研 | 采样等效于乘冲激串 |
| band-limited | /bænd ˈlɪmɪtɪd/ | 带限的 | 科研 | 最高频率有限 |
| cutoff frequency | /ˈkʌtɒf ˈfriːkwənsi/ | 截止频率 | 科研 | fc = fs/2 |
| sinc filter | /sɪŋk ˈfɪltə(r)/ | sinc 滤波器 | 科研 | 理想低通，不可实现 |
| low-pass filter | /ləʊ pɑːs ˈfɪltə(r)/ | 低通滤波器 | 科研 | 重建用理想低通 |
| prefilter | /ˌpriːˈfɪltə(r)/ | 前置滤波器 | 科研 | 采样前抗混叠 |
| interpolator | /ɪnˈtɜːpəleɪtə(r)/ | 插值器 | 科研 | 重建端滤波器 |
| analog | /ˈænəlɒɡ/ | 模拟的 | CET-4 | 与 digital 数字相对 |
| realizable | /ˈriːəlaɪzəbl/ | 可实现的 | 科研 | sinc 滤波器不可实现 |
| distortion | /dɪˈstɔːʃn/ | 失真 | CET-6 | 非理想插值带来的失真 |
| sinusoid | /ˈsaɪnəsɔɪd/ | 正弦波 | 科研 | 用来说明混叠 |

### 二、插值滤波器（Interpolation Filters）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| --- | --- | --- | --- | --- |
| pixel replication | /ˈpɪksl ˌreplɪˈkeɪʃn/ | 像素复制 | 科研 | 每个像素复制成 M×M 块 |
| nearest neighbor | /ˈnɪərɪst ˈneɪbə(r)/ | 最近邻 | 科研 | 取最近样本值 |
| bilinear | /ˌbaɪˈlɪniə(r)/ | 双线性的 | 科研 | 4 邻域加权平均 |
| bicubic | /ˌbaɪˈkjuːbɪk/ | 双三次的 | 科研 | 质量更高、计算量更大 |
| averaging filter | /ˈævərɪdʒɪŋ ˈfɪltə(r)/ | 均值滤波器 | 科研 | 一种简单采样/抗混叠滤波器 |
| sample-and-hold | /ˈsɑːmpl ənd həʊld/ | 采样保持 | 科研 | 0 阶插值 |
| zeroth order | /ˈzɪərəʊθ ˈɔːdə(r)/ | 零阶（插值） | 科研 | 一阶为线性插值 |
| Taylor expansion | /ˈteɪlə(r) ɪkˈspænʃn/ | 泰勒展开 | 科研 | 用其理解各阶插值 |
| truncate | /trʌŋˈkeɪt/ | 截断 | 考研 | 截断的 sinc 可实现 |
| concentration | /ˌkɒnsnˈtreɪʃn/ | 集中度 | CET-4 | 核越集中失真越小 |
| complexity | /kəmˈpleksəti/ | 复杂度 | CET-4 | 阶数越高复杂度越高 |
| linear interpolation | /ˈlɪniə ɪnˌtɜːpəˈleɪʃn/ | 线性插值 | 科研 | 一阶插值 |

### 三、图像缩放（Image Resizing）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| --- | --- | --- | --- | --- |
| resizing | /ˌriːˈsaɪzɪŋ/ | 缩放；改变尺寸 | 科研 | image resizing 图像缩放 |
| up-sampling | /ˈʌp ˌsɑːmplɪŋ/ | 上采样；放大 | 科研 | 补零＋后置滤波 |
| down-sampling | /ˈdaʊn ˌsɑːmplɪŋ/ | 下采样；缩小 | 科研 | 需先抗混叠预滤波 |
| subsample | /ˌsʌbˈsɑːmpl/ | 子采样；抽采 | 科研 | subsample the image |
| factor | /ˈfæktə(r)/ | 倍数；因子 | CET-4 | factor of 2 两倍 |
| half-pel | /hɑːf pel/ | 半像素 | 科研 | H.263/MPEG-4 运动估计精度 |
| quarter-pel | /ˈkwɔːtə(r) pel/ | 四分之一像素 | 科研 | H.264 运动估计精度 |
| motion estimation | /ˈməʊʃn ˌestɪˈmeɪʃn/ | 运动估计 | 科研 | 视频编码关键步骤 |
| zero-padding | /ˈzɪərəʊ ˈpædɪŋ/ | 零填充 | 科研 | 上采样插入零值 |
| post-filtering | /pəʊst ˈfɪltərɪŋ/ | 后置滤波 | 科研 | 上采样后平滑 |
| trade-off | /ˈtreɪd ɒf/ | 权衡；折中 | 考研 | 混叠与高频损失之间的取舍 |
| retain | /rɪˈteɪn/ | 保留 | CET-4 | retained samples 保留的样本 |
| estimate | /ˈestɪmeɪt/ | 估计 | CET-4 | estimated from samples 由样本估计 |

### 四、颜色空间与直方图（Color Spaces and Histograms）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| --- | --- | --- | --- | --- |
| color space | /ˈkʌlə(r) speɪs/ | 颜色空间 | 科研 | RGB、HSI、YIQ 等 |
| hue | /hjuː/ | 色调 | 科研 | HSI/HSV 中的 H，用角度表示 |
| saturation | /ˌsætʃəˈreɪʃn/ | 饱和度 | 科研 | 到中轴的距离，0~1 |
| intensity | /ɪnˈtensəti/ | 强度；亮度 | CET-4 | HSI 中的 I，YIQ 中 Y |
| normalized | /ˈnɔːməlaɪzd/ | 归一化的 | 科研 | r=R/(R+G+B) 等 |
| hexagon | /ˈheksəɡən/ | 六边形 | CET-6 | HSI 颜色六边形 |
| RGB | /ˌɑː dʒiː ˈbiː/ | 红绿蓝（颜色空间） | 科研 | 相机标准格式 |
| HSI | /ˌeɪtʃ es ˈaɪ/ | 色调-饱和度-强度 | 科研 | 又称 HSV |
| HSV | /ˌeɪtʃ es ˈviː/ | 色调-饱和度-明度 | 科研 | 与 HSI 类似 |
| YIQ | /ˌwaɪ kjuː ˈaɪ/ | YIQ（彩色电视颜色空间） | 科研 | Y 表示亮度 |
| opponent encoding | /əˈpəʊnənt ɪnˈkəʊdɪŋ/ | 拮抗编码 | 科研 | 颜色直方图匹配中用到 |
| ⭐ **histogram** | /ˈhɪstəɡræm/ | 直方图 | 科研 | 统计各灰度/颜色出现次数 |
| bin | /bɪn/ | （直方图的）柱；区间 | 科研 | 每个灰度级对应一个 bin |
| gray-tone | /ɡreɪ təʊn/ | 灰度级 | 科研 | gray-tone image 灰度图 |
| distribution | /ˌdɪstrɪˈbjuːʃn/ | 分布 | CET-4 | 像素值分布 |
| match score | /mætʃ skɔː(r)/ | 匹配得分 | 科研 | 直方图匹配的相似度 |
| intersection | /ˌɪntəˈsekʃn/ | 交集 | CET-4 | histogram intersection 直方图交集 |
| invariant | /ɪnˈveəriənt/ | 不变的 | 考研 | 旋转/距离不变性 |
| database query | /ˈdeɪtəbeɪs ˈkwɪəri/ | 数据库查询 | 科研 | 按直方图检索 |
| classification | /ˌklæsɪfɪˈkeɪʃn/ | 分类 | CET-4 | 颜色/纹理用于分类 |

### 五、纹理（Texture）

| 单词 | 音标 | 中文含义 | 等级 | 备注 |
| --- | --- | --- | --- | --- |
| ⭐ **texture** | /ˈtekstʃə(r)/ | 纹理 | 科研 | 颜色/强度在空间上的排布 |
| texel | /ˈteksl/ | 纹元；纹理基元 | 科研 | 纹理的重复单元 |
| structural | /ˈstrʌktʃərəl/ | 结构的 | CET-4 | structural approach 结构法 |
| statistical | /stəˈtɪstɪkl/ | 统计的 | CET-4 | statistical texture 统计纹理 |
| spatial arrangement | /ˈspeɪʃl əˈreɪndʒmənt/ | 空间排布 | 科研 | 纹理的定义依据 |
| edgeness | /ˈedʒnəs/ | 边缘密度 | 科研 | 单位面积的边缘量 |
| edge density | /edʒ ˈdensəti/ | 边缘密度 | 科研 | 反映纹理丰富度 |
| unit area | /ˈjuːnɪt ˈeəriə/ | 单位面积 | 科研 | edgeness per unit area |
| ⭐ **local binary pattern (LBP)** | /ˈləʊkl ˈbaɪnəri ˈpætən/ | 局部二值模式 | 科研 | 缩写 LBP，纹理分类常用 |
| ⭐ **co-occurrence matrix** | /ˌkəʊəˈkʌrəns ˈmeɪtrɪks/ | 共生矩阵 | 科研 | 统计灰度对同时出现的次数 |
| normalized co-occurrence | /ˈnɔːməlaɪzd ˌkəʊəˈkʌrəns/ | 归一化共生矩阵 | 科研 | 每个元素除以总和 |
| spatial relationship | /ˈspeɪʃl rɪˈleɪʃnʃɪp/ | 空间关系 | 科研 | 由位移向量 d 指定 |
| filter bank | /ˈfɪltə(r) bæŋk/ | 滤波器组 | 科研 | 多尺度多方向滤波 |
| feature vector | /ˈfiːtʃə(r) ˈvektə(r)/ | 特征向量 | 科研 | 由各滤波器响应拼成 |
| response | /rɪˈspɒns/ | 响应 | 考研 | filter response 滤波响应 |
| semantically | /sɪˈmæntɪkli/ | 语义上 | 考研 | semantically similar 语义相似 |
| retrieval | /rɪˈtriːvl/ | 检索 | 科研 | image retrieval 图像检索 |
| measure | /ˈmeʒə(r)/ | 度量；测度 | CET-4 | texture measure 纹理度量 |
| uniqueness | /juˈniːknəs/ | 独特性 | CET-6 | 纹理唯一性度量 |
| richness | /ˈrɪtʃnəs/ | 丰富度 | CET-6 | texture richness 纹理丰富度 |
| scale | /skeɪl/ | 尺度 | CET-4 | 滤波器组的多尺度 |
| orientation | /ˌɔːriənˈteɪʃn/ | 方向 | CET-4 | 滤波器组的多方向 |

## 附录：推荐记忆的高频核心词

- **图像任务类**：segmentation, recognition, tracking, reconstruction, feature, correspondence, classification, retrieval
- **滤波核心**：convolution, cross-correlation, kernel, filter, neighborhood, Gaussian, mean filtering, low-pass filter, high-frequency, thresholding
- **边缘检测**：edge detection, gradient, magnitude, orientation, Sobel operator, Laplacian, Laplacian of Gaussian (LoG), zero-crossing, non-maximum suppression, hysteresis, Canny, thinning
- **采样与缩放**：Nyquist rate, aliasing, spectrum, Fourier transform, interpolation, reconstruction, up-sampling, down-sampling, nearest neighbor, bilinear, bicubic
- **颜色与纹理**：color space, hue, saturation, histogram, texture, texel, local binary pattern (LBP), co-occurrence matrix, filter bank, feature vector
- **视觉难点**：viewpoint variation, illumination, scale, intra-class variation, background clutter, occlusion, noise, artifact
- **易混对**：convolution（翻转核）↔ cross-correlation（不翻转）；prefilter（采样前）↔ interpolator（重建时）；down-sampling（需预滤波）↔ up-sampling（需后置滤波）

