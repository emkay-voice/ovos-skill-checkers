# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Checkers (draughts) on 8 x 8: the rules and Emkay's play, without speech or pictures.

The 32 dark squares are numbered 1 to 32, row by row from Emkay's side:
1-4 is Emkay's back row, 29-32 yours. You play white and move up the
board (to lower numbers); Emkay plays black.

Two sets of rules:

* "continental" (as played in Denmark and most of Europe): men move one
  square diagonally forward, but capture forward and backward; a king flies
  any distance along a diagonal, and captures from afar.
* "english" (English draughts / American checkers): men move and capture
  forward only; a king moves and captures one square in any direction.

In both, capturing is compulsory, a capture goes on as long as it can (one
whole move), and a man reaching the far row is crowned. No move left loses.
Thirty moves in a row without a capture or a man moving is a draw.

The game is a plain dict (saved as JSON): board {square: "w"/"b"/"W"/"B"},
turn, rules, level, last {path, taken, who}, quiet, moves, over."""
import random
import time

DIRS = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
LEVELS = {"easy": 1, "normal": 5, "hard": 9}
DRAW_AFTER = 30


def rc(n):
    r = (n - 1) // 4
    c = 2 * ((n - 1) % 4) + (1 if r % 2 == 0 else 0)
    return r, c


def sq(r, c):
    if not (0 <= r < 8 and 0 <= c < 8) or (r + c) % 2 == 0:
        return None
    return r * 4 + c // 2 + 1


def new_game(rules="continental", level="normal", seed=None):
    rng = random.Random(seed)
    board = {str(n): "b" for n in range(1, 13)}
    board.update({str(n): "w" for n in range(21, 33)})
    return {"board": board, "turn": "w", "rules": rules, "level": level, "last": None, "quiet": 0,
            "moves": 0, "over": None, "seed": rng.randrange(1 << 30)}


def side_of(piece):
    return piece.lower() if piece else None


def forward(side):
    return -1 if side == "w" else 1


def _captures_from(board, n, piece, rules, taken):
    """Every capture sequence from square n: [(path, taken)], path starting with n."""
    side = side_of(piece)
    king = piece.isupper()
    r, c = rc(n)
    found = []
    for dr, dc in DIRS:
        if not king and rules == "english" and dr != forward(side):
            continue
        if king and rules == "continental":
            k = 1
            while True:                                   # slide to the first piece
                m = sq(r + dr * k, c + dc * k)
                if m is None or str(m) in board:
                    break
                k += 1
            if m is None or m in taken or side_of(board[str(m)]) == side:
                continue
            k += 1
            landings = []
            while True:
                land = sq(r + dr * k, c + dc * k)
                if land is None or (str(land) in board and land != n):
                    break
                landings.append(land)
                k += 1
            for land in landings:
                after = dict(board)
                after.pop(str(n), None)
                after[str(land)] = piece
                more = _captures_from(after, land, piece, rules, taken + [m])
                found += [([n] + p, t) for p, t in more] or [([n, land], taken + [m])]
        else:
            m = sq(r + dr, c + dc)
            land = sq(r + 2 * dr, c + 2 * dc)
            if m is None or land is None or str(m) not in board or m in taken:
                continue
            if side_of(board[str(m)]) == side or (str(land) in board and land != n):
                continue
            after = dict(board)
            after.pop(str(n), None)
            after[str(land)] = piece
            crowned = not king and rc(land)[0] == (0 if side == "w" else 7)
            more = [] if crowned else _captures_from(after, land, piece, rules, taken + [m])
            found += [([n] + p, t) for p, t in more] or [([n, land], taken + [m])]
    return found


def moves(board, side, rules):
    """Every legal move: (path [squares], taken [squares]). Captures are compulsory."""
    captures, plain = [], []
    for key, piece in board.items():
        if side_of(piece) != side:
            continue
        n = int(key)
        captures += _captures_from(board, n, piece, rules, [])
        if captures:
            continue
        r, c = rc(n)
        for dr, dc in DIRS:
            if piece.islower() and dr != forward(side):
                continue
            k = 1
            while True:
                m = sq(r + dr * k, c + dc * k)
                if m is None or str(m) in board:
                    break
                plain.append(([n, m], []))
                if piece.islower() or rules == "english":
                    break
                k += 1
    return captures if captures else plain


def apply(board, side, move):
    path, taken = move
    board = dict(board)
    piece = board.pop(str(path[0]))
    for t in taken:
        board.pop(str(t), None)
    end = path[-1]
    if piece.islower() and rc(end)[0] == (0 if side == "w" else 7):
        piece = piece.upper()
    board[str(end)] = piece
    return board


def other(side):
    return "b" if side == "w" else "w"


# -- Emkay's play ------------------------------------------------------------------------

def _evaluate(board, me):
    score = 0
    for key, piece in board.items():
        r, c = rc(int(key))
        value = 300 if piece.isupper() else 100 + (7 - r if piece == "w" else r) * 4
        value += 3 if 2 <= c <= 5 and 2 <= r <= 5 else 0
        score += value if side_of(piece) == me else -value
    return score


def _search(board, side, me, rules, depth, alpha, beta, deadline):
    options = moves(board, side, rules)
    if not options:
        return -100000 - depth if side == me else 100000 + depth
    if depth <= 0 and not options[0][1]:              # keep going while captures are on
        return _evaluate(board, me)
    if time.time() > deadline:
        return _evaluate(board, me)
    best = -10 ** 9 if side == me else 10 ** 9
    for m in options:
        v = _search(apply(board, side, m), other(side), me, rules, depth - 1, alpha, beta, deadline)
        if side == me:
            best = max(best, v)
            alpha = max(alpha, v)
        else:
            best = min(best, v)
            beta = min(beta, v)
        if alpha >= beta:
            break
    return best


def choose(board, side, rules, level="normal", seed=0, budget=1.5):
    rng = random.Random(seed)
    options = moves(board, side, rules)
    rng.shuffle(options)
    if level == "easy":
        return max(options, key=lambda m: len(m[1]) + rng.random())
    deadline = time.time() + budget
    best = options[0]
    for depth in range(1, LEVELS.get(level, 5) + 1):
        scored = [(_search(apply(board, side, m), other(side), side, rules, depth - 1, -10 ** 9, 10 ** 9, deadline), i)
                  for i, m in enumerate(options)]
        if time.time() > deadline and depth > 1:
            break
        top = max(v for v, _ in scored)
        best = options[rng.choice([i for v, i in scored if v == top])]
    return best


# -- the game by voice -------------------------------------------------------------------

class Game:
    """A game and the words of the language it is played in."""

    def __init__(self, g, words):
        self.g = g
        self.words = words

    def say(self, key, capital=True, **values):
        text = self.words["say"][key]
        if isinstance(text, list):
            text = random.Random(self.g["moves"]).choice(text)
        text = text.format(**values)
        return text[:1].upper() + text[1:] if capital else text

    def _said(self, utterance, key):
        from .spoken_numbers import _normalize
        said = f" {_normalize(utterance)} "
        return any(f" {_normalize(w)} " in said for w in self.words.get(key, []))

    def numbers(self, utterance):
        from .spoken_numbers import numbers_in
        return [n for n in numbers_in(utterance, self.words.get("lang", "en"), top=32) if 1 <= n <= 32]

    def listing(self, items):
        items = [str(i) for i in items]
        if not items:
            return self.say("none", capital=False)
        if len(items) == 1:
            return items[0]
        return self.say("list", capital=False, items=", ".join(items[:-1]), last=items[-1])

    def move_text(self, who, path, taken, crowned):
        key = "i_move" if who == "b" else "you_move"
        text = self.say(key, frm=path[0], to=path[-1], via=" – ".join(str(p) for p in path))
        if taken:
            text += " " + self.say("i_take" if who == "b" else "you_take", squares=self.listing(sorted(taken)), n=len(taken))
        if crowned:
            text += " " + self.say("i_crowned" if who == "b" else "you_crowned")
        return text

    def count(self, side):
        b = self.g["board"]
        return sum(1 for p in b.values() if side_of(p) == side)

    def status(self):
        return self.say("status", you=self.count("w"), me=self.count("b"))

    def prompt(self):
        opts = moves(self.g["board"], "w", self.g["rules"])
        if opts and opts[0][1]:
            return self.say("your_turn_capture")
        return self.say("your_turn")

    def describe(self):
        g = self.g
        if g["moves"] == 0:
            return self.say("rules_" + g["rules"]) + " " + self.prompt()
        text = self.status()
        if g["last"] and g["last"]["who"] == "b":
            text = self.move_text("b", g["last"]["path"], g["last"]["taken"], False) + " " + text
        return text + " " + self.prompt()

    def _finish_check(self, side_to_move):
        g = self.g
        if not moves(g["board"], side_to_move, g["rules"]):
            g["over"] = "lost" if side_to_move == "w" else "won"
            return self.say("you_cannot_move" if side_to_move == "w" else "i_cannot_move")
        if g["quiet"] >= DRAW_AFTER:
            g["over"] = "draw"
            return self.say("draw")
        return None

    def _play(self, side, move):
        g = self.g
        piece = g["board"][str(move[0][0])]
        g["board"] = apply(g["board"], side, move)
        crowned = piece.islower() and g["board"][str(move[0][-1])].isupper()
        g["quiet"] = 0 if (move[1] or piece.islower()) else g["quiet"] + 1
        g["last"] = {"who": side, "path": move[0], "taken": move[1]}
        g["moves"] += 1
        return crowned

    def handle(self, utterance):
        g = self.g
        if self._said(utterance, "help"):
            return self.say("help")
        if self._said(utterance, "status_q"):
            return self.status() + " " + self.prompt()
        if self._said(utterance, "repeat"):
            last = g["last"]
            return (self.move_text(last["who"], last["path"], last["taken"], False) + " " if last else "") + self.prompt()
        if self._said(utterance, "hint"):
            opts = moves(g["board"], "w", g["rules"])
            return self.say("can_move", squares=self.listing(sorted({m[0][0] for m in opts})))
        numbers = self.numbers(utterance)
        # "move a piece from 22 to 18": start at the first number with a piece of yours on it
        for k, n in enumerate(numbers):
            if side_of(g["board"].get(str(n))) == "w":
                numbers = numbers[k:]
                break
        if len(numbers) < 2:
            if len(numbers) == 1:
                n = numbers[0]
                piece = g["board"].get(str(n))
                if side_of(piece) == "w":
                    ends = sorted({m[0][-1] for m in moves(g["board"], "w", g["rules"]) if m[0][0] == n})
                    if not ends:
                        return self.say("cannot_go", frm=n)
                    if len(ends) == 1:
                        numbers = [n, ends[0]]
                    else:
                        return self.say("where_to", frm=n, squares=self.listing(ends))
            if len(numbers) < 2:
                return self.say("say_move")
        frm, to = numbers[0], numbers[-1]
        via = numbers[1:-1]
        piece = g["board"].get(str(frm))
        if side_of(piece) != "w":
            return self.say("not_yours", sq=frm)
        options = [m for m in moves(g["board"], "w", g["rules"]) if m[0][0] == frm and m[0][-1] == to
                   and all(v in m[0] for v in via)]
        if not options:
            legal = moves(g["board"], "w", g["rules"])
            if legal and legal[0][1] and not any(m[0][0] == frm for m in legal):
                return self.say("must_capture", squares=self.listing(sorted({m[0][0] for m in legal})))
            return self.say("illegal", frm=frm, to=to)
        if len({tuple(m[0]) for m in options}) > 1:
            return self.say("which_way", frm=frm, to=to,
                            ways=self.listing(" – ".join(str(p) for p in m[0]) for m in options))
        move = options[0]
        crowned = self._play("w", move)
        text = self.move_text("w", move[0], move[1], crowned)
        end = self._finish_check("b")
        if end:
            return text + " " + end
        reply = choose(g["board"], "b", g["rules"], g["level"], seed=g["seed"] + g["moves"])
        crowned = self._play("b", reply)
        text += " " + self.move_text("b", reply[0], reply[1], crowned)
        end = self._finish_check("w")
        if end:
            return text + " " + end
        return text + " " + self.prompt()
