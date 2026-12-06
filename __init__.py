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

"""Checkers (draughts) against Emkay, by voice.

"Play checkers" - you play white, Emkay plays black. The dark squares are
numbered 1 to 32, so a move is "22 to 18"; for a long capture, say the
squares in between too. Continental rules as played in Denmark (men capture
backwards, kings fly) or English rules. Emkay says its moves - play on the
screen, or on your own board and move Emkay's pieces as it says. Easy,
normal and hard. The game is saved as you go - also for your other devices
with My Emkay. Made for Emkay, works on any OpenVoiceOS."""
from .boardgame import BoardGameSkill, normalize
from .engine import Game, new_game
from .picture import compose


class CheckersSkill(BoardGameSkill):
    WORDS = "checkers.json"
    VOC = "checkers_skill"
    BUS = "checkers"
    URI = "checkers:game"
    ICON = "https://raw.githubusercontent.com/emkay-voice/ovos-skill-checkers/main/icon.png"
    BACKGROUND = "#12161c"
    DEFAULTS = {"pictures": True, "layout": "auto", "rules": "continental"}

    def _choice(self, utterance, key):
        said = f" {normalize(utterance)} "
        for name, spoken in self._words().get(key, {}).items():
            if any(f" {normalize(w)} " in said for w in spoken):
                return name
        return None

    def wants_new(self, utterance):
        return bool(utterance) and bool(self._choice(utterance, "levels") or self._choice(utterance, "variants"))

    def new_game(self, utterance=""):
        rules = self._choice(utterance, "variants") or self.setting("rules")
        rules = rules if rules in ("continental", "english") else "continental"
        return new_game(rules, self._choice(utterance, "levels") or "normal")

    def make_game(self, g):
        return Game(g, self._words())

    def picture(self, game, portrait):
        return compose(game.g, game.words, game.words["title"], portrait=portrait)

    def panel_status(self, g):
        words = self._words()
        you = sum(1 for p in g["board"].values() if p.lower() == "w")
        me = sum(1 for p in g["board"].values() if p.lower() == "b")
        return {"pieces": f"{you} – {me}", "rules_kind": words.get("cp_rules", {}).get(g["rules"], g["rules"])}
