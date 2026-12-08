"""AI 算法注册表：按名称延迟加载对应引擎。

这里只保存「名称 -> 模块.函数」的字符串映射，真正的 import 推迟到第一次使用时发生。
这样启动界面只会加载 PySide6，不会连带拉起 torch / numba，冷启动明显更快。
"""
import importlib

# 下拉菜单里的选项名 -> (模块名, 函数名)
AI_ALGORITHMS = {
    "随机算法(AI)": ("AI.ai_random", "get_best_move"),
    "贪心评分(AI)": ("AI.ai_rating", "get_best_move"),
    "Negamax搜索(AI)": ("AI.ai_negamax", "get_best_move"),
    "MCTS(AI)": ("AI.ai_mcts", "get_best_move"),
    "强化学习(AI)": ("AI.ai_dqn", "get_best_move"),
}

# 已加载的引擎函数缓存，避免每次落子都走一遍 import
_ENGINES = {}


def _get_engine(name):
    """按名称加载并缓存引擎函数。

    名字不在注册表里时直接抛 ValueError——宁可报错，也不要静默换成别的算法。
    """
    if name not in AI_ALGORITHMS:
        raise ValueError(
            f"未知的 AI 算法: {name!r}，可选: {', '.join(AI_ALGORITHMS)}"
        )

    if name not in _ENGINES:
        module_name, func_name = AI_ALGORITHMS[name]
        module = importlib.import_module(module_name)
        _ENGINES[name] = getattr(module, func_name)

    return _ENGINES[name]


def get_ai_move(board, ai_color, player_color, algorithm):
    """根据算法名称调用对应的AI函数，返回 (row, col) 或 None"""
    return _get_engine(algorithm)(board, ai_color, player_color)


def get_ai_names():
    """返回所有算法名称列表"""
    return list(AI_ALGORITHMS.keys())
