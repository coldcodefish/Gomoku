# AI 五子棋

一个人机对战的五子棋桌面游戏：玩家可以和五种不同的 AI 引擎对弈，这五种引擎之间也打了 1000 局循环赛，用来分出高下。

[English](README.MD) · **中文**

人工智能基础课程结课作业。

---

## 项目特点

- 15×15 棋盘，黑棋先行，五子连珠即胜（无禁手自由五子棋）
- 人机对战、AI 对 AI、双人对战皆可，黑白双方都能从下拉菜单里单独选择
- 五种 AI：随机算法、贪心评分、Negamax（Alpha-Beta 剪枝）、蒙特卡洛树搜索（MCTS）、DQN 强化学习
- 内置计时器与累计比分
- 配套锦标赛工具：1000 局对局、支持断点续跑，可生成两两热力图与统计表

## 界面截图

对局中的一个瞬间（艰难取胜）：

![艰难胜利一局](asset/image/艰难胜利一局.png)

1000 局锦标赛的两两对局热力图：

![两两对弈热力图](results/tournament_heatmaps.png)

## AI 算法

| 界面选项 | 源码 | 思路 |
| --- | --- | --- |
| `随机算法(AI)` | `AI/ai_random.py` | 在空位中均匀随机落子，作为其他算法的下限基准 |
| `贪心评分(AI)` | `AI/ai_rating.py` | 用棋型评分表分别计算进攻分与防守分，`总分 = 进攻分 × 1.1 + 防守分` |
| `Negamax搜索(AI)` | `AI/ai_negamax.py` | 迭代加深 + Alpha-Beta 剪枝，搜索深度 6，配棋型评估函数与时间预算 |
| `MCTS(AI)` | `AI/ai_mcts.py` | UCB1 选点，每步做 600 次随机模拟后回溯统计 |
| `强化学习(AI)` | `AI/ai_dqn.py` | 两个 15×15 通道输入的小型 CNN，为每个交叉点输出一个 Q 值 |

Negamax 与 MCTS 用 Numba 做了 JIT 加速，所以每次启动后的第一步会付一次编译开销。

## 锦标赛结果

每种算法与其余算法各下 50 局执黑、50 局执白，共 1000 局，每种算法 400 局。得分率的算法是：胜 1 分、平 0.5 分。

| 算法 | 对局数 | 得分率 | 执黑 | 执白 | 平均每步耗时 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Negamax | 400 | **84.9 %** | 98.5 % | 71.3 % | 2.28 s |
| 贪心评分 | 400 | 63.9 % | 63.3 % | 64.5 % | 0.60 s |
| MCTS | 400 | 63.8 % | 64.3 % | 63.3 % | 0.62 s |
| 强化学习（DQN） | 400 | 37.5 % | 50.0 % | 25.0 % | 1.71 s |
| 随机 | 400 | 0.0 % | 0.0 % | 0.0 % | 0.11 s |

两个结论：搜索胜过启发式，Negamax 虽然最慢，总分却是最高的；先手优势也确实明显，Negamax 执黑拿到 98.5 %，执白只有 71.3 %——这正是策梅洛定理在不设补偿规则的五子棋里的表现。

## 项目结构

```
AI五子棋/
├── main.py                     # 程序入口
├── AI/
│   ├── ai_random.py            # 随机算法
│   ├── ai_rating.py            # 贪心评分
│   ├── ai_negamax.py           # Negamax + Alpha-Beta
│   ├── ai_mcts.py              # 蒙特卡洛树搜索
│   ├── ai_dqn.py               # DQN 推理
│   └── ai_dqn_train.py         # DQN 两阶段训练
├── UI/
│   ├── interface.py            # 主窗口
│   ├── board.py                # 棋盘控件、规则判定、AI 回合调度
│   ├── button.py               # 控制面板、计时器、比分
│   └── API.py                  # 算法注册与调度
├── scripts/
│   ├── tournament.py           # 循环赛运行器
│   ├── tournament_analyze.py   # 热力图与统计
│   └── print_pairwise.py       # 终端打印两两矩阵
├── results/                    # 锦标赛产出
├── models/                     # 训练权重（不入库）
├── asset/
│   ├── image/                  # 图标与截图
│   └── design/                 # 手绘稿、CAD 草图
├── docs/
│   └── 开发说明.MD              # 详细开发说明
└── license
```

## 环境要求

Python 3.10 及以上（开发环境为 3.12），需有桌面环境。

```bash
pip install -r requirements.txt
```

或者直接执行：`pip install PySide6 numpy torch numba matplotlib`。

## 运行游戏

必须在项目根目录运行，`main.py` 要从这里导入 `UI` 包：

```bash
python main.py
```

## 操作说明

1. 分别选择黑棋、白棋各自的执棋方。下拉菜单里有「玩家」和五种 AI 算法，所以人机、双人、AI 互弈都可以。
2. 点击「开始游戏」。黑棋先行，点击交叉点落子。
3. 开局后计时器开始计时，每局结束归零；比分左侧累计黑棋胜场，右侧累计白棋胜场。
4. 随时可以点「重新开始」清空棋盘、计时和比分。

## 训练 DQN

```bash
python -m AI.ai_dqn_train
```

训练分两个阶段：先在 Negamax 的落子上做模仿学习预训练，再做自我对弈的 DQN 微调。权重保存到 `models/dqn_model.pt`，该文件不入库。

如果这个文件不存在，引擎只会打印一句提示，然后用随机初始化的权重落子。也就是说，刚克隆下来的仓库里，「强化学习」这个对手比上表数据要弱得多，除非你自己先训练一遍。

## 复现锦标赛

```bash
python scripts/tournament.py          # 1000 局 -> results/tournament_results.json（支持断点续跑）
python scripts/tournament_analyze.py  # 热力图与统计 -> results/
python scripts/print_pairwise.py      # 在终端打印六张两两矩阵
```

`tournament.py` 每五局存一次盘，中断后重跑会接着上次的进度继续。

## 已知不足

- MCTS 与 DQN 是五种算法里最弱的两个。MCTS 与贪心评分基本持平，DQN 即便训练了 400 局自我对弈，负场仍多于胜场。
- 这里是无禁手的自由五子棋，三三、四四、长连对黑棋都是合法的。
- 无禁手五子棋在理论上先手必胜，本项目没有实现交换、开局限制之类的补偿规则。

## 详细文档

内容选择、考虑过又放弃的禁手规则、策梅洛定理、界面设计以及各算法的完整推导，见 [docs/开发说明.MD](docs/开发说明.MD)。

## 许可协议

MIT，详见 [license](license)。

---

[返回顶部](#ai-五子棋) · [English](README.MD)
