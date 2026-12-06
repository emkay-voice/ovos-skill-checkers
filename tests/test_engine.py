"""Checkers' rules (both sets), Emkay's play and the game by voice in every language."""
import random

import pytest

from conftest import LANGS, words_for
from ovos_skill_checkers import engine as E
from ovos_skill_checkers.spoken_numbers import words_for as spoken


def board(**pieces):
    return {str(n): p for p, squares in pieces.items() for n in squares}


def test_numbering():
    assert E.rc(1) == (0, 1) and E.rc(4) == (0, 7) and E.rc(5) == (1, 0) and E.rc(32) == (7, 6)
    assert all(E.sq(*E.rc(n)) == n for n in range(1, 33))


def test_opening_moves():
    g = E.new_game()
    opening = sorted(tuple(m[0]) for m in E.moves(g["board"], "w", "continental"))
    assert opening == [(21, 17), (22, 17), (22, 18), (23, 18), (23, 19), (24, 19), (24, 20)]


def test_capture_is_compulsory():
    b = board(w=[22, 29], b=[18])
    ms = E.moves(b, "w", "english")
    assert ms == [([22, 15], [18])]


def test_men_capture_backwards_only_in_continental():
    b = board(w=[15], b=[18])          # black on 18 is behind white 15
    assert E.moves(b, "w", "continental")[0][1] == [18]
    assert not E.moves(b, "w", "english")[0][1]


def test_multi_capture():
    b = board(w=[25], b=[22, 15])
    ms = E.moves(b, "w", "english")
    assert ms == [([25, 18, 11], [22, 15])]


def test_flying_king():
    b = board(W=[29], b=[15])           # 29 - 25 - 22 - 18 - 15 ... is one diagonal
    ms = E.moves(b, "w", "continental")
    assert any(m[1] == [15] for m in ms)
    assert all(m[0][-1] in (11, 8, 4) or not m[1] for m in ms)
    assert not E.moves(b, "w", "english")[0][1]


def test_crowning():
    b = board(w=[5], b=[30])
    after = E.apply(b, "w", ([5, 1], []))
    assert after["1"] == "W"


def test_no_move_loses(words):
    g = E.new_game()
    g["board"] = board(w=[29], b=[25, 22])       # white 29 blocked: 25 is black, and the jump lands on 22
    game = E.Game(g, words)
    assert game._finish_check("w") and g["over"] == "lost"


@pytest.mark.parametrize("rules", ["continental", "english"])
def test_emkay_beats_a_random_player(rules, words):
    for seed in range(2):
        g = E.new_game(rules, seed=seed)
        game = E.Game(g, words)
        rng = random.Random(seed)
        for _ in range(300):
            if g["over"]:
                break
            m = rng.choice(E.moves(g["board"], "w", rules))
            game.handle(" ".join(str(x) for x in m[0]))
        assert g["over"] == "lost", (rules, seed)


def test_moves_by_voice(words):
    g = E.new_game()
    game = E.Game(g, words)
    assert "22" in game.handle("22 to 17") and g["board"].get("17") == "w"
    assert "1" in game.handle("1 to 5") and g["moves"] == 2
    text = game.handle("21")
    assert "17" in text or "can go" in text or "move" in text


def test_must_capture_is_told(words):
    g = E.new_game()
    g["board"] = board(w=[22, 30], b=[18])
    game = E.Game(g, words)
    assert "capture" in game.handle("30 to 26")


@pytest.mark.parametrize("lang", LANGS)
def test_by_voice_in_every_language(lang):
    w = words_for(lang)
    num = spoken(w["lang"])
    g = E.new_game(seed=1)
    game = E.Game(g, w)
    assert game.describe()
    game.handle(f"{num[22][0]} {num[18][0]}")
    assert g["board"].get("18") == "w" or "18" not in g["board"] or g["moves"] == 2, lang
    assert g["moves"] == 2, lang
    for key in ("help", "status_q", "repeat", "hint"):
        assert game.handle(w[key][0]), (lang, key)


def test_numbers_with_case_endings():
    """Basque says a square with its case ending: "22tik 18ra"."""
    g = E.new_game()
    said = E.Game(g, words_for("eu-ES")).handle("22tik 18ra")
    assert "22" in said and g["moves"] == 2
