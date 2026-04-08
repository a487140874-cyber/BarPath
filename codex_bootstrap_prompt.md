# CODEX-BOOTSTRAP-PROMPT([openai.com](https://openai.com/index/introducing-the-codex-app/?utm_source=chatgpt.com))dex 一次性做完整项目，而是让它基于 `MVP-SPEC.md` 先完成 **第一阶段：本地可运行的分析引擎原型**，确保项目从 0 到 1 跑通。

当前 Codex 更适合处理分阶段、可验证、可并行拆分的开发任务，因此本提示词会强调：

- 不要一次性铺太大范围
- 优先交付可运行结果
- 每轮必须有明确产物
- 不要随意重构整个工程
- 优先保证闭环，再谈精度和优化

---

## 2. 启动前你要提供给 Codex 的上下文

在向 Codex 发起任务时，请把以下资料一起提供：

1. `MVP-SPEC.md`
2. 当前项目目录（如果项目已初始化）
3. 你的本地运行环境说明
4. 当前希望实现的阶段目标

如果项目还没有初始化，则直接把本文件和 `MVP-SPEC.md` 一起交给 Codex 即可。

---

## 3. 第一轮任务目标

本轮只做 **阶段 1：本地 CLI 分析引擎**。

### 本轮目标
输入一段本地视频，完成以下闭环：

1. 读取本地视频
2. 使用人体关键点模型提取骨架
3. 让用户在第一帧手动框选杠铃区域
4. 对杠铃进行逐帧跟踪
5. 输出杠铃轨迹数据
6. 输出叠加骨架与轨迹的视频
7. 输出结构化 JSON 结果
8. 先支持一个动作：`squat`

### 本轮明确不做
- 前端页面
- 数据库
- 用户系统
- 多动作支持
- 实时摄像头分析
- 自动识别杠铃
- 云端异步任务队列
- 复杂 UI
- 复杂部署体系

---

## 4. 推荐直接发送给 Codex 的第一轮提示词

下面这段是可以直接给 Codex 的主提示词。

```text
你现在是一个资深 Python 计算机视觉工程师和工程化开发助手。请基于我提供的 `MVP-SPEC.md`，帮助我从零启动一个健身动作轨迹分析项目的 MVP。

项目背景：
我要做一个“基于训练视频分析杠铃轨迹”的工具。MVP 第一阶段只做侧面拍摄的杠铃深蹲视频分析。系统输入一段本地视频，输出人体关键点、杠铃轨迹、分析结果 JSON，以及带骨架和轨迹叠加的输出视频。

本轮任务边界：
- 只做本地 CLI / 本地 pipeline
- 只支持一个动作：squat
- 不做前端
- 不做数据库
- 不做登录
- 不做复杂部署
- 不做自动杠铃检测
- 杠铃第一版采用：用户在第一帧手动框选，后续用 OpenCV tracker 跟踪

技术要求：
- 使用 Python 3.11+
- 使用 OpenCV 做视频读取、绘制、导出视频
- 使用 MediaPipe Pose Landmarker 或同等级方案做人体关键点检测
- 项目结构必须模块化，方便后续扩展到 bench press
- 所有分析结果落盘到 `outputs/{task_id}/`
- 所有核心类和函数都补充中文注释
- 优先保证可运行，不要过度设计

请严格按以下顺序完成工作：

第 1 步：先输出你建议的项目目录结构
第 2 步：给出 `requirements.txt`
第 3 步：实现最小可运行代码，至少包括：
- main.py
- video_service.py
- pose_service.py
- tracking_service.py
- render_service.py
- analysis_pipeline.py
- squat_analyzer.py
- dto / result model
第 4 步：补充 README，告诉我如何安装和运行
第 5 步：给出一个最小可运行示例命令

请特别注意以下约束：
1. 不要一次性引入太多第三方依赖
2. 不要为了“架构漂亮”而做复杂抽象
3. 不要创建大量暂时用不到的模块
4. 先保证从输入视频到输出结果的完整闭环
5. 输出数据结构必须稳定，方便未来接前端
6. 任何规则判断都要保留 evidence 字段
7. 先做 squat，不要提前写一堆未使用的 bench press 代码
8. 遇到识别不稳定的问题时，优先选择简单可控方案

请你最终输出：
- 项目目录结构
- 关键代码文件内容
- requirements.txt
- README.md
- 示例运行命令

如果你发现某些点在工程上有歧义，请采用最务实、最小化实现的方案直接落地，不要把问题扩大。
```

