#!/usr/bin/env python3
"""Figures for posts/pq-dc-strawman.md: the post's seven ideas in six figures, the last of which puts them together.

Run from anywhere:
    python3 posts/charts/strawman_figures.py          ->  strawman-*.svg next to this script
    python3 posts/charts/strawman_figures.py --png    ->  the SVGs, and a PNG of each at twice the size
Python 3 standard library only, and a second run writes the same SVG bytes. --png needs Chrome or Chromium: it takes
the binary named in $CHROME, or the first of chromium, chromium-browser, google-chrome and chrome on the path. The post
embeds the PNGs, since GitHub and HackMD do not load the fonts inside an SVG.

Drawn on 2026-12-08 for the post that Yann outlined that day
(research/strawman/post-outline-as-sent.md, quoted below as "P L<n>"): "For each new idea, add a visualization,
building up a complete picture at the end." (P L21). Later that day he added, in the thread: "Some ideas might be
small enough to not warrant a own picture, or might simply be an add on to a previous visual", and "I think the style
in the mumbai slides is better". So idea 2 is an add-on to idea 1's figure, idea 5 has no figure of its own, the
last figure shows all seven, and the style is that of his Mumbai decks. His comments on the post's draft, the same
day, are quoted below as "C": they reshaped the figures of ideas 1 to 4 and asked for the one of idea 6.

Style: personal/yann/mumbai-dc-networking-bls.html and mumbai-dc-intro.html. Cream pages, Poppins (inlined from
fonts/poppins.css), solid rounded blocks with their label inside, and the decks' colours with the decks' meaning:
votes indigo, aggregation orange, blocks gold. Teal is what the fast path adds, and the line a figure concludes with.
Lighter tints are the same thing at rest or on the network. One palette, with no dark variant, as in the decks. Each
figure carries the numbers of its ideas in badges, and the last figure repeats the badges where each idea sits. Each
<desc> states every number its figure shows. Numbers are at 1,000,000 validators, 32-slot rounds and 12 s slots.

Each figure is drawn in named parts, the groups with data-part in the SVG. The post's figures show all of them.
strawman_deck.py builds the slides of personal/yann/2026-12-08-pq-dc-strawman.html from the same parts, cropped and
revealed step by step, so the deck and the post show the same drawings.

Sources, by figure. "RL" is research/strawman/results/round-length.md, "README" is research/strawman/README.md.

strawman-round.svg, ideas 1 and 2. One cohort per slot, 31,250 of 1,000,000 validators, in rounds of 32 slots (RL
  section 1). Heights: RL sections 5 and 8, with the reference's source rule and votes included 3 slots after their
  own. A height needs 23 cohorts at 95 % participation (2/3 of 32 slots' votes). A height opened in the block of slot
  1 is first voted for by the cohort of slot 2; the 23rd cohort from there, slot 24's, is in the block of slot 27: 26
  slots per height. The figure concludes with that alone. C: "Only keep the first part of the green sentece", and of
  the line that compared 13 minutes with Gasper's 16: "remove the last sentence, its' wrong".
strawman-pipeline.svg, idea 3. RL section 7 and README 3.1, in the order of P L11. Votes go out 6 to 10 s into slot s
  and the leaf aggregators stop collecting at 18 s, so the votes have the 12 s from the support cutoff and each has 8
  to 12 s. The bars are at a staking mini PC's times: a leaf proof of 1,953 signatures, 4 vote subnets into 1 proof,
  in 5.0 s, and a merge of 16 -> 1 in 4.00 s (0.5 s and 0.38 s on the 32-core machine). The merge ends 0.2 s before
  the block of slot s + 3, which leaves the leaf proofs up to 8.8 s to arrive (RL section 7, "One hop instead of
  two"), for a proposer that merges its subnet's leaf proofs itself. C: "the aggregate propagation should take up
  more time" and "overall should end up at the end of the slot". The steps above the bars, also C: "show the 4
  subnets, with aggregates inside them as vertical / horizontal / diagonal symbols", "16->1 should highlight that
  this is done for one of the 4 aggregate subnets", "only 4 selected nodes can propagate the merge (of course anyone
  can merge=", "that proof can already contain all attestations of the slot in the good case", and of the voluntary
  merge of 4 -> 1: "that's only for the global topic, that comes after slot s+3", "off the critical path, perhaps in
  pale colors". PQ Gasper: ethereum/consensus-specs, branch pq at c8608e5, as in
  assets/overview/generate_figures.py: votes due at 3.0 s, cutoffs at 4.8 to 6.6 s, 2.4 s to prove. The proposer's
  last merge, with the previous slot's head votes (README 3.1), is left out.
strawman-weave.svg, idea 4. The 64 vote subnets as a 4 x 4 x 4 cube, drawn once per aggregation subnet with the 16
  lines that the subnet cuts it into (C: "for each subnet show the 3D cube, and highlight / circle all the respective
  aggregations"). The four directions are CUBE_DIRECTIONS of
  research/pq-aggregation/dispersed-assignment/sim/dispersal.py, (0, 0, 1), (0, 1, 0), (1, 0, 0) and (1, 1, 1),
  coordinates mod 4. Two lines of different directions share at most one subnet. Aggregators to silence before a
  third of a slot's votes have no proof left: 37 woven, 24 aligned (RL section 7; research/strawman/results/tree.txt
  section 4). A leaf aggregator proves 4 vote subnets, 1,953 signatures.
strawman-voluntary.svg, idea 6. C: "create a visual here also, with some aggregates being multiple layers". One
  aggregation subnet's cube four times, with what one aggregator proves: its line, one more vote subnet, a second
  line, and two whole layers. The odds under the first three are those of
  posts/pq-gasper-multi-subnet-aggregation.md, "With voluntary additions", computed for PQ Gasper's aggregators. The
  layers have no figure: nothing was computed for them.
strawman-fast-path.svg, idea 7. P L15 to L18, and Yann's reply of 2026-12-08 in the thread, which withdrew 7b: "Votes
  can still be included 32 slots earlier, but they will also get rewarded 32 slots late. Perhaps we say reward goes
  to validator as soon as included, but reward to proposer only in its first assinged slot?" The first assigned slot
  is read as the slot in which the vote is due, 3 slots after its cohort's. Heights on the fast path: RL section 8,
  with 70 % of the stake voting once per height: a height every 2 slots and 54 s from a block to finality if the
  votes are includable 4 s after the support cutoff, every 3 slots and 84 s if they need 16 s. The regular path: 26
  slots per height.
strawman-complete.svg, all seven. The figures above as its parts, with two add-ons: a voluntary addition to a leaf
  aggregator's line (idea 6, P L14), and the byte cap on the block's bitfields (idea 5, P L13; its numbers are a
  table in the post, from the last section of research/strawman/results/tree.txt).
"""

import itertools
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent
FONT = "'Poppins', 'Avenir Next', system-ui, sans-serif"
FACES = re.sub(r"/\*.*?\*/\s*", "", (OUT / "fonts" / "poppins.css").read_text(encoding="utf-8"), flags=re.S).strip()
WIDTH, PAD = 760, 28

# The Mumbai decks' colours, with their meaning
C = dict(paper="#FAF7F3", ink="#36364C", title="#06038D", muted="#6E6C80", hair="#E3DACA", dark="#15132B",
         white="#FFFFFF",
         vote="#2D2998", vote2="#8E8AC6", vote3="#D9D6EE",       # votes; a later cohort's; at rest
         agg="#FC8833", agg2="#FDBA8C", agg3="#FEDCC2",          # proving or merging; a later cohort's; proofs spreading
         block="#F7B733",
         fast="#07C3A6", fast2="#BFEEE6", fastink="#00796A",     # the fast path, and a figure's conclusion
         sand="#E3DACA", sand2="#BDB7A8")                        # today's beacon chain, as a quiet reference

