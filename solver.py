from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict
import heapq
import itertools
import random

State = Tuple[int, ...]  # lenght = 9
GOAL: State = (1,2,3,4,5,6,7,8,0)
GOAL_POS = {v: i for i, v in enumerate(GOAL)}  # value -> index in goal

NEIGHBORS = {
    0: (1,3),      1: (0,2,4),      2: (1,5),
    3: (0,4,6),    4: (1,3,5,7),    5: (2,4,8),
    6: (3,7),      7: (4,6,8),      8: (5,7)
} # graph of where the blank (index of 0) can move in a 3×3 grid

def is_solvable(state: State) -> bool:
    """8-puzzle solvability on 3x3: even number of inversions, ignoring 0."""
    arr = [x for x in state if x != 0]
    inv = 0
    for i in range(len(arr)):
        for j in range(i+1, len(arr)):
            if arr[i] > arr[j]:
                inv += 1
    return inv % 2 == 0

def misplaced_tiles(state: State) -> int:
    return sum(1 for i, v in enumerate(state) if v != 0 and v != GOAL[i])



def manhattan(state: State) -> int:
    dist = 0
    for idx, v in enumerate(state):
        if v == 0: 
            continue
        gi = GOAL_POS[v]
        r1, c1 = divmod(idx, 3)
        r2, c2 = divmod(gi, 3)
        dist += abs(r1 - r2) + abs(c1 - c2)
    return dist

HEURISTICS = {
    "manhattan": manhattan,
    "misplaced": misplaced_tiles
}

def neighbors(state: State) -> List[State]:
    z = state.index(0)
    out = []
    for nb in NEIGHBORS[z]:
        s_list = list(state)
        s_list[z], s_list[nb] = s_list[nb], s_list[z]
        out.append(tuple(s_list))
    return out

@dataclass(order=True)
class Node:
    f: int
    g: int = field(compare=False)
    state: State = field(compare=False)
    parent: Optional[State] = field(compare=False, default=None)

def reconstruct_path(came_from: Dict[State, Optional[State]], goal: State) -> List[State]:
    path = [goal]
    cur = goal
    while came_from[cur] is not None:
        cur = came_from[cur]
        path.append(cur)
    path.reverse()
    return path

def astar(start: State, heuristic: str = "manhattan") -> Dict:
    if heuristic not in HEURISTICS:
        raise ValueError("Unknown heuristic")
    h = HEURISTICS[heuristic]

    if not is_solvable(start):
        return {
            "solvable": False,
            "expanded": 0,
            "cost": None,
            "path": []
        }

    if start == GOAL:
        return {
            "solvable": True,
            "expanded": 0,
            "cost": 0,
            "path": [start]
        }

    open_heap: List[Node] = []
    g_score: Dict[State, int] = {start: 0}
    came_from: Dict[State, Optional[State]] = {start: None}
    counter = itertools.count()  # tie breaker

    f0 = h(start)
    heapq.heappush(open_heap, Node(f0, 0, start, None))
    expanded = 0
    closed: set[State] = set()

    while open_heap:
        cur_node = heapq.heappop(open_heap)
        cur = cur_node.state

        if cur in closed:
            continue

        if cur == GOAL:
            path = reconstruct_path(came_from, cur)
            return {
                "solvable": True,
                "expanded": expanded,
                "cost": len(path) - 1,
                "path": path
            }

        closed.add(cur)
        expanded += 1

        for nb in neighbors(cur):
            tentative_g = g_score[cur] + 1
            if nb in closed and tentative_g >= g_score.get(nb, 10**9):
                continue
            if tentative_g < g_score.get(nb, 10**9):
                came_from[nb] = cur
                g_score[nb] = tentative_g
                f = tentative_g + h(nb)
                # adding a tie breaker so heapq doesn’t compare states
                heapq.heappush(open_heap, Node(f, tentative_g, nb, cur))

    # If here, no path found (shouldn’t happen for solvable states)
    return {
        "solvable": False,
        "expanded": expanded,
        "cost": None,
        "path": []
    }

def parse_state(csv_or_spaces: str) -> State:
    parts = csv_or_spaces.replace(",", " ").split()
    if len(parts) != 9:
        raise ValueError("Provide 9 numbers (0-8) exactly once.")
    nums = tuple(int(x) for x in parts)
    if sorted(nums) != list(range(9)):
        raise ValueError("State must contain digits 0-8 exactly once.")
    return nums

def random_solvable_state(shuffles: int = 50) -> State:
    s = list(GOAL)
    for _ in range(shuffles):
        s = random.choice(neighbors(tuple(s)))
    return tuple(s)
