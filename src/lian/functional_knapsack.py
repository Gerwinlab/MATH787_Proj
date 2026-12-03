import math
from dataclasses import dataclass

from src.lian.smawk import ConcaveMinima


@dataclass(frozen=True)
class Node:
    x: float
    y: float

@dataclass(frozen=True)
class Sequence:
    nodes: tuple[Node, ...]

@dataclass(frozen=True)
class Segment:
    x0: float
    x1: float
    y: float

@dataclass(frozen=True)
class StepFunction:
    segments: tuple[Segment, ...]

"""
def min_plus_conv_concave(a, b, rows, columns):
    def matrix(i, j):
        if j < 0 or j >= len(a) or (i - j) < 0 or (i - j) >= len(b):
            return float("inf")
        return a[j] + b[i - j]
    return ConcaveMinima(columns, rows, matrix)

def max_plus_conv_concave(a, b, rows, columns):
    b = [len(b) - 1 - v for v in b]
    def matrix(i, j):
        if j < 0 or j >= len(a) or (i - j) < 0 or (i - j) >= len(b):
            return -float("inf")
        return -a[j] - b[i - j]
    dictionary = ConcaveMinima(columns, rows, matrix)
    new_dict = {}
    for row_index, (value, col_index) in dictionary.items():
        new_dict[row_index] = (-value, len(b) - 1 - col_index)
    return new_dict
"""
def min_plus_conv_pseudo_concave(a, b):
    def matrix(i, j):
        if j < 0 or j >= len(a) or (i - j) < 0 or (i - j) >= len(b):
            return float("inf")
        return a[j] + b[len(b) - 1 - (i - j)]
    dictionary = ConcaveMinima(range(len(a)), range(len(b)), matrix)
    new_dict = {}
    for row_index, (value, col_index) in dictionary.items():
        new_dict[row_index] = (value, len(b) - 1 - col_index)
    return new_dict

def naive_fog(f: StepFunction, g: StepFunction, p: float, B: int) -> StepFunction:
    f_1_nodes = [0 for i in range(B + 1)]
    for segment in f.segments:
        f_1_nodes[int(segment.y/p)] = max(f_1_nodes[int(segment.y/p)], segment.x1)
    highest_seen = 0
    for i, x in enumerate(f_1_nodes):
        highest_seen = max(highest_seen, x)
        f_1_nodes[i] = highest_seen
    
    g_1_nodes = [0 for i in range(B + 1)]
    for segment in g.segments:
        g_1_nodes[int(segment.y)] = max(g_1_nodes[int(segment.y)], segment.x1)
    highest_seen = 0
    for i, x in enumerate(g_1_nodes):
        highest_seen = max(highest_seen, x)
        g_1_nodes[i] = highest_seen

    fog1_nodes = [float("inf") for i in range(B * 2 + 1)]
    for y in range(B * 2 + 1):
        for y2 in range(B + 1):
            if y2 >= 0 and y2 <= B and y - y2 >= 0 and y - y2 <= B:
                fog1_nodes[y] = min(fog1_nodes[y], f_1_nodes[y2] + g_1_nodes[y - y2])
    highest_seen = 0
    for i, x in enumerate(fog1_nodes):
        highest_seen = max(highest_seen, x)
        fog1_nodes[i] = highest_seen

    fog = []
    old_x = 0
    for y, x in enumerate(fog1_nodes):
        if x > old_x:
            fog.append(Segment(old_x, x, p*y))
            old_x = x

    return StepFunction(tuple(fog))

def bounded_fog(f: StepFunction, g: StepFunction, p: float, B: int, remainder: int = 0, limit_to_B: bool = False) -> StepFunction:
    f_1_nodes = [0 for i in range(B + 1)]
    for segment in f.segments:
        f_1_nodes[int(segment.y/p)] = max(f_1_nodes[int(segment.y/p)], segment.x1)
    highest_seen = 0
    for i, x in enumerate(f_1_nodes):
        highest_seen = max(highest_seen, x)
        f_1_nodes[i] = highest_seen
    
    g_1_nodes = [0 for i in range(B + 1)]
    for segment in g.segments:
        g_1_nodes[int(segment.y)] = max(g_1_nodes[int(segment.y)], segment.x1)
    highest_seen = 0
    for i, x in enumerate(g_1_nodes):
        highest_seen = max(highest_seen, x)
        g_1_nodes[i] = highest_seen

    limit = B * 2 + 1
    if limit_to_B:
        limit = B + 1
    fog1_nodes = [0 for i in range(limit)]
    fog1 = min_plus_conv_pseudo_concave(f_1_nodes, g_1_nodes)
    for row, (value, column) in fog1.items():
        if int(row) < limit:
            fog1_nodes[int(row)] = value
    highest_seen = 0
    for i, x in enumerate(fog1_nodes):
        highest_seen = max(highest_seen, x)
        fog1_nodes[i] = highest_seen

    fog = []
    old_x = 0
    for y, x in enumerate(fog1_nodes):
        if x > old_x:
            fog.append(Segment(old_x, x, p*y - remainder))
            old_x = x

    return StepFunction(tuple(fog))