SLOT = 12.0                  # seconds
V = 1_000_000                # validators
ROUND = 32                   # slots
K = 3                        # a cohort is in the block k slots after its own
P = 0.95                     # participation
VOTE_SUBNETS, AGG_SUBNETS, LEAVES = 64, 4, 16
LEAF_SIGNATURES = 1_953      # 4 vote subnets of 488 votes
TO_FINAL = 774               # s from a block to finality on the regular path at 95 %, as a mean over blocks
FAST_HEIGHT, FAST = (2, 3), (54, 84)          # the fast path: slots per height, s from a block to finality
FAST_SHARE = 70              # % of the stake voting once per height, for those
EARLY = LATE = 32            # slots before and after the slot it is due in, in which a vote is includable and paid
SILENCED = {"woven": 37, "aligned": 24}


# ---------------------------------------------------------------------------------------------------------- drawing
def n(v):
    """A coordinate, at most two decimals."""
    return f"{v:.2f}".rstrip("0").rstrip(".")


def est(s, size=12, weight=400):
    """A rough width of a line set in Poppins, to check that a label fits its block and to space a row of labels:
    letters by class, in em, measured on renders of these figures."""
    def em(ch):
        if ch in "il.,:;|!'":
            return 0.26
        if ch in "jtfr ()":
            return 0.37 if ch != " " else 0.28
        if ch in "mw":
            return 0.90
        if ch in "MW%→":
            return 0.88
        if ch == "/":
            return 0.45
        return 0.70 if ch.isupper() else 0.60
    return sum(em(ch) for ch in s) * size * {400: 1.0, 500: 1.02, 600: 1.05, 700: 1.08, 800: 1.12}[weight]


def text(x, y, s, size=12, fill="ink", weight=400, anchor="start"):
    w = f' font-weight="{weight}"' if weight != 400 else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'<text x="{n(x)}" y="{n(y)}" font-size="{size}"{w}{a} fill="{C[fill]}">{escape(s)}</text>'


def rich(x, y, parts, size=12, anchor="start"):
    """One line in several colours and weights: parts are (string, colour, weight)."""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    spans = "".join(f'<tspan{f" font-weight={chr(34)}{w}{chr(34)}" if w != 400 else ""} fill="{C[c]}">{escape(s)}</tspan>'
                    for s, c, w in parts)
    return f'<text x="{n(x)}" y="{n(y)}" font-size="{size}"{a}>{spans}</text>'


def line(x1, y1, x2, y2, stroke="hair", width=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{C[stroke]}" '
            f'stroke-width="{width}"{d}/>')


def rect(x, y, w, h, fill=None, stroke=None, sw=1.5, rx=3, dash=None, opacity=None):
    f = f'fill="{C[fill]}"' if fill else 'fill="none"'
    s = f' stroke="{C[stroke]}" stroke-width="{sw}"' if stroke else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' fill-opacity="{opacity}"' if opacity else ""
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{rx}" {f}{s}{d}{o}/>'


def circle(x, y, r, fill):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{C[fill]}"/>'


def path(d, stroke, width=1.25):
    return f'<path d="{d}" fill="none" stroke="{C[stroke]}" stroke-width="{width}"/>'


def head(x, y, dx, dy, colour, size=6):
    """An arrowhead with its tip at (x, y), pointing along (dx, dy)."""
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    bx, by, px, py = x - ux * size, y - uy * size, -uy * size * 0.45, ux * size * 0.45
    return f'<polygon points="{n(x)},{n(y)} {n(bx + px)},{n(by + py)} {n(bx - px)},{n(by - py)}" fill="{C[colour]}"/>'


def arrow(x1, y1, x2, y2, colour, width=1.25, size=6):
    """A straight arrow whose tip is at (x2, y2)."""
    d = math.hypot(x2 - x1, y2 - y1)
    ex, ey = x2 - (x2 - x1) / d * (size - 1), y2 - (y2 - y1) / d * (size - 1)
    return line(x1, y1, ex, ey, colour, width) + head(x2, y2, x2 - x1, y2 - y1, colour, size)


def block(x, y, w, h, fill, label=None, ink="white", size=11.5, weight=600, rx=3, **kw):
    """A solid rounded block with its label inside, as in the decks. The label has to fit."""
    out = [rect(x, y, w, h, fill, rx=rx, **kw)]
    if label:
        assert est(label, size, weight) <= w - 4, f"label too wide for its block: {label!r} in {w:.0f} px"
        out.append(text(x + w / 2, y + h / 2 + size * 0.36, label, size, ink, weight, "middle"))
    return out


def badge(x, y, number):
    """An idea's number in a filled circle centred on (x, y)."""
    return circle(x, y, 9.5, "title") + text(x, y + 4.2, str(number), 11.5, "white", 600, "middle")


def title(numbers, s, y=40):
    """A figure's heading: the badges of the ideas it shows, and one line."""
    numbers = numbers if isinstance(numbers, tuple) else (numbers,)
    out = [badge(PAD + 9.5 + i * 22, y - 5.5, k) for i, k in enumerate(numbers)]
    return out + [text(PAD + len(numbers) * 22 + 4, y, s, 16, "title", 800)]


def on_paper(x, y, s, size=11.5, fill="muted", weight=400):
    """A line of text on a strip of paper, where it would otherwise cross a guide line."""
    return [rect(x - 3, y - size, est(s, size, weight) + 8, size + 5, "paper", rx=0), text(x, y, s, size, fill, weight)]


def conclusion(x, y, s, more=None):
    """The line a figure concludes with, in the decks' teal, and an optional quieter line under it."""
    out = [text(x, y, s, 13, "fastink", 600)]
    if more:
        out.append(text(x, y + 18, more, 11.5, "muted"))
    return out


def legend(x, y, kinds):
    """A key that ends at x on the baseline y, as on the decks: a small square and a word for each kind."""
    words = {"vote": "votes", "agg": "aggregation", "block": "block", "fast": "fast path"}
    out = []
    for kind in reversed(kinds):
        x -= est(words[kind], 11) + 2
        out.append(text(x, y, words[kind], 11, "muted"))
        x -= 15
        out.append(rect(x, y - 9, 10, 10, kind, rx=2))
        x -= 14
    return out


def svg(height, name, desc, body):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {n(height)}" width="{WIDTH}" '
        f'height="{n(height)}" role="img" aria-labelledby="t d" font-family="{FONT}">',
        f'<title id="t">{escape(name)}</title>',
        f'<desc id="d">{escape(desc)}</desc>',
        f"<style>{FACES}</style>",
        f'<rect width="{WIDTH}" height="{n(height)}" rx="14" fill="{C["paper"]}"/>',
        *body,
        "</svg>",
        "",
    ])


def part(name, y0, y1, elements):
    """A named part of a figure, with the range of y that it takes. A figure shows all of its parts. The deck that
    strawman_deck.py builds picks parts, crops to them and reveals them step by step."""
    return [f'<g data-part="{name}" data-y="{n(y0)} {n(y1)}">', *elements, "</g>"]


# ------------------------------------------------------------------------------------------------- the round's strip
X0, W = 96, 18               # the left edge of slot 1 and a slot's width, in the figures that show the round


def centre(slot):
    """The middle of a slot, where its cohort's votes are drawn."""
    return X0 + (slot - 0.5) * W


def start(slot):
    """The start of a slot, where its block is."""
    return X0 + (slot - 1) * W


def round_rows(by, vy, slots_shown, opens):
    """The round as the decks draw it, as (blocks, votes): a gold square per block at the start of its slot, with the
    block that opens the next height outlined, and an indigo square per cohort in the middle of its slot."""
    blocks = [text(PAD, by + 10, "blocks", 11.5, "muted")]
    for slot in range(1, slots_shown + 1):
        x = start(slot)
        blocks.append(rect(x - 7, by - 1, 14, 14, "block", "title", 2) if slot == opens
                      else rect(x - 6, by, 12, 12, "block", rx=2))
    votes = [text(PAD, vy + 10, "votes", 11.5, "muted")]
    votes += [rect(centre(slot) - 6, vy, 12, 12, "vote", rx=2) for slot in range(1, ROUND + 1)]
    return blocks, votes