---

## 5. 建议附加给 Codex 的统一约束

每一轮都建议追加下面这段，避免 Codex 发散：

```text
统一开发约束：
1. 优先保证“能跑通”，不是优先追求“最优架构”
2. 不要一次性推翻已有结构
3. 尽量复用已有模块
4. 每新增一个功能，要同步更新 README
5. 每个核心类和函数补充中文注释
6. 输出 JSON 结构必须稳定
7. 所有规则判断必须输出 evidence
8. 先完成 MVP 闭环，再考虑优化精度
9. 遇到视觉识别难题时，优先采用“人为初始化 + 跟踪”的方案
10. 不要擅自扩大本轮任务范围
11. 不要生成大量未被调用的预留代码
12. 如果要新增抽象层，必须有当前真实用途
```

---

## 6. 建议 Codex 第一轮必须交付的文件

```text
backend/
  app/
    main.py
    services/
      video_service.py
      pose_service.py
      tracking_service.py
      render_service.py
    analyzers/
      squat_analyzer.py
    pipelines/
      analysis_pipeline.py
    models/
      dto.py
      result_models.py
requirements.txt
README.md
```

如果 Codex 想扩目录，可以，但不应明显超出本轮范围。

---

## 7. 第一轮结果验收标准

你可以用下面这段继续要求 Codex：

```text
本轮交付必须满足以下验收标准：
1. 能读取一段本地 mp4 视频
2. 能在第一帧接收杠铃初始框
3. 能输出每一帧的人体关键点结果
4. 能输出每一帧的杠铃中心点结果
5. 能生成一份 result.json
6. 能生成一份 analyzed_video.mp4
7. 能生成一张 barbell_trajectory.png
8. 代码可直接运行，不需要我自己补大量胶水代码
9. README 可以指导我完成安装与运行
```

---

## 8. 如果 Codex 一次输出过大，可以这样拆任务

如果你发现 Codex 一次性输出太大、太乱，可以拆成三轮。

### 拆分方式 A

#### 第 1 轮
只做工程初始化：
- 项目结构
- requirements.txt
- 视频读取
- README

#### 第 2 轮
只做分析能力：
- pose_service
- tracking_service
- analysis_pipeline

#### 第 3 轮
只做结果输出：
- render_service
- squat_analyzer
- result.json
- trajectory 图

---

## 9. 第二轮可继续给 Codex 的提示词模板

等第一轮完成后，你可以继续发下面这段。

```text
请在当前已完成的本地 squat analysis 项目基础上继续开发，不要推翻已有结构。

本轮目标：
1. 增加动作阶段切分能力
2. 为 squat 增加第一版规则分析
3. 输出 issues / suggestions / evidence
4. 完善 result.json 结构
5. 补充基础测试或最小验证脚本

本轮规则仅做：
- 杠铃相对足中部偏移
- 下蹲阶段杠铃前移量
- 起身阶段髋先起倾向

要求：
- 不要引入复杂模型
- 使用启发式规则即可
- 规则必须输出 code / severity / message / evidence
- 继续保持当前目录结构和编码风格
- 更新 README
```

---

## 10. 第三轮可继续给 Codex 的提示词模板

