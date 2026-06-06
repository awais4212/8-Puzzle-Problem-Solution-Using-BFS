from flask import Flask, render_template, request, jsonify
from collections import deque

app = Flask(__name__)

GOAL_STATE = (1, 2, 3, 4, 5, 6, 7, 8, 0)

def get_neighbors(state):
    state = list(state)
    blank = state.index(0)
    row, col = divmod(blank, 3)
    moves = []
    directions = [(-1, 0, 'Up'), (1, 0, 'Down'), (0, -1, 'Left'), (0, 1, 'Right')]
    for dr, dc, direction in directions:
        nr, nc = row + dr, col + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            new_state = state[:]
            neighbor_idx = nr * 3 + nc
            new_state[blank], new_state[neighbor_idx] = new_state[neighbor_idx], new_state[blank]
            moves.append((tuple(new_state), direction))
    return moves

def is_solvable(state):
    tiles = [x for x in state if x != 0]
    inversions = sum(
        1 for i in range(len(tiles))
        for j in range(i + 1, len(tiles))
        if tiles[i] > tiles[j]
    )
    return inversions % 2 == 0

def bfs_full(initial):
    """Standard BFS - returns full solution"""
    initial = tuple(initial)
    if initial == GOAL_STATE:
        return [], 0, 1, [initial]
    queue = deque()
    queue.append((initial, [], [initial]))
    visited = {initial}
    nodes_explored = 0
    while queue:
        state, path, states_path = queue.popleft()
        nodes_explored += 1
        for neighbor, direction in get_neighbors(state):
            if neighbor not in visited:
                new_path = path + [direction]
                new_states = states_path + [neighbor]
                if neighbor == GOAL_STATE:
                    return new_path, len(new_path), nodes_explored, new_states
                visited.add(neighbor)
                queue.append((neighbor, new_path, new_states))
    return None, -1, nodes_explored, []

def get_next_states(state, visited_states):
    """Get all possible next states from current state, marking which are visited"""
    neighbors = get_neighbors(tuple(state))
    result = []
    for neighbor_state, direction in neighbors:
        already_visited = list(neighbor_state) in visited_states
        is_goal = neighbor_state == GOAL_STATE
        result.append({
            'state': list(neighbor_state),
            'move': direction,
            'already_visited': already_visited,
            'is_goal': is_goal
        })
    return result

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/solve', methods=['POST'])
def solve():
    data = request.get_json()
    initial = data.get('initial', [])
    if len(initial) != 9 or set(initial) != set(range(9)):
        return jsonify({'error': 'Invalid puzzle state. Must contain numbers 0-8 exactly once.'}), 400
    if not is_solvable(initial):
        return jsonify({'error': 'This puzzle configuration is not solvable.'}), 400
    result = bfs_full(initial)
    if result[1] == -1:
        return jsonify({'error': 'No solution found.'}), 400
    moves, total_moves, nodes_explored, states_path = result
    return jsonify({
        'moves': moves,
        'total_moves': total_moves,
        'nodes_explored': nodes_explored,
        'states_path': [list(s) for s in states_path],
        'initial': initial,
        'goal': list(GOAL_STATE)
    })

@app.route('/interactive/start', methods=['POST'])
def interactive_start():
    """Start an interactive BFS session"""
    data = request.get_json()
    initial = data.get('initial', [])
    if len(initial) != 9 or set(initial) != set(range(9)):
        return jsonify({'error': 'Invalid puzzle state.'}), 400
    if not is_solvable(initial):
        return jsonify({'error': 'This puzzle configuration is not solvable.'}), 400
    next_states = get_next_states(initial, [initial])
    return jsonify({
        'current_state': initial,
        'next_states': next_states,
        'visited': [initial],
        'path': [],
        'moves': [],
        'step': 0
    })

@app.route('/interactive/step', methods=['POST'])
def interactive_step():
    """Take one interactive step - user picks next state"""
    data = request.get_json()
    chosen_state = data.get('chosen_state', [])
    visited = data.get('visited', [])
    path = data.get('path', [])
    moves = data.get('moves', [])
    chosen_move = data.get('chosen_move', '')

    visited = visited + [chosen_state]
    path = path + [chosen_state]
    moves = moves + [chosen_move]

    is_goal = chosen_state == list(GOAL_STATE)

    if is_goal:
        return jsonify({
            'current_state': chosen_state,
            'next_states': [],
            'visited': visited,
            'path': path,
            'moves': moves,
            'step': len(moves),
            'solved': True
        })

    next_states = get_next_states(chosen_state, visited)
    return jsonify({
        'current_state': chosen_state,
        'next_states': next_states,
        'visited': visited,
        'path': path,
        'moves': moves,
        'step': len(moves),
        'solved': False
    })

if __name__ == '__main__':
    app.run(debug=True)