def into_block(slot, by, vy):
    """A cohort's way from its votes into the block K slots later."""
    sx, ex, sy, ey = centre(slot), start(slot + K), vy - 2, by + 15
    return [path(f"M{n(sx)},{n(sy)} C{n(sx)},{n(sy - 13)} {n(ex)},{n(ey + 17)} {n(ex)},{n(ey + 5)}", "vote"),
            head(ex, ey, 0, -1, "vote", 5.5)]


def slot_numbers(y):
    return [text(centre(slot), y, f"{slot}", 10.5, "muted", anchor="middle")
            for slot in [1] + list(range(4, ROUND + 1, 4))]


def quorum_slots():
    """The cohorts that make 2/3 at 95 %, and the block that carries the last of them: (first, last, opens)."""
    quorum = math.ceil(ROUND * 2 / 3 / P)             # 23 cohorts
    first = 2                                         # a height opened in the block of slot 1 is voted for from slot 2
    last = first + quorum - 1                         # the 23rd cohort: slot 24
    return first, last, last + K                      # its block: slot 27


# ------------------------------------------------------------------------------- 1 and 2. the round, and its heights
def fig_round():
    cohort = V // ROUND
    first, last, opens = quorum_slots()
    quorum, per_height = last - first + 1, opens - 1
    ry, by, vy = 60, 146, 186
    qx = start(opens)
    blocks, votes = round_rows(by, vy, ROUND + 3, opens)
    body = part("heading", 0, 50, title((1, 2), f"A round of {ROUND} slots, and a height that opens mid-round"))
    # idea 1: the round and its cohorts
    mark = len(body)
    body += block(start(1), ry, ROUND * W, 22, "vote3", f"one round: {ROUND} slots, {ROUND * SLOT / 60:g} minutes",
                  "title")
    body += [badge(start(1) - 16, ry + 11, 1),
             text(start(1), ry + 40, f"one cohort of {cohort:,} validators votes in each slot, so every validator "
                                     f"votes once per round", 11.5, "muted")]
    body += votes + slot_numbers(vy + 27)
    body[mark:] = part("round", ry - 6, vy + 32, body[mark:])
    # idea 2, its add-on: the block that opens the next height
    mark = len(body)
    body += blocks
    body += [line(qx, by - 34, qx, by - 4, "fastink", 1.5), badge(qx + 16, by - 24, 2),
             text(qx - 8, by - 23, "2/3 of the votes on chain:", 12, "fastink", 600, "end"),
             text(qx - 8, by - 8, "this block opens the next height and is its target", 11.5, "muted", anchor="end")]
    for slot in (first, first + 1, first + 2, last):
        body += into_block(slot, by, vy)
    body.append(text(start(K + 5) + 6, vy - 9, f"a cohort's votes are in the block {K} slots later", 11.5, "muted"))
    bx1, bx2, bry = centre(first) - 6, centre(last) + 6, vy + 44
    label = f"{quorum} cohorts at {P * 100:g} % participation: 2/3 of the stake"
    gap = est(label, 11.5) / 2 + 8
    mid = (bx1 + bx2) / 2
    body += [line(bx1, bry, mid - gap, bry, "vote"), line(mid + gap, bry, bx2, bry, "vote"),
             line(bx1, bry - 4, bx1, bry + 4, "vote"), line(bx2, bry - 4, bx2, bry + 4, "vote"),
             text(mid, bry + 4, label, 11.5, "ink", anchor="middle")]
    body[mark:] = part("height", by - 40, bry + 12, body[mark:])

    # rounds against heights, over four heights
    y0 = bry + 30
    shown = 4 * per_height
    mw = (WIDTH - PAD - X0) / shown

    def mx(slot):
        return X0 + (slot - 1) * mw

    mark = len(body)
    body += [text(PAD, y0 + 14, "rounds", 11.5, "muted"), text(PAD, y0 + 40, "heights", 11.5, "muted")]
    for i in range(math.ceil(shown / ROUND)):
        a, b = 1 + i * ROUND, min(1 + (i + 1) * ROUND, shown + 1)
        body += block(mx(a) + 1, y0, mx(b) - mx(a) - 2, 20, "vote3", "round r" if i == 0 else f"r + {i}", "title", 11)
    for i in range(4):
        a, b = 1 + i * per_height, 1 + (i + 1) * per_height
        body += block(mx(a) + 1, y0 + 26, mx(b) - mx(a) - 2, 20, "fast" if i % 2 else "vote",
                      "height h" if i == 0 else f"h + {i}", "dark" if i % 2 else "white", 11)
    cy = y0 + 76
    body += conclusion(PAD, cy, f"A height takes {per_height} slots at {P * 100:g} % participation.")
    body[mark:] = part("float", y0 - 10, cy + 16, body[mark:])

    desc = (f"Idea 1: a round of {ROUND} slots, {ROUND * SLOT / 60:g} minutes. One cohort of {cohort:,} validators "
            f"votes in each slot, so every validator votes once per round. Idea 2, added to the same picture: a row "
            f"of blocks, one at the start of each slot, above the cohorts' votes. Arrows take the votes of the "
            f"cohorts of slots {first} to {first + 2} and {last} into the block {K} slots later. A bracket under the "
            f"cohorts of slots {first} to {last}: {quorum} cohorts at {P * 100:g} % participation are 2/3 of the "
            f"stake. The block of slot {opens} carries the {quorum}rd cohort, so 2/3 of the votes are on chain and "
            f"that block opens the next height and is its target, mid-round. Below, rounds against heights: rounds r "
            f"to r + 3 of {ROUND} "
            f"slots each, over heights h to h + 3 of {per_height} slots each, so heights float against rounds. A "
            f"height takes {per_height} slots at {P * 100:g} % participation.")
    return svg(cy + 22, f"A round of {ROUND} slots: one cohort per slot, and the block where the next height opens",
               desc, body)


# ----------------------------------------------------------------------- the 64 vote subnets, drawn as a cube
DIRECTIONS = ((0, 0, 1), (0, 1, 0), (1, 0, 0), (1, 1, 1))     # dispersal.py's CUBE_DIRECTIONS: (layer, row, column)
NAMES = ("rows", "columns", "layers", "diagonals")
PICK = (1, 1, 1)                                               # the vote subnet that is called out
EXTRA = (1, 2, 2)                                              # a voluntary addition to the aggregate of PICK's row
# A layer's shift to the right and up, in pitches of the grid. Found by a search over shifts: with this one, two lines
# of the same direction stay at least 0.16 pitches apart on screen. With (0.22, 0.19), say, two diagonals coincide.
DEPTH = (0.24, 0.26)


def grid_lines(v):
    """The 16 lines of 4 vote subnets that the direction v cuts the grid into, coordinates mod 4. A line starts at
    its first vote subnet in reading order, so only a diagonal wraps around the grid."""
    seen, out = set(), []
    for q in itertools.product(range(4), repeat=3):
        if q not in seen:
            found = [tuple((q[j] + i * v[j]) % 4 for j in range(3)) for i in range(4)]
            seen.update(found)
            out.append(found)
    return out


def grid_line(point, v):
    """The line of direction v through `point`."""
    return next(found for found in grid_lines(v) if point in found)


def cube_at(q, x, y, pitch):
    """Where the vote subnet q = (layer, row, column) is drawn in a cube whose box starts at (x, y). Layer 0 is in
    front, and every layer behind it is shifted to the right and up."""
    layer, row, col = q
    return x + (col + layer * DEPTH[0]) * pitch, y + (row + (3 - layer) * DEPTH[1]) * pitch


def cube_size(pitch):
    return (3 + 3 * DEPTH[0]) * pitch, (3 + 3 * DEPTH[1]) * pitch