def bounded_fog_inv(f: StepFunction, g: StepFunction, p: float, B: int, remainder: int = 0, limit_to_B: bool = False) -> StepFunction:
    f_1_nodes = [0 for i in range(B + 1)]
    for segment in f.segments:
        f_1_nodes[int(segment.y/p)] = max(f_1_nodes[int(segment.y/p)], segment.x1)
    highest_seen = 0
    for i, x in enumerate(f_1_nodes):
        highest_seen = max(highest_seen, x)
        f_1_nodes[i] = highest_seen
    
    g_1_nodes = [0 for i in range(B + 1)]
    for segment in g.segments:
        g_1_nodes[int(segment.y)] = max(g_1_nodes[int(segment.y)], segment.x1)
    highest_seen = 0
    for i, x in enumerate(g_1_nodes):
        highest_seen = max(highest_seen, x)
        g_1_nodes[i] = highest_seen

    limit = B * 2 + 1
    if limit_to_B:
        limit = B + 1
    fog1_nodes = [0 for i in range(limit)]
    fog1 = min_plus_conv_pseudo_concave(f_1_nodes, g_1_nodes)
    for row, (value, column) in fog1.items():
        if int(row) < limit:
            fog1_nodes[int(row)] = value
    highest_seen = 0
    for i, x in enumerate(fog1_nodes):
        highest_seen = max(highest_seen, x)
        fog1_nodes[i] = highest_seen

    fog = []
    old_x = 0
    for y, x in enumerate(fog1_nodes):
        if x > old_x:
            fog.append(Segment(old_x, x, p*y - remainder))
            old_x = x

    return StepFunction(tuple(fog))

def max_envelope(functions):
    segment_list = []
    for i, step_function in enumerate(functions):
        segment_list.extend(step_function.segments)
    sorted_segments = sorted(segment_list, key = lambda seg: (seg.x0, seg.y))
    old_x = 0
    old_y = 0
    max_x = 0
    fog = []
    for segment in sorted_segments:
        if segment.y > old_y:
            fog.append(Segment(old_x, segment.x0, old_y))
            old_x = segment.x0
            old_y = segment.y
            max_x = max(max_x, segment.x1)
    fog.append(Segment(old_x, max_x, old_y))
    return StepFunction(tuple(fog))

def bounded_fog_p(f: StepFunction, g: StepFunction, p: float, p2: float, B: int) -> StepFunction:
    # split
    multiplier = int(p2 / p)
    step_function_list = [[] for i in range(multiplier)]
    last_x = [0 for i in range(multiplier)]
    last_y = [0 for i in range(multiplier)]
    max_x = 0
    for segment in f.segments:
        index = int((p % p2) / p)
        step_function_list[index].append(Segment(last_x[index], segment.x0, last_y[index]))
        last_x[index] = segment.x1
        last_y[index] = segment.y + (p2 - p * index)
        max_x = max(max_x, segment.x1)
    for i in range(multiplier):
        step_function_list[index].append(Segment(last_x[i], max_x, last_y[i]))
    # evaluate
    hog_list = [[] for i in range(multiplier)]
    for i, segment_list in enumerate(step_function_list):
        hog_list[i] = bounded_fog(StepFunction(segment_list), g, p2, B + 1, p2 - p * i)
    # merge
    return max_envelope(hog_list)

def approx_min_fog_b(f: StepFunction, g: StepFunction, epsilon: float, b: int) -> StepFunction:
    one_over_eps = int(1/epsilon + 0.5)
    p = epsilon * b
    rounded_f_segments = []
    for segment in f.segments:
        rounded_f_segments.append(Segment(segment.x0, segment.x1, min(segment.y - segment.y % p, b)))
    rounded_g_segments = []
    for segment in g.segments:
        rounded_g_segments.append(Segment(segment.x0, segment.x1, min(segment.y - segment.y % p, b)))
    return naive_fog(StepFunction(tuple(rounded_f_segments)), StepFunction(tuple(rounded_g_segments)), p, one_over_eps)

def approx_min_fog_psc_b(f: StepFunction, g: StepFunction, p: float, epsilon: float, b: int) -> StepFunction:
    one_over_eps = int(1/epsilon + 0.5)
    p_uni = epsilon * b
    if p_uni > p:
        p_uni += p/2
        p_uni -= p_uni % p
        rounded_g_segments = []
        for segment in g.segments:
            rounded_g_segments.append(Segment(segment.x0, segment.x1, min(segment.y - segment.y % p_uni, b)))
        g = StepFunction(tuple(rounded_g_segments))
        p = p_uni
    p += p_uni/2
    p -= p % p_uni
    rounded_f_segments = []
    for segment in f.segments:
        rounded_f_segments.append(Segment(segment.x0, segment.x1, min(segment.y - segment.y % p_uni, b)))
    
    return bounded_fog_p(StepFunction(tuple(rounded_f_segments)), g, p_uni, p, one_over_eps)

def approx_fog(f: StepFunction, g: StepFunction, epsilon: float, A: int, B: int) -> StepFunction:
    step_functions = []
    for i in range(int(math.log2(A)), int(math.log2(B)) + 1):
        step_functions.append(approx_min_fog_b(f, g, epsilon, i))
    return max_envelope(step_functions)

def approx_fog_psc(f: StepFunction, g: StepFunction, p: float, epsilon: float, A: int, B: int) -> StepFunction:
    step_functions = []
    for i in range(int(math.log2(A)), int(math.log2(B)) + 1):
        step_functions.append(approx_min_fog_psc_b(f, g, p, epsilon, i))
    return max_envelope(step_functions)

def approx_fofof(f_list: list[StepFunction], epsilon: float, A: int, B: int) -> StepFunction:
    if len(f_list) < 2:
        return f_list[0]
    else:
        split_index = int(len(f_list) / 2)
        f1 = approx_fofof(f_list[:split_index], epsilon, A, B)
        f2 = approx_fofof(f_list[split_index:], epsilon, A, B)
        return approx_fog(f1, f2, epsilon, A, B)

def approx_fofof_psc(f_list: list[StepFunction], p_list: list[float], epsilon: float, A: int, B: int) -> StepFunction:
    func = f_list[0]
    for i in range(1, len(f_list)):
        func = approx_fog_psc(func, f_list[i], p_list[i], epsilon, A, B)
    return func