# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-checkers/main/icon.png' card_color='#1E3A8A' width='50' height='50' style='vertical-align:bottom'/> Checkers

**Checkers (draughts) against Emkay, by voice.** The dark squares are numbered 1 to 32, the way
draughts players have always written their games, so a move is just *"22 to 18"*. Danish
(continental) or English rules. Play on the screen – or on your own board, and move Emkay's pieces
as it says. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

<img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-checkers/main/screenshot.png' alt='Checkers on a lying screen' height='300'/> <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-checkers/main/screenshot-portrait.png' alt='Checkers on a standing screen' height='300'/>

## Examples

```
"play checkers"                 "start checkers over"
"22 to 18"    "from 23 to 14 to 7"    "22"
"which pieces can move?"        "what was your move?"     "how many pieces?"
"play an easy checkers"         "play checkers with English rules"
"show the rules"                "help"                    "stop playing"

"spil dam", "22 til 18", "hvilke brikker kan flytte", "hvad var dit træk",
"spil dam med engelske regler", "vis reglerne", "stop spillet"                (Danish)
```

Say only the square a piece stands on, and Emkay tells where it can go. A long capture can be said
with every square on the way; when there is only one way, the first and the last square are enough.

While you play, everything you say goes to the game first – before any other skill – until you
say *stop* or *stop playing* (the game is saved), or a few minutes pass in silence.

## The rules

*"Show the rules"* puts them on the screen as a page of their own, and Emkay reads them. They are on
the skill's page in the control panel too.

```
   Emkay (black)            1   2   3   4
                          5   6   7   8
                            9  10  11  12
                         13  14  15  16
                           17  18  19  20
                         21  22  23  24
                           25  26  27  28
   You (white)           29  30  31  32
```

- You play white and begin. A man moves one square diagonally forward.
- Capturing is compulsory: jump over a piece of the other side to the empty square behind it, and
  keep capturing as long as you can.
- **Danish rules** (the default): men capture backwards too, and a king flies – it moves as far as
  it likes along a diagonal and captures from a distance.
- **English rules**: men capture forward only, and a king moves and captures one square at a time,
  in every direction.
- A man that reaches the far row becomes a king (a capture ends there). The side that cannot move
  loses. Thirty moves with no capture and no man moved is a draw.

Rules for draughts differ from country to country and from family to family, so the rule set is a
setting – and the rules page shows the one you play.

## Emkay's play

Emkay looks ahead with a minimax search (alpha-beta) – just a little on *easy*, five moves on
*normal*, nine on *hard* – within about a second and a half. Compulsory captures are part of the
search, so it sets traps and walks around yours.

## "Play ..." and OCP

OpenVoiceOS lets its media player (OCP) answer every *play ...*. So Checkers is a common play skill
too: when OCP searches for "checkers", the skill answers with the game (`MediaType.GAME`), and OCP
hands it over. When the game ends, OCP is told, so *pause*, *next* and *play* are the music's again.

## Saved as you go

After every move the game is saved – on the device, and with My Emkay for your other devices too.
*Stop playing*, and *play checkers* goes on where you were. *Start checkers over* starts again.

## Pictures

A wooden board with the dark squares numbered, the pieces as glossy discs, kings with a crown. The
last move is drawn as a line, the piece that moved is ringed in gold, and taken pieces are crossed
out – so on a real board you can see what to move. One plain SVG, so it shows on every screen, the
Mark II's too. On a standing screen – Emkay on a phone – the board stands too. No background music.

## Settings

In the control panel (*Checkers*, under Everyday): the game on now or the saved one, start it on
the device, start over, stop – and **Rules** (Danish or English), **Show pictures** and **Layout**
(`auto`, `portrait`, `landscape`).

**Time to think** (`answer_seconds`, 60 seconds): your move is heard without the wake word,
however long you think – the listener's hybrid mode, through [ovos-patient-listening](https://github.com/emkay-voice/ovos-patient-listening). After a quiet while it says "take your time", then "are you
still there?", and then the game waits, saved, for the wake word.

## For developers

The rules and Emkay's play (`engine.py`) are plain Python with no OVOS in it:
`Game(new_game(), words).handle("22 to 18")`. The game is a small dict that is saved as JSON. The
words of each language are in `locale/<lang>/checkers.json`; spoken numbers are in
`spoken_numbers.py`. `boardgame.py` is what every board game of emkay-voice does the same way.

## Languages

Catalan, Danish, Dutch, English, French, Galician, German, Italian, Norwegian (bokmål), Portuguese
(Brazil and Portugal), Spanish, Swedish and Basque. Everything except English and Danish is machine
translated and only loosely read through by a native Dane – corrections are very welcome.

## Category

**Entertainment**

## Tags

#game #boardgame #checkers #draughts #emkay

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-checkers/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