def stroke(points, colour, width):
    """A stroke with round ends through the points. A single point gives a dot."""
    if len(points) == 1:
        return circle(*points[0], width / 2, colour)
    d = "M" + " L".join(f"{n(px)},{n(py)}" for px, py in points)
    return (f'<path d="{d}" fill="none" stroke="{C[colour]}" stroke-width="{n(width)}" stroke-linecap="round" '
            f'stroke-linejoin="round"/>')


def capsule(found, x, y, pitch, colour, width):
    """One aggregation: a rounded stroke through the 4 vote subnets of a line. A step that wraps around the grid is
    not drawn, so a diagonal can come in two or three pieces."""
    runs = [[cube_at(found[0], x, y, pitch)]]
    for a, b in zip(found, found[1:]):
        if all(abs(a[j] - b[j]) <= 1 for j in range(3)):
            runs[-1].append(cube_at(b, x, y, pitch))
        else:
            runs.append([cube_at(b, x, y, pitch)])
    return [stroke(run, colour, width) for run in runs]


def cube(x, y, pitch, pale=(), strong=(), slabs=(), extra=(), pick=None, frame=True, dot=0.05, wide=0.13):
    """The 64 vote subnets as a 4 x 4 x 4 cube of dots, seen from the front and a little from the left and below.
    `pale` lines are what other leaf aggregators prove, `strong` lines what the aggregator shown proves, `extra` are
    single vote subnets it adds, `slabs` are whole layers it proves, drawn as see-through sheets, and `pick` is one
    vote subnet, drawn larger."""
    out, corners, w = [], ((0, 0), (0, 3), (3, 3), (3, 0)), wide * pitch
    if frame:
        for layer in (3, 0):
            points = " ".join("{},{}".format(*map(n, cube_at((layer, r, c), x, y, pitch))) for r, c in corners)
            out.append(f'<polygon points="{points}" fill="none" stroke="{C["sand2"]}" stroke-width="0.75"/>')
        out += [line(*cube_at((0, r, c), x, y, pitch), *cube_at((3, r, c), x, y, pitch), "sand2", 0.75)
                for r, c in corners]

    def behind(found):
        """The layer a line is drawn with: its own, or the last one it reaches if it runs through the layers."""
        return max(q[0] for q in found)

    for layer in (3, 2, 1, 0):                            # from the back layer to the front
        for found in pale:
            if behind(found) == layer:
                out += capsule(found, x, y, pitch, "agg2", w)
        if layer in slabs:
            (ax, ay), (bx, by) = cube_at((layer, 0, 0), x, y, pitch), cube_at((layer, 3, 3), x, y, pitch)
            m = 1.3 * w
            out.append(rect(ax - m, ay - m, bx - ax + 2 * m, by - ay + 2 * m, "agg", "agg", 1.25, rx=m, opacity=0.2))
        for found in strong:
            if behind(found) == layer:
                out += capsule(found, x, y, pitch, "agg", w)
        out += [circle(*cube_at(q, x, y, pitch), w * 1.1, "agg") for q in extra if q[0] == layer]
        out += [circle(*cube_at((layer, r, c), x, y, pitch), dot * pitch * (1.9 if (layer, r, c) == pick else 1),
                       "vote") for r in range(4) for c in range(4)]
    return out


def mark(x, y, length, j, colour="agg", width=1.5):
    """One leaf proof of aggregation subnet j: a short stroke centred on (x, y), in the direction that the subnet's
    lines have in the cube. A row is horizontal, a column vertical, a line through the layers rises to the right,
    and a diagonal falls to the right."""
    dx, dy = ((1, 0), (0, 1), (DEPTH[0], -DEPTH[1]), (1 + DEPTH[0], 1 - DEPTH[1]))[j]
    k = length / 2 / math.hypot(dx, dy)
    return stroke([(x - dx * k, y - dy * k), (x + dx * k, y + dy * k)], colour, width)


def subnet_box(x, y, side, j, state="on"):
    """An aggregation subnet as a box with its 16 leaf proofs in it, each a mark in the subnet's direction. The
    state is "on", "picked" for the subnet whose merge is shown, or "off" for the others next to it."""
    out = [rect(x, y, side, side, "agg3", "agg" if state == "picked" else None, 1.5, rx=4,
                opacity=0.45 if state == "off" else None)]
    step = side / 4.6
    out += [mark(x + side / 2 + (c - 1.5) * step, y + side / 2 + (r - 1.5) * step, step * 0.74, j,
                 "agg2" if state == "off" else "agg") for r in range(4) for c in range(4)]
    return out


# ----------------------------------------------------------------------- 3. the slot structure and aggregation
def bps(v):
    return v * SLOT / 10_000


# PQ Gasper, ethereum/consensus-specs at c8608e5 (branch pq), as in assets/overview/generate_figures.py
VOTE_DUE, CUTOFF, AGGREGATE_DUE, DELAY, AGGREGATORS = bps(2500), bps(4000), bps(6000), bps(500), 4
# PQ-DC strawman, round-length.md section 7
SUPPORT_CUTOFF, SEND, AGG_CUTOFF = bps(5000), 4.0, 18.0
LEAF, MERGE, LAST = 5.0, 4.0, 0.2      # on a staking mini PC: a leaf proof, a merge of 16 -> 1, a last merge of 2
HOP = K * SLOT - LAST - MERGE - (AGG_CUTOFF + LEAF)       # what that leaves the leaf proofs to arrive in
assert abs(HOP - 8.8) < 1e-9, HOP                         # round-length.md section 7, "One hop instead of two"
MERGED = 0                             # the aggregation subnet whose merge is drawn
COLUMNS, TAIL, GAP, TAIL_GAP = (88, 90, 114, 136, 74), (58, 88), 8, 16
STEPS = (("votes", "vote", "white"), ("4 → 1", "agg", "dark"), ("leaf proofs", "agg3", "dark"),
         (f"{LEAVES} → 1", "agg", "dark"), (f"block s + {K}", "block", "dark"))
GLYPH = 58                             # the height of the drawings under the steps
CAPTIONS = ((f"{VOTE_SUBNETS} vote subnets,", "gossip for 12 s"),
            ("a leaf aggregator", "proves 4 of them"),
            ("gossip on the four", "aggregation subnets,", f"{LEAVES} leaf proofs each"),
            ("one aggregation subnet:", f"anyone can merge its {LEAVES},", "4 selected nodes", "propagate the merge"),
            ("all the slot's", "votes, in the", "good case"),
            (f"after slot s + {K}, voluntary:", "the best aggregate,", "for whoever missed it"))


def flow(y, h):
    """One cohort's steps as a row of blocks: the critical path up to the block that includes it and, after that
    block, in pale colours, the voluntary merge and the global topic. Returns (elements, the blocks' left edges,
    their widths)."""
    widths, xs, x = COLUMNS + TAIL, [], PAD
    for i, w in enumerate(widths):
        xs.append(x)
        x += w + (TAIL_GAP if i == len(COLUMNS) - 1 else GAP)
    assert abs(x - GAP - (WIDTH - PAD)) < 1e-9, x
    out = []
    for (label, fill, ink), bx, w in zip(STEPS, xs, widths):
        out += block(bx, y, w, h, fill, label, ink, 12)
    out += [rect(xs[5] + 0.75, y + 0.75, widths[5] - 1.5, h - 1.5, "paper", "agg2", 1.5, dash="5 3"),
            text(xs[5] + widths[5] / 2, y + h / 2 + 4.3, "4 → 1", 12, "muted", 600, "middle")]
    out += block(xs[6], y, widths[6], h, "vote3", "global topic", "muted", 11.5)
    return out, xs, widths


