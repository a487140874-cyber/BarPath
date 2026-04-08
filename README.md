# BarPath MVP

## 项目用途

这是一个面向力量训练侧面视频的最小可运行分析工具，当前第一轮实现聚焦：

- 读取本地训练视频
- 在第一帧人工选择杠铃初始框
- 使用 MediaPipe Pose 提取每一帧人体关键点
- 使用 OpenCV Tracker 跟踪杠铃中心点
- 输出结构化 `result.json`
- 导出叠加骨架与轨迹的 `analyzed_video.mp4`
- 导出 `barbell_trajectory.png`

当前支持两种动作类型：

- `squat`
- `bench_press`

## 环境要求

- Python 3.11 或更高版本
- Windows / macOS / Linux
- 本地可用图形界面
  - 首帧人工框选杠铃区域依赖 `cv2.selectROI`
  - 如果不方便弹窗，可通过命令行传入 `--barbell-box x,y,w,h`

## 安装依赖命令

```bash
pip install -r requirements.txt
```

## 如何运行

### 方式一：手动框选首帧杠铃区域

```bash
python -m backend.app.main --video "D:\path\to\demo.mp4" --exercise squat
```

### 方式二：命令行直接传入杠铃初始框

```bash
python -m backend.app.main --video "D:\path\to\demo.mp4" --exercise squat --barbell-box 320,180,210,18
```

### 可选参数

- `--task-id`：自定义任务 ID
- `--output-root`：指定输出目录，默认 `backend/outputs`
- `--show-preview`：分析完成后播放结果视频

## 如何选择首帧杠铃区域

当你不传 `--barbell-box` 时，程序会弹出第一帧窗口。

操作方式：

1. 鼠标拖拽框住杠铃杆主体区域
2. 尽量不要框太大，优先覆盖杠铃横杆本体
3. 回车确认
4. ESC 取消

建议：

- 选择靠近杠铃中段的稳定区域
- 避免把运动员手臂、大面积身体区域一起框进去
- 如果视频里杠铃很细，可以适当保留少量上下边距，但不要太宽

## 运行后会输出哪些文件

程序默认会在 `backend/outputs/{task_id}/` 下输出：

- `result.json`
  - 顶层包含任务状态、视频元数据、阶段切分、指标、问题、建议、逐帧数据、产物路径
  - 每帧数据中包含：
    - `frameIndex`
    - `timestampMs`
    - `landmarks`
    - `barbellBox`
    - `barbellCenter`
- `analyzed_video.mp4`
  - 叠加了人体骨架、杠铃框、杠铃中心点、杠铃轨迹、阶段名称
- `barbell_trajectory.png`
  - 杠铃中心点二维轨迹图

## 已知限制

- 当前阶段优先保证闭环可运行，规则分析是基础版，不追求高精度生物力学结论
- 阶段切分主要基于杠铃纵向轨迹，复杂动作节奏下可能不够稳
- 关键点检测依赖拍摄条件，遮挡、逆光、剧烈抖动会明显影响效果
- 杠铃跟踪采用“人工首帧初始化 + Tracker”方案，若目标外观变化过大可能丢失
- 暂未接入 Web 前端与 FastAPI 实际接口，本轮以本地 CLI 为主
- 当前默认只处理单人、固定机位、侧面视角视频

## 目录说明

```text
backend/
  app/
    api/            # 预留 FastAPI 接口层
    analyzers/      # 动作阶段切分与规则分析
    models/         # 请求与结果数据模型
    pipelines/      # 主分析流程编排
    services/       # 视频、姿态、跟踪、渲染、存储服务
    utils/          # 几何与基础工具函数
    main.py         # CLI 入口
  outputs/          # 默认输出目录
requirements.txt
README.md
```

## 输出结果说明

`result.json` 顶层结构示例：

```json
{
  "taskId": "barpath_20260408_120000",
  "exerciseType": "squat",
  "status": "SUCCEEDED",
  "videoMeta": {},
  "phases": [],
  "metrics": {},
  "issues": [],
  "suggestions": [],
  "frames": [],
  "artifacts": {}
}
```

其中：

- `issues` 当前允许为空，但字段结构已完整保留
- `frames` 中保存逐帧关键点与杠铃中心点，便于后续扩展 API 或前端回放