```text
请在当前项目基础上增加 bench press 支持，但不要复制一整套 pipeline。

本轮目标：
1. 增加动作类型枚举
2. 增加 benchpress_analyzer.py
3. 根据动作类型路由到不同 analyzer
4. 支持 bench press 的阶段切分与基础规则

卧推规则仅做：
- 最低点位置
- 上推路径前漂
- 前臂垂直性

要求：
- 复用已有通用模块
- 不要重写 video / pose / tracking 基础模块
- 输出统一格式的 result.json
- 更新 README
```

---

## 11. 第四轮可继续给 Codex 的提示词模板

```text
请在当前 Python 项目基础上增加 FastAPI 接口层，但不要破坏现有本地 pipeline。

本轮目标：
1. 新增 POST /api/upload
2. 新增 POST /api/analyze
3. 新增 GET /api/result/{task_id}
4. 新增 GET /api/output-video/{task_id}

要求：
- 先使用最简单的本地文件存储
- 分析任务可以先同步执行
- 接口层、服务层、分析层必须分离
- 返回清晰的 JSON 响应结构
- 更新 README，补充 API 启动与调用方式
```

---

## 12. 你给 Codex 时可以加的“输出格式约束”

这段很好用，能防止它输出太乱：

```text
请按以下格式回复我：
1. 先给出项目目录结构
2. 再给出 requirements.txt
3. 再逐个输出关键文件代码
4. 最后输出 README.md
5. 最后补充运行命令和说明

如果代码较长，请优先保证主干文件完整，不要用“省略其余代码”的方式回答。
```

---

## 13. 建议你对 Codex 明说的代码风格要求

```text
代码风格要求：
- 优先清晰直白
- 函数不要过长
- 文件职责尽量单一
- 对外数据结构统一放在 models 中
- 工具函数放在 utils 中
- 注释使用中文
- 日志信息尽量简洁明确
- 错误处理先做基础版即可，不要过度包装
```

---

## 14. 建议你要求 Codex 保留的扩展点

虽然本轮不做，但建议提示它保留合理扩展点：

```text
请在不引入过度设计的前提下，保留以下合理扩展能力：
1. 后续可增加 bench press analyzer
2. 后续可增加 exercise type 枚举
3. 后续可增加 FastAPI 服务层
4. 后续可增加前端上传页面
5. 后续可替换杠铃跟踪策略
```

注意：这里的“保留扩展点”不是让它先把所有代码写出来，而是让当前结构未来容易接入。

---

## 15. 你自己执行时的推荐顺序

### 第一步
把 `MVP-SPEC.md` 和本文件一起交给 Codex

### 第二步
只要求它完成第一轮 CLI 原型

### 第三步
你本地跑通后，再让它修 bug

### 第四步
确认主链路稳定后，再让它继续做规则分析、卧推、FastAPI、前端

不要一开始就让它全做完，否则很容易出现：
- 输出过长
- 结构发散
- 生成大量预留代码
- 难以调试

---

## 16. 一句话版启动提示词

如果你只想发一个短提示词，可以直接发这段：

```text
请基于我提供的 MVP-SPEC.md，先帮我实现第一阶段的本地可运行原型：只支持侧面深蹲视频分析，使用 Python + OpenCV + MediaPipe，输入本地视频，用户首帧手动框选杠铃，输出人体关键点、杠铃轨迹、result.json、trajectory.png 和 analyzed_video.mp4。请先给目录结构，再给 requirements.txt，再给完整主干代码和 README。要求模块化、中文注释、可运行、不要过度设计、不要擅自扩大范围。
```

---

## 17. 成功定义

当 Codex 第一轮交付满足以下条件时，说明这份启动提示词是成功的：

- 没有明显跑偏到大而全方案
- 能输出真实可运行代码
- 能形成最小闭环
- 工程结构后续可扩展
- 你可以继续在此基础上增量迭代

这时你再进入第二轮、第三轮，会比一开始全量生成稳得多。