def glyphs(xs, widths, y, extra=False):
    """Under each step of the flow, what it works on: the 64 vote subnets as a cube; the line of 4 that one leaf
    aggregator proves (and a voluntary addition, if asked) and the leaf proof it makes; the 4 aggregation subnets as
    boxes with their 16 leaf proofs, marked in each subnet's direction; the same boxes with one picked out, whose 16
    leaf proofs become a full proof; the block with that proof in it; and, pale, the four full proofs and the best
    aggregate."""
    small, mid = 14, y + GLYPH / 2
    cw, ch = cube_size(small)
    out = cube(xs[0] + (widths[0] - cw) / 2, mid - ch / 2, small, dot=0.075)
    x = xs[1] + (widths[1] - cw - 30) / 2
    out += cube(x, mid - ch / 2, small, strong=[grid_line(PICK, DIRECTIONS[0])], extra=[EXTRA] if extra else (),
                dot=0.075, wide=0.22)
    out += [arrow(x + cw + 5, mid, x + cw + 17, mid, "agg", 1.25, 5), mark(x + cw + 25, mid, 10, 0, "agg", 2.6)]
    side, between = 25, 4
    for col, merging in ((2, False), (3, True)):
        x = xs[col] + (widths[col] - AGG_SUBNETS * side - (AGG_SUBNETS - 1) * between) / 2
        for j in range(AGG_SUBNETS):
            bx = x + j * (side + between)
            out += subnet_box(bx, y, side, j, "on" if not merging else "picked" if j == MERGED else "off")
            if not merging:
                out.append(text(bx + side / 2, y + side + 15, f"{j + 1}", 10, "muted", anchor="middle"))
            elif j == MERGED:
                out += [arrow(bx + side / 2, y + side + 3, bx + side / 2, y + side + 14, "agg", 1.25, 5),
                        rect(bx + side / 2 - 7, y + side + 17, 14, 14, "agg", rx=2.5)]
            else:
                out.append(rect(bx + side / 2 - 7, y + side + 17, 14, 14, "agg3", rx=2.5))
    x = xs[4] + widths[4] / 2
    out += [rect(x - 13, mid - 13, 26, 26, "block", rx=4), rect(x - 7, mid - 7, 14, 14, "agg", rx=2.5)]
    x = (xs[5] + xs[6] + widths[6]) / 2
    out += [rect(x - 46 + i * 13, mid - 5, 10, 10, "agg2", rx=2) for i in range(AGG_SUBNETS)]
    out += [arrow(x + 9, mid, x + 22, mid, "agg2", 1.25, 5), rect(x + 28, mid - 8, 16, 16, "agg2", rx=3)]
    return out


def cohort_bars(shift):
    """A cohort's steps as (t0, t1, kind), for the cohort that votes `shift` seconds later: its votes, the leaf
    proof, the leaf proofs on their way, and the merge."""
    proved = AGG_CUTOFF + LEAF
    steps = [(SUPPORT_CUTOFF, AGG_CUTOFF, "vote"), (AGG_CUTOFF, proved, "agg"), (proved, proved + HOP, "hop"),
             (proved + HOP, proved + HOP + MERGE, "agg")]
    return [(a + shift, b + shift, kind) for a, b, kind in steps]


def fig_pipeline():
    body = part("heading", 0, 50, title(3, "A slot to propagate, a slot to aggregate, and a light way in"))
    fy, fh = 68, 30
    gy = fy + fh + 12                          # what each step works on
    cy = gy + GLYPH + 17                       # the captions
    steps, xs, widths = flow(fy, fh)
    steps += glyphs(xs, widths, gy)
    tail = (xs[5] + xs[6] + widths[6]) / 2
    for mid, room, lines in [(x + w / 2, w, c) for x, w, c in zip(xs, widths, CAPTIONS[:5])] + \
                            [(tail, widths[5] + GAP + widths[6], CAPTIONS[5])]:
        for i, s in enumerate(lines):
            assert est(s, 10.5) * 1.06 <= room + 4, f"caption too wide for its step: {s!r}"
            steps.append(text(mid, cy + i * 13.5, s, 10.5, "muted", anchor="middle"))
    cut = xs[5] - TAIL_GAP / 2
    steps += [line(cut, fy - 16, cut, cy + 46, "sand2", 1, "3 3"),
              text(tail, fy - 8, "off the critical path", 10.5, "muted", anchor="middle")]
    body += part("steps", fy - 22, cy + 52, steps)

    # to scale: one cohort's 36 s, against PQ Gasper's
    span = K * SLOT
    x1 = WIDTH - PAD - 6

    def x(t):
        return X0 + (x1 - X0) * t / span

    def bars(steps, y, h, tints):
        return [rect(x(t0), y, x(min(t1, span)) - x(t0), h, tints[kind], rx=2) for t0, t1, kind in steps if t0 < span]

    sy = cy + 52 + 28
    scale = [text(PAD, sy, "To scale, at a staking mini PC's times", 12, "ink", 600)]
    scale += legend(WIDTH - PAD, sy, ("vote", "agg", "block"))
    gy, dy = sy + 34, sy + 64                  # the tops of PQ Gasper's bar and of PQ-DC's
    rows = [dy + 30, dy + 46]                  # the next two cohorts
    ay = rows[1] + 22                          # the axis
    for i in range(K + 1):
        t = i * SLOT
        scale += [line(x(t), sy + 20, x(t), ay, "hair", 1, "3 3"),
                  text(x(t), sy + 16, "slot s" + (f" + {i}" if i else ""), 10.5, "muted",
                       anchor="end" if i == K else "middle")]
    last = (AGGREGATORS - 1) * DELAY
    scale.append(text(PAD, gy + 13, "PQ Gasper", 11.5, "muted"))
    scale += bars([(VOTE_DUE, CUTOFF + last, "vote"), (CUTOFF + last, AGGREGATE_DUE + last, "agg")], gy, 18,
                  dict(vote="vote2", agg="agg2"))
    scale += on_paper(x(AGGREGATE_DUE + last) + 8, gy + 13,
                      f"{CUTOFF - VOTE_DUE:.1f}–{CUTOFF + last - VOTE_DUE:.1f} s for a vote to reach its aggregators, "
                      f"{AGGREGATE_DUE - CUTOFF:.1f} s to prove")
    proved, block_t = AGG_CUTOFF + LEAF, K * SLOT
    scale.append(text(PAD, dy + 15, "PQ-DC", 11.5, "ink", 600))
    scale += bars(cohort_bars(0), dy, 22, dict(vote="vote", agg="agg", hop="agg3"))
    reach = f"{AGG_CUTOFF - SUPPORT_CUTOFF - SEND:g}–{AGG_CUTOFF - SUPPORT_CUTOFF:g} s for a vote"
    scale += [text((x(SUPPORT_CUTOFF) + x(AGG_CUTOFF)) / 2, dy + 15, reach, 11.5, "white", 600, "middle"),
              text((x(AGG_CUTOFF) + x(proved)) / 2, dy + 15, "4 → 1", 11.5, "dark", 600, "middle"),
              text((x(proved) + x(proved + HOP)) / 2, dy + 15, f"leaf proofs: up to {HOP:g} s", 11.5, "dark", 600,
                   "middle"),
              text((x(proved + HOP) + x(proved + HOP + MERGE)) / 2, dy + 15, f"{LEAVES} → 1", 11.5, "dark", 600,
                   "middle"),
              rect(x(block_t) - 6, dy - 2, 12, 26, "block", rx=3),
              text(x(block_t) + 6, dy - 8, f"in the block of slot s + {K}", 11, "ink", 600, "end")]
    for i, y in enumerate(rows):
        scale += bars(cohort_bars((i + 1) * SLOT), y, 10, dict(vote="vote2", agg="agg2", hop="agg3"))
    scale += on_paper(X0 + 8, rows[1] + 8, "a new cohort every slot: three in flight")
    scale.append(line(X0, ay, x1, ay, "hair"))
    scale += [text(x(t), ay + 15, f"{t}" + (" s" if t == span else ""), 10.5, "muted", anchor="middle")
              for t in range(0, int(span) + 1, 6)]
    body += part("scale", sy - 16, ay + 26, scale)
    fy2 = ay + 50
    body += part("foot", fy2 - 16, fy2 + 32, conclusion(
        PAD, fy2, f"The whole slot is used: {LEAF:g} s to prove, {MERGE:g} s to merge, and up to {HOP:g} s for the "
                  f"leaf proofs to arrive.",
        "For a proposer that merges its subnet's leaf proofs itself. The time for the proofs is a budget, not a "
        "measurement."))

    desc = (f"Top, the steps of one cohort in order, each with a small drawing of what it works on. Votes: the "
            f"{VOTE_SUBNETS} vote subnets, drawn as a cube of dots, gossip for 12 s. 4 to 1: a leaf aggregator "
            f"proves 4 of them, a line of the cube, into one leaf proof. Leaf proofs: gossip on the {AGG_SUBNETS} "
            f"aggregation subnets, {LEAVES} leaf proofs on each; the subnets are four boxes, numbered 1 to 4, and "
            f"the leaf proofs in them are short strokes, horizontal in the first, vertical in the second, rising in "
            f"the third and falling in the fourth, as each subnet's lines run in the cube. {LEAVES} to 1: in one "
            f"aggregation subnet, picked out among the four, anyone may merge its {LEAVES} leaf proofs into one "
            f"full proof, and 4 selected nodes propagate it. The block of slot s + {K}: in the good case that proof "
            f"holds every vote of the slot. After the block, in pale colours and off the critical path: after slot "
            f"s + {K} the four full proofs are merged, 4 to 1 and voluntary, into the best aggregate, which goes "
            f"out on the global topic for whoever missed it. Bottom, to scale, over slots s to s + {K}, 0 to "
            f"{span:g} s. PQ Gasper: {CUTOFF - VOTE_DUE:.1f} to {CUTOFF + last - VOTE_DUE:.1f} s for a vote to "
            f"reach its aggregators, then {AGGREGATE_DUE - CUTOFF:.1f} s to prove. PQ-DC, at a staking mini PC's "
            f"times: votes from {SUPPORT_CUTOFF:g} s to {AGG_CUTOFF:g} s, so each has "
            f"{AGG_CUTOFF - SUPPORT_CUTOFF - SEND:g} to {AGG_CUTOFF - SUPPORT_CUTOFF:g} s; a leaf proof in "
            f"{LEAF:g} s; up to {HOP:g} s for the leaf proofs to arrive; the merge of {LEAVES} to 1 in {MERGE:g} s; "
            f"and the block of slot s + {K} at {block_t:g} s. Two thinner rows show the cohorts of the next two "
            f"slots: a new cohort every slot, three in flight. The whole slot is used: {LEAF:g} s to prove, "
            f"{MERGE:g} s to merge, and up to {HOP:g} s for the leaf proofs to arrive, for a proposer that merges "
            f"its subnet's leaf proofs itself; the time for the proofs is a budget, not a measurement. Votes are "
            f"indigo, aggregation orange, blocks gold.")
    return svg(fy2 + 36, "One cohort's way to the block: a slot to propagate, a slot to aggregate", desc, body)


