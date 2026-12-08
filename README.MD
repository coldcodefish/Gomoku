# AI Gomoku

A desktop Gomoku (five-in-a-row) game where a human can play against five different AI engines — and where those engines play a 1000-game round-robin tournament against each other to find out which one is actually the best.

**English** · [中文](zh_README.MD)

Final project for the *Introduction to Artificial Intelligence* course.

---

## Highlights

- 15×15 board, black moves first, five in a row wins (free-style Gomoku, no forbidden moves)
- Human vs AI, AI vs AI, or human vs human — choose either side from a dropdown
- Five engines: random, greedy pattern scoring, Negamax with alpha-beta pruning, MCTS, and a DQN
- Built-in timer and running score
- Tournament tooling: 1000 games, resumable, with pairwise heatmaps and a statistics table

## Screenshots

A narrow win against a search-based engine:

![A narrow win against an AI](asset/image/艰难胜利一局.png)

Pairwise results of the 1000-game tournament:

![Pairwise heatmaps](results/tournament_heatmaps.png)

## AI engines

| UI label (Chinese UI) | Source | Approach |
| --- | --- | --- |
| `随机算法(AI)` | `AI/ai_random.py` | Uniform random legal move — the baseline |
| `贪心评分(AI)` | `AI/ai_rating.py` | Pattern-table scoring for attack and defence; `score = attack × 1.1 + defence` |
| `Negamax搜索(AI)` | `AI/ai_negamax.py` | Iterative-deepening negamax with alpha-beta pruning, depth 6, pattern evaluation, time budget |
| `MCTS(AI)` | `AI/ai_mcts.py` | UCB1 tree search, 600 random rollouts per move |
| `强化学习(AI)` | `AI/ai_dqn.py` | Small CNN over two 15×15 planes, one Q value per intersection |

The Negamax and MCTS engines are JIT-compiled with Numba, so the first move of a session pays a one-off compilation cost.

## Benchmark

Every engine played every other engine 50 times as black and 50 times as white — 1000 games in total, 400 games per engine. Score rate counts a win as 1 and a draw as 0.5.

| Engine | Games | Score rate | As black | As white | Avg. time per move |
| --- | ---: | ---: | ---: | ---: | ---: |
| Negamax | 400 | **84.9 %** | 98.5 % | 71.3 % | 2.28 s |
| 贪心评分 (greedy) | 400 | 63.9 % | 63.3 % | 64.5 % | 0.60 s |
| MCTS | 400 | 63.8 % | 64.3 % | 63.3 % | 0.62 s |
| 强化学习 (DQN) | 400 | 37.5 % | 50.0 % | 25.0 % | 1.71 s |
| 随机 (random) | 400 | 0.0 % | 0.0 % | 0.0 % | 0.11 s |

Two things stand out. Search beats heuristics: Negamax wins 84.9 % overall despite being the slowest. And the first-player advantage is real — Negamax scores 98.5 % as black against 71.3 % as white, which is exactly the imbalance that Zermelo's theorem predicts for a game with no compensation for the second player.

## Project layout

```
AI五子棋/
├── main.py                     # entry point
├── AI/
│   ├── ai_random.py            # random engine
│   ├── ai_rating.py            # greedy pattern scoring
│   ├── ai_negamax.py           # negamax + alpha-beta
│   ├── ai_mcts.py              # Monte Carlo tree search
│   ├── ai_dqn.py               # DQN inference
│   └── ai_dqn_train.py         # two-stage DQN training
├── UI/
│   ├── interface.py            # main window
│   ├── board.py                # board widget, rules, AI turns
│   ├── button.py               # controls, timer, score
│   └── API.py                  # engine registry / dispatcher
├── scripts/
│   ├── tournament.py           # round-robin tournament runner
│   ├── tournament_analyze.py   # heatmaps + statistics
│   └── print_pairwise.py       # print pairwise matrices
├── results/                    # tournament outputs
├── models/                     # trained weights (git-ignored)
├── asset/
│   ├── image/                  # icon and screenshots
│   └── design/                 # sketches, CAD drafts
├── docs/
│   └── 开发说明.MD              # detailed design notes
└── license
```

## Requirements

Python 3.10+ (developed on 3.12) and a desktop environment.

```bash
pip install -r requirements.txt
```

Or explicitly: `pip install PySide6 numpy torch numba matplotlib`.

## Run the game

Run from the repository root — `main.py` imports the `UI` package from there:

```bash
python main.py
```

## How to play

1. Pick the black and the white side. Each dropdown offers 玩家 (human) plus the five engines, so human vs human and AI vs AI also work.
2. Click 开始游戏 (Start). Black moves first; click an intersection to place a stone.
3. The timer starts with the game and resets after each round; the scoreboard counts wins for black on the left and white on the right.
4. Click 重新开始 (Reset) at any time to clear the board, the timer and the score.

## Training the DQN

```bash
python -m AI.ai_dqn_train
```

Training runs in two stages: imitation pretraining on Negamax moves, then DQN self-play fine-tuning. Weights are written to `models/dqn_model.pt`, which is git-ignored.

If that file is missing, the engine prints a warning and plays with randomly initialised weights — so on a fresh clone the 强化学习 opponent is much weaker than the numbers above until you train it yourself.

## Reproducing the tournament

```bash
python scripts/tournament.py          # 1000 games -> results/tournament_results.json (resumable)
python scripts/tournament_analyze.py  # heatmaps + stats -> results/
python scripts/print_pairwise.py      # print the six pairwise matrices to the terminal
```

`tournament.py` checkpoints every five games, so an interrupted run continues where it stopped.

## Known limitations

- MCTS and DQN are the weakest of the five engines here. MCTS is roughly on par with the greedy scorer, and DQN loses more than it wins even at 400 games of self-play training.
- This is free-style Gomoku: no Renju forbidden-move rules, so three-three, four-four and overlines are all legal for black.
- The first player has a theoretical forced win in unrestricted Gomoku, and no swap or opening rule is implemented to compensate.

## Documentation

Detailed Chinese design notes — topic selection, the Renju rules that were considered and dropped, Zermelo's theorem, UI design, and each algorithm: [docs/开发说明.MD](docs/开发说明.MD).

## License

MIT — see [license](license).

---

[Back to top](#ai-gomoku) · [中文版](zh_README.MD)
