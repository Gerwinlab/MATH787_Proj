import math
from dataclasses import dataclass

from src.lian.smawk import ConcaveMinima


@dataclass(frozen=True)
class Points:
    points: dict


def min_plus_conv_pseudo_concave(f, g, B, p):
    def matrix(y1, y):
        if y < 0 or y > B or (y1 - y) < 0 or (y1 - y) > B:
            return float("inf")
        return f[y] + g[y1 - y]
    dictionary = ConcaveMinima(range(0, B * 2 + 1, p), range(0, B + 1, p), matrix)
    new_dict = {}
    for row_index, (value, col_index) in dictionary.items():
        new_dict[B * 2 - row_index] = value
    return new_dict

def max_plus_conv_pseudo_convex(f, g, B, p):
    def matrix(y1, y):
        if y < 0 or y > B or (y1 - y) < 0 or (y1 - y) > B:
            return float("inf")
        return -(f[y] + g[y1 - y])
    dictionary = ConcaveMinima(range(0, B * 2 + 1, p), range(0, B + 1, p), matrix)
    new_dict = {}
    for row_index, (value, col_index) in dictionary.items():
        new_dict[B * 2 - row_index] = -value
    return new_dict

def clean_points(points: dict, bound: int | None = None) -> dict:
    sortedPoints = dict(sorted(points))
    pointsToRemove = []
    minSeen = float("inf")
    for (y, x) in reversed(sortedPoints.items()):
        if x < minSeen:
            minSeen = x
            if bound is not None and y > bound:
                pointsToRemove.append(y)
        else:
            pointsToRemove.append(y)
    for y in pointsToRemove:
        del sortedPoints[y]
    return sortedPoints

def clean_points_inv(points: dict, bound: int | None = None) -> dict:
    sortedPoints = dict(sorted(points))
    pointsToRemove = []
    maxSeen = -float("inf")
    for (y, x) in sortedPoints.items():
        if x > maxSeen:
            maxSeen = x
            if bound is not None and y > bound:
                pointsToRemove.append(y)
        else:
            pointsToRemove.append(y)
    for y in pointsToRemove:
        del sortedPoints[y]
    return sortedPoints

def naive_fog(f: Points, g: Points, p: float, B: int) -> Points:
    newPoints = {}
    for (y1, x1) in f.points.items():
        for (y2, x2) in g.points.items():
            newPoints[y1 + y2] = newPoints[y1 + y2] if y1 + y2 \
                in newPoints and x1 + x2 > newPoints[y1 + y2] else x1 + x2
    return Points(clean_points(newPoints, B))

# Lemma 2
def bounded_fog(f: Points, g: Points, p: int, B: int, remainder: int = 0, limit_to_B: bool = False) -> Points:
    full_f = {}
    last = 0
    for y in range(0, B + 1, p):
        full_f[y] = f.points.get(y) if y in f.points else last
        last = full_f[y]
    full_g = {}
    last = 0
    for y in range(0, B + 1, p):
        full_g[y] = g.points.get(y) if y in g.points else last
        last = full_g[y]
    newPoints = min_plus_conv_pseudo_concave(f.points, g.points, B, p)
    
    return Points(clean_points(newPoints, B if limit_to_B else None))

def bounded_fog_inv(f: Points, g: Points, p: int, B: int, remainder: int = 0, limit_to_B: bool = False) -> Points:
    full_f = {}
    last = 0
    for y in range(0, B + 1, p):
        full_f[y] = f.points.get(y) if y in f.points else last
        last = full_f[y]
    full_g = {}
    last = 0
    for y in range(0, B + 1, p):
        full_g[y] = g.points.get(y) if y in g.points else last
        last = full_g[y]
    newPoints = max_plus_conv_pseudo_convex(f.points, g.points, B, p)
    
    return Points(clean_points_inv(newPoints, B if limit_to_B else None))

def max_envelope(functions: list[Points]):
    main_dict = {}
    for points in functions:
        for (y, x) in points.points.items():
            main_dict[y] = main_dict[y] if y \
                in main_dict and x > main_dict[y] else x
    
    return Points(clean_points(main_dict))

def bounded_fog_p(f: Points, g: Points, p: int, p2: int, B: int) -> Points:
    # split
    point_list = {}
    for (y, x) in f.points.items():
        index = y % p2
        if index not in point_list:
            point_list[index] = {}
        point_list[index][y - index] = x
    # evaluate
    hog_dict = {}
    for (offset, points) in point_list.items():
        hog_dict[offset] = bounded_fog(Points(points), g, p2, B)
    new_dict = {}
    for (offset, points) in hog_dict.items():
        for (y, x) in points.points.items():
            new_dict[y + offset] = x
    return Points(clean_points(new_dict, B))

def approx_min_fog_b(f: Points, g: Points, epsilon: float, b: int) -> Points:
    p: int = int(epsilon * b)
    fr = {}
    gr = {}
    for (y, x) in f.points.items():
        index = min(y - y % p, b)
        fr[index] = fr[index] if index in fr and x > fr[index] else x
    for (y, x) in g.points.items():
        index = min(y - y % p, b)
        gr[index] = gr[index] if index in gr and x > gr[index] else x
    return naive_fog(Points(fr), Points(gr), p, b)

def approx_min_fog_psc_b(f: Points, g: Points, p: int, epsilon: float, b: int) -> Points:
    p_uni = int(epsilon * b)
    gr = g.points
    if p_uni > p:
        p_uni += int(p/2)
        p_uni -= p_uni % p
        gr = {}
        for (y, x) in g.points.items():
            index = min(y - y % p, b)
            gr[index] = gr[index] if index in gr and x > gr[index] else x
        p = p_uni
    p += int(p_uni/2)
    p -= p % p_uni
    fr = {}
    for (y, x) in f.points.items():
        index = min(y - y % p, b)
        fr[index] = fr[index] if index in fr and x > fr[index] else x
    
    return bounded_fog_p(Points(fr), Points(gr), p_uni, p, b)

def approx_fog(f: Points, g: Points, epsilon: float, A: int, B: int) -> Points:
    points = []
    for i in range(int(math.log2(A)), int(math.log2(B)) + 1):
        points.append(approx_min_fog_b(f, g, epsilon, 2 ** i))
    return max_envelope(points)

def approx_fog_psc(f: Points, g: Points, p: int, epsilon: float, A: int, B: int) -> Points:
    points = []
    for i in range(int(math.log2(A)), int(math.log2(B)) + 1):
        points.append(approx_min_fog_psc_b(f, g, p, epsilon, 2 ** i))
    return max_envelope(points)

# Lemma 3(i)
def approx_fofof(f_list: list[Points], epsilon: float, A: int, B: int) -> Points:
    if len(f_list) < 2:
        return f_list[0]
    else:
        split_index = int(len(f_list) / 2)
        f1 = approx_fofof(f_list[:split_index], epsilon, A, B)
        f2 = approx_fofof(f_list[split_index:], epsilon, A, B)
        return approx_fog(f1, f2, epsilon, A, B)

# Lemma 3(ii)
def approx_fofof_psc(f_list: list[Points], p_list: list[int], epsilon: float, A: int, B: int) -> Points:
    func = f_list[0]
    for i in range(1, len(f_list)):
        func = approx_fog_psc(func, f_list[i], p_list[i], epsilon, A, B)
    return func