# ---------------------------------------------------------------------------------------- 4. woven aggregation
BIG = 38                               # the pitch of the cubes that a figure is about


def cube_row(count):
    """`count` cubes of pitch BIG spread over the figure's width: (their left edges, a cube's width and height)."""
    cw, ch = cube_size(BIG)
    gap = (WIDTH - 2 * PAD - count * cw) / (count - 1)
    return [PAD + i * (cw + gap) for i in range(count)], cw, ch


def fig_weave():
    xs, cw, ch = cube_row(AGG_SUBNETS)
    top = 122
    body = part("heading", 0, 50, title(4, "Woven: a vote's four aggregators share only its own subnet"))
    body += part("intro", 46, 84, [
        text(PAD, 60, f"The {VOTE_SUBNETS} vote subnets as a 4 × 4 × 4 cube. Each aggregation subnet cuts it into "
                      f"{LEAVES} lines, along a direction of its own.", 11.5, "muted"),
        text(PAD, 76, "A leaf aggregator proves one line. Dark orange: the four aggregators of the vote subnet that "
                      "is drawn larger.", 11.5, "muted")])
    for j, v in enumerate(DIRECTIONS):
        mine = grid_line(PICK, v)
        body += part(f"grid{j + 1}", top - 30, top + ch + 24, [
            text(xs[j] + cw / 2, top - 14, f"Aggregation subnet {j + 1}", 12, "title", 600, "middle"),
            *cube(xs[j], top, BIG, pale=[found for found in grid_lines(v) if found != mine], strong=[mine],
                  pick=PICK),
            text(xs[j] + cw / 2, top + ch + 17, ("wrapped " if j == 3 else "") + NAMES[j], 11.5, "muted",
                 anchor="middle")])

    # what it buys
    by, label = top + ch + 56, 176
    scale = (WIDTH - 2 * PAD - label - 44) / SILENCED["woven"]
    bars = [text(PAD, by, "Aggregators to silence before a third of a slot's votes have no proof left", 12, "title",
                 600)]
    for i, (name, fill, ink) in enumerate((("aligned, as in PQ Gasper", "vote2", "title"),
                                           ("woven", "fast", "fastink"))):
        y, count = by + 12 + i * 26, SILENCED[name.split(",")[0]]
        bars += [text(PAD + label - 8, y + 13, name, 11.5, "muted", anchor="end"),
                 rect(PAD + label, y, count * scale, 18, fill),
                 text(PAD + label + count * scale + 8, y + 14.5, f"{count}", 16, ink, 800)]
    body += part("bars", by - 18, by + 64, bars)
    fy = by + 96
    body += part("foot", fy - 16, fy + 34, conclusion(
        PAD, fy, "Silence a vote's 4 aggregators, and only its own subnet is lost.",
        "Aligned, the 4 prove the same 4 subnets, and silencing them loses all 4."))

    desc = (f"The {VOTE_SUBNETS} vote subnets as a 4 by 4 by 4 cube of dots, drawn four times, once for each of the "
            f"{AGG_SUBNETS} aggregation subnets. In each cube, {LEAVES} orange strokes join the vote subnets four by "
            f"four: the lines that the subnet's {LEAVES} leaf aggregators prove, {LEAF_SIGNATURES:,} signatures "
            f"each. They run along the rows in aggregation subnet 1, along the columns in 2, through the layers "
            f"from front to back in 3, and along the diagonals in 4, which wrap around the cube and so come in pieces. One vote subnet is "
            f"drawn larger in every cube, and the line through it is dark orange: its four aggregators, one in each "
            f"aggregation subnet, share that vote subnet only. Aggregators to silence before a third of a slot's "
            f"votes have no proof left: {SILENCED['aligned']} when aligned, as in PQ Gasper, {SILENCED['woven']} "
            f"when woven. Silence a vote's 4 aggregators, and only its own subnet is lost; aligned, the 4 prove the "
            f"same 4 subnets, and silencing them loses all 4.")
    return svg(fy + 38, f"Woven aggregation: the {VOTE_SUBNETS} vote subnets as a cube, cut along a different "
                        f"direction in each of the {AGG_SUBNETS} aggregation subnets", desc, body)


# ------------------------------------------------------------------------------------- 6. voluntary aggregation
# A vote left with no honest aggregator when a third of the aggregators are faulty: with the assigned 4 only, if
# every aggregator adds one vote subnet, and if every aggregator adds a line (posts/pq-gasper-multi-subnet-
# aggregation.md, "With voluntary additions": computed for PQ Gasper's aggregators)
ONE_IN = (81, 160, 1_240)


def fig_voluntary():
    xs, cw, ch = cube_row(4)
    top = 122
    rows = grid_lines(DIRECTIONS[0])
    mine, second = grid_line(PICK, DIRECTIONS[0]), grid_line((2, 2, 0), DIRECTIONS[0])
    cases = (("its assignment", "a line of 4 vote subnets", dict(strong=[mine])),
             ("one more vote subnet", "25 % more signatures", dict(strong=[mine], extra=[EXTRA])),
             ("a second line", "twice the load", dict(strong=[mine, second])),
             ("whole layers", "a large operator's node",
              dict(strong=[found for found in rows if found[0][0] in (0, 1)], slabs=(0, 1))))
    ny = top + ch + 54                         # the line that the figures under the cubes belong to
    body = part("heading", 0, 50, title(6, "Voluntary aggregation: the assignment is a floor"))
    body += part("intro", 46, 84, [
        text(PAD, 60, "An aggregator may add any vote its node holds. Each cube is the same aggregation subnet, with "
                      f"its {LEAVES} assigned lines.", 11.5, "muted"),
        text(PAD, 76, "Dark orange: what one aggregator proves, from its assignment to whole layers of the cube.",
             11.5, "muted")])
    for i, (name, note, shown) in enumerate(cases):
        elements = [text(xs[i] + cw / 2, top - 14, name, 12, "title", 600, "middle"),
                    *cube(xs[i], top, BIG, pale=[found for found in rows if found not in shown["strong"]], **shown),
                    text(xs[i] + cw / 2, top + ch + 22, note, 11.5, "muted", anchor="middle")]
        if i < len(ONE_IN):
            elements.append(text(xs[i] + cw / 2, ny + 28, f"1 in {ONE_IN[i]:,}", 18, "fastink" if i else "title", 800,
                                 "middle"))
        else:
            elements.append(text(xs[i] + cw / 2, ny + 26, "puts big nodes to use", 11.5, "muted", anchor="middle"))
        body += part(f"cube{i + 1}", top - 30, ny + 38, elements)
    body += part("label", ny - 14, ny + 6, [
        text(PAD, ny, "A vote left with no honest aggregator, if a third are faulty and every aggregator proves this "
                      "much:", 11.5, "muted")])
    fy = ny + 70
    body += part("foot", fy - 16, fy + 34, conclusion(
        PAD, fy, "Nothing relies on the additions: the 4 assigned aggregators stay the guarantee.",
        "The figures were computed for PQ Gasper's aggregators. Overlapping proofs merge, which BLS aggregates do "
        "not."))

    desc = (f"Four drawings of the same aggregation subnet: the {VOTE_SUBNETS} vote subnets as a 4 by 4 by 4 cube of "
            f"dots, with the {LEAVES} assigned lines of 4 vote subnets as pale strokes, and in dark orange what one "
            f"aggregator proves. First, its assignment: a line of 4 vote subnets. Second, one more vote subnet: "
            f"25 % more signatures. Third, a second line: twice the load. Fourth, whole layers of the cube, two of "
            f"its four: a large operator's node, which puts big nodes to use. Under the first three, a vote left "
            f"with no honest aggregator, if a third are faulty and every aggregator proves this much: 1 in "
            f"{ONE_IN[0]:,}, 1 in {ONE_IN[1]:,} and 1 in {ONE_IN[2]:,}. Nothing relies on the additions: the 4 "
            f"assigned aggregators stay the guarantee. The figures were computed for PQ Gasper's aggregators. "
            f"Overlapping proofs merge, which BLS aggregates do not.")
    return svg(fy + 38, "Voluntary aggregation: an aggregate can be a line, a line and more, or whole layers of the "
                        "cube", desc, body)


# ----------------------------------------------------------------------------------------------------- 7. the fast path
def fig_fast_path():
    cx, u = WIDTH / 2, 10.2                                    # the slot a vote is due in, and a slot's width
    ty, th = 80, 20                                            # today's lane
    wy, wh = 136, 28                                           # the proposed window
    first, last, opens = quorum_slots()
    body = part("heading", 0, 50, title(7, "A fast path: any validator may vote early, at a height change"))
    mark = len(body)
    body.append(text(cx, ty - 14, "the slot a vote is due in", 11.5, "title", 600, "middle"))
    # today's beacon chain, for the source and target parts of a vote: only after its slot, and less with delay
    body += [text(cx - 16, ty + 6, "Beacon chain today, source and target parts:", 11, "muted", anchor="end"),
             text(cx - 16, ty + 20, "included only after the vote's slot", 11, "muted", anchor="end"),
             rect(cx + 9, ty, 5 * u - 11, th, "sand2"),
             text(cx + 9, ty + th + 13, "both parts, for 5 slots", 10.5, "muted")]
    body += block(cx + 5 * u, ty, (LATE - 5) * u, th, "sand", "then the target part only, 32 slots or more", "ink", 11,
                  500)
    # proposed: a window on both sides of the slot
    body.append(text(cx - EARLY * u, wy - 8, "PQ-DC, proposed", 11.5, "title", 600))
    body += block(cx - EARLY * u, wy, EARLY * u - 9, wh, "fast", f"includable up to {EARLY} slots early", "dark")
    body += block(cx + 9, wy, LATE * u - 9, wh, "vote2", f"and still rewarded up to {LATE} slots late", "white")
    body.append(rect(cx - 7, ty - 6, 14, wy + wh + 6 - (ty - 6), "block"))
    body[mark:] = part("window", ty - 30, wy + wh + 10, body[mark:])
    ly = wy + wh + 30
    mark = len(body)
    body += [rect(PAD, ly - 9, 10, 10, "fast", rx=2), rect(PAD + 12, ly - 9, 10, 10, "vote2", rx=2),
             rich(PAD + 30, ly, [("The validator ", "ink", 600),
                                 ("is paid as soon as its vote is included, early or late.", "ink", 400)]),
             rect(PAD + 6, ly + 9, 10, 10, "block", rx=2),
             rich(PAD + 30, ly + 18, [("The proposer ", "ink", 600),
                                      ("is paid only in that slot, the first one the vote was assigned to.", "ink",
                                       400)])]
    body[mark:] = part("paid", ly - 16, ly + 28, body[mark:])

    # what it buys: a height every few slots, on the round of the first figure
    hy = ly + 54
    mark = len(body)
    ry, fy = hy + 14, hy + 44
    every = FAST_HEIGHT[1]
    body.append(text(PAD, hy, "What it buys, on the round of ideas 1 and 2", 12, "ink", 600))
    body += [text(PAD, ry + 15, "regular", 11.5, "muted"), text(PAD, fy + 15, "fast", 11.5, "muted")]
    end = start(ROUND + 4)
    body += block(start(1), ry, start(opens) - start(1) - 2, 22, "vote",
                  f"height h: {opens - 1} slots on the regular path", "white")
    body += block(start(opens), ry, end - start(opens), 22, "vote2", "h + 1", "white")
    heights = list(range(1, ROUND + 4, every))
    for i, slot in enumerate(heights):
        a, b = start(slot), min(start(slot + every), end)
        body += block(a, fy, b - a - 2, 22, "fast" if i % 2 == 0 else "fast2", "h" if i == 0 else f"h+{i}", "dark", 11)
    body += slot_numbers(fy + 36)
    by = fy + 46
    body += block(PAD, by, WIDTH - 2 * PAD, 22, "fast2",
                  "when a height opens, every validator votes; nodes with, say, 10 Gbit/s carry and aggregate the "
                  "votes", "dark", 11, 500)
    cy = by + 48
    body += conclusion(PAD, cy, f"A height every {FAST_HEIGHT[0]} to {FAST_HEIGHT[1]} slots: a target block is "
                                f"justified {FAST_HEIGHT[1]} slots after it, or sooner.",
                       f"With {FAST_SHARE} % of the stake voting at each height change; drawn at {every} slots per "
                       f"height. Final one height later.")
    body[mark:] = part("buys", hy - 16, cy + 36, body[mark:])

    desc = (f"Top, when a vote is included and paid, around the slot it is due in. Beacon chain today, for the "
            f"source and target parts of a vote: it is included only after its slot, with both parts paid for 5 "
            f"slots and then the target part only, for 32 slots or more. PQ-DC, proposed: a vote is includable up to "
            f"{EARLY} slots early, and still rewarded up to {LATE} slots late. The validator is paid as soon as its vote is "
            f"included, early or late. The proposer is paid only in the slot the vote is due in, the first one it "
            f"was assigned to. Bottom, what it buys, on a round of {ROUND} slots. Regular path: height h takes "
            f"{opens - 1} slots. Fast path: when a height opens, every validator votes, nodes with, say, 10 Gbit/s "
            f"carry and aggregate the votes, and the next height opens {FAST_HEIGHT[0]} to {FAST_HEIGHT[1]} slots "
            f"later, with {FAST_SHARE} % of the stake voting at each height change; drawn at {every}, as heights h "
            f"to h+{len(heights) - 1}. A target block is justified {FAST_HEIGHT[1]} slots after it, or sooner, and "
            f"final one height later. Teal is the fast path.")
    return svg(cy + 36, "The fast path: votes included early, and a height every few slots", desc, body)


# ------------------------------------------------------------------------------------------- 8. the complete picture
KEY = ("one vote per round", "heights mid-round", "slot structure", "woven", "bitfield cap", "voluntary", "fast path")


def fig_complete():
    first, last, opens = quorum_slots()
    ry, by, vy = 58, 112, 150
    qx = start(opens)
    blocks, votes = round_rows(by, vy, ROUND + 3, opens)
    body = part("heading", 0, 50, [text(PAD, 40, "The complete picture: seven ideas on one vote's way to finality",
                                        16, "title", 800)])
    # the round: ideas 1, 2 and 7
    mark = len(body)
    body += block(start(1), ry, ROUND * W, 20, "vote3", f"one round: {ROUND} slots, one cohort per slot", "title", 11)
    body.append(badge(start(1) - 16, ry + 10, 1))
    body += votes + slot_numbers(vy + 26)
    body[mark:] = part("round", ry - 6, vy + 32, body[mark:])
    mark = len(body)
    body += blocks
    body += [line(qx, by - 20, qx, by - 4, "fastink", 1.5), badge(qx + 16, by - 15, 2),
             text(qx - 8, by - 10, "2/3 of the votes on chain: the next height opens", 11.5, "fastink", 600, "end")]
    for slot in (first, first + 1, first + 2, last):
        body += into_block(slot, by, vy)
    body[mark:] = part("height", by - 26, vy, body[mark:])
    fast = vy + 38
    mark = len(body)
    for slot in range(6, ROUND - 4, 4):
        body.append(arrow(centre(slot), vy + 14, centre(slot), fast - 2, "fastink", 1.25, 5.5))
    body += [rect(PAD, fast, WIDTH - 2 * PAD, 22, "fast2"), badge(PAD + 14, fast + 11, 7),
             text(PAD + 30, fast + 15, f"fast path: any validator may vote early, and a height opens every "
                                       f"{FAST_HEIGHT[0]} to {FAST_HEIGHT[1]} slots", 11.5, "dark", 500)]
    body[mark:] = part("fast", vy + 12, fast + 28, body[mark:])

    # one cohort's way to the block: ideas 3, 4, 6 and 5
    hy = fast + 52
    fy = hy + 12
    mark = len(body)
    steps, xs, widths = flow(fy, 28)
    gy = fy + 28 + 12                              # under each step, what it works on
    cy = gy + GLYPH + 17                           # the captions
    tail, cut = (xs[5] + xs[6] + widths[6]) / 2, xs[5] - TAIL_GAP / 2
    body += [badge(PAD + 9.5, hy - 4.5, 3),
             text(PAD + 26, hy, f"One cohort's way to the block, {K} slots later", 12, "ink", 600),
             text(tail, hy, "off the critical path", 10.5, "muted", anchor="middle"),
             line(cut, hy - 10, cut, cy + 20, "sand2", 1, "3 3")]
    body += steps + glyphs(xs, widths, gy, extra=True)
    body += [text(xs[0] + widths[0] / 2, cy, f"{VOTE_SUBNETS} vote subnets", 11, "muted", anchor="middle"),
             badge(xs[1] + 9.5, cy - 4, 4), text(xs[1] + 24, cy, "a woven line", 11, "muted"),
             badge(xs[1] + 9.5, cy + 18, 6), text(xs[1] + 24, cy + 22, "and extras", 11, "muted"),
             text(xs[2] + widths[2] / 2, cy, f"{AGG_SUBNETS} × {LEAVES} leaf proofs", 11, "muted", anchor="middle"),
             text(xs[3] + widths[3] / 2, cy, "one subnet's full proof", 11, "muted", anchor="middle"),
             badge(xs[4] + 9.5, cy - 4, 5), text(xs[4] + 24, cy, "bitfields", 11, "muted"),
             text(xs[4] + 24, cy + 14, "under a", 11, "muted"), text(xs[4] + 24, cy + 28, "byte cap", 11, "muted"),
             text(tail, cy, f"after slot s + {K}, voluntary:", 11, "muted", anchor="middle"),
             text(tail, cy + 14, "the best aggregate", 11, "muted", anchor="middle")]
    body[mark:] = part("cohort", hy - 18, cy + 38, body[mark:])
    ky = cy + 66
    kx0 = PAD
    mark = len(body)
    step = (WIDTH - 2 * PAD - sum(est(name, 11) + 24 for name in KEY)) / (len(KEY) - 1)
    for i, name in enumerate(KEY):
        body += [badge(kx0 + 9.5, ky - 4, i + 1), text(kx0 + 24, ky, name, 11, "muted")]
        kx0 += 24 + est(name, 11) + step
    body[mark:] = part("key", ky - 18, ky + 24, body[mark:])

    desc = (f"The seven ideas in one picture. Top: a round of {ROUND} slots with one cohort per slot (idea 1); each "
            f"cohort's votes reach the block {K} slots later, and the block that carries 2/3 of the votes opens the "
            f"next height, mid-round (idea 2); below, the fast path: any validator may vote early, and a height "
            f"opens every {FAST_HEIGHT[0]} to {FAST_HEIGHT[1]} slots (idea 7). Bottom: one cohort's way to the "
            f"block, {K} slots later (idea 3), each step with a small drawing of what it works on. Votes on the "
            f"{VOTE_SUBNETS} vote subnets, a cube of dots; 4 to 1, a leaf proof of a woven line of 4 vote subnets "
            f"(idea 4) and voluntary extras (idea 6); the {AGG_SUBNETS} times {LEAVES} leaf proofs on the "
            f"{AGG_SUBNETS} aggregation subnets, four boxes of short strokes; {LEAVES} to 1, one subnet's full "
            f"proof; then the block of slot s + {K}, whose bitfields are under a byte cap (idea 5). After the block, "
            f"in pale colours and off the critical path: after slot s + {K}, a voluntary merge of 4 to 1 makes the "
            f"best aggregate for the global topic. A key lists the ideas: "
            + ", ".join(f"{i + 1} {name}" for i, name in enumerate(KEY))
            + ". Votes are indigo, aggregation orange, blocks gold, and the fast path teal.")
    return svg(ky + 24, "The PQ-DC strawman in one picture: seven ideas on one vote's way to finality", desc, body)


FIGURES = {"round": fig_round, "pipeline": fig_pipeline, "weave": fig_weave, "voluntary": fig_voluntary,
           "fast-path": fig_fast_path, "complete": fig_complete}


def chrome():
    names = [os.environ.get("CHROME"), "chromium", "chromium-browser", "google-chrome", "chrome"]
    found = next((shutil.which(name) for name in names if name and shutil.which(name)), None)
    if not found:
        sys.exit("--png needs Chrome or Chromium: put its binary in $CHROME")
    return found


def main():
    png = "--png" in sys.argv[1:]
    for name, build in FIGURES.items():
        target = OUT / f"strawman-{name}.svg"
        text_ = build()
        target.write_text(text_, encoding="utf-8")
        print("wrote", target)
        if png:
            height = math.ceil(float(re.search(r'height="([0-9.]+)"', text_).group(1)))
            subprocess.run([chrome(), "--headless=new", "--no-sandbox", "--hide-scrollbars",
                            "--force-device-scale-factor=2", "--default-background-color=00000000",
                            f"--window-size={WIDTH},{height}", f"--screenshot={target.with_suffix('.png')}",
                            target.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("wrote", target.with_suffix(".png"))


if __name__ == "__main__":
    main()
