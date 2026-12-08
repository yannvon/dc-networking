#!/usr/bin/env python3
"""The 10-minute deck of the strawman post: personal/yann/2026-12-08-pq-dc-strawman.html.

Run from anywhere:
    python3 posts/charts/strawman_deck.py                 ->  the deck, one HTML file
    python3 posts/charts/strawman_deck.py --stills DIR    ->  the deck, and a PNG of every step of every slide in DIR
Python 3 standard library only, and a second run writes the same bytes. --stills needs Chrome or Chromium, found the
way strawman_figures.py finds it.

Yann asked for the deck on 2026-12-08, in the Amp thread
https://ampcode.com/threads/T-01a25334-8114-7035-bfd9-5a7ae58b12de: "The end result should be a 10 min presentation,
as well as a human co-written post in posts/ and hackmd", and later that day "After that, work on the slides".
After his second round of comments on the post's draft, the same day: "after you fix, commit and merge to main, also
slides". The deck follows the post as it is after that round.

What it is. Twelve slides that follow posts/pq-dc-strawman.md idea by idea, for ten minutes of talk; each slide's
speaker notes say what to say and how long it takes. The drawings are the post's: every figure of
strawman_figures.py is drawn in named parts, and a slide shows some of them, enlarged, cropped and revealed step by
step. The other slides (the cover, idea 5 and the closing lists) are laid out here. A number or a line that is typed
here and not taken from strawman_figures.py goes through post() or shown(), which fail unless the post or the figure
states it too.

Style: Yann's Mumbai decks, personal/yann/mumbai-dc-networking-bls.html and mumbai-dc-intro.html. Pages of
1920 x 1080 in cream, Poppins, titles in indigo, votes indigo, aggregation orange, blocks gold, and teal for a
conclusion and for the fast path. The page template, the click-through builds and the keys are those decks'.
"""

import html
import re
import subprocess
import sys
from pathlib import Path

import strawman_figures as F

HERE = Path(__file__).resolve().parent
DECK = HERE.parents[1] / "personal" / "yann" / "2026-12-08-pq-dc-strawman.html"
POST = (HERE.parent / "pq-dc-strawman.md").read_text(encoding="utf-8")

C = F.C
LEFT, CONTENT = 144, 1632                       # a slide's left margin and the width of its content
SCALE = CONTENT / (F.WIDTH - 2 * F.PAD)         # a figure's content, enlarged to span the slide's content
PAGE = (f"background:{C['paper']};color:{C['ink']};font-family:'Poppins', Arial, sans-serif;"
        "padding:150px 144px 120px;display:flex;flex-direction:column;gap:10px")


def esc(s):
    return html.escape(s, quote=False)


def post(s):
    """A figure or phrase that the post states, word for word: the deck does not state numbers of its own."""
    assert s in POST, f"not in the post: {s!r}"
    return s


def shown(figure, s):
    """A line that one of the post's figures shows, word for word."""
    assert F.escape(s) in FIGURES[figure], f"not in the figure {figure}: {s!r}"
    return s


# ------------------------------------------------------------------------------------------------- figures, in parts
PART = re.compile(r'<g data-part="([^"]+)" data-y="([0-9.]+) ([0-9.]+)">\n(.*?)\n</g>', re.S)
FIGURES = {name: draw() for name, draw in F.FIGURES.items()}


def parts(figure):
    """A figure's parts, in the order they are drawn: {name: (y0, y1, elements)}."""
    return {name: (float(y0), float(y1), body) for name, y0, y1, body in PART.findall(FIGURES[figure])}


def panel(figure, shown, top, scale=SCALE):
    """Some parts of a figure of the post, as one drawing whose content starts at the slide's left margin, `top` px
    down the slide. `shown` maps a part's name to the click that reveals it, 0 for a part that is there from the
    start. Returns (html, the y of its lower edge)."""
    have = parts(figure)
    assert set(shown) <= set(have), (figure, set(shown) - set(have))
    y0 = min(have[name][0] for name in shown)
    y1 = max(have[name][1] for name in shown)
    name = re.search(r"<title[^>]*>(.*?)</title>", FIGURES[figure], re.S).group(1)
    out = [f'<svg style="position:absolute;left:{F.n(LEFT - F.PAD * scale)}px;top:{F.n(top)}px" '
           f'width="{F.n(F.WIDTH * scale)}" height="{F.n((y1 - y0) * scale)}" '
           f'viewBox="0 {F.n(y0)} {F.WIDTH} {F.n(y1 - y0)}" font-family="{F.FONT}" role="img" aria-label="{name}">']
    for part_name, (_, _, body) in have.items():
        if part_name in shown:
            out += [f"<g{build(shown[part_name])}>", body, "</g>"]
    out.append("</svg>")
    return "\n".join(out), top + (y1 - y0) * scale


# ------------------------------------------------------------------------------------------------ a slide's elements
def build(step):
    """The attribute that reveals an element at a click, as in the Mumbai decks. Step 0 is there from the start."""
    return f' data-build-in="fade {step}"' if step else ""


def badge(number, size=60):
    return (f'<span style="flex:none;display:inline-flex;align-items:center;justify-content:center;width:{size}px;'
            f'height:{size}px;border-radius:50%;background:{C["title"]};color:{C["white"]};'
            f'font-size:{F.n(size * 0.53)}px;font-weight:600;line-height:1">{number}</span>')


def heading(title, ideas=()):
    """A slide's title, after the numbers of the ideas it shows. It has to fit on one line."""
    assert F.est(title, 64.8, 800) + len(ideas) * 78 <= CONTENT, f"title too wide for a slide: {title!r}"
    marks = "".join(badge(k) for k in ideas)
    return (f'<h2 style="font-size:64.8px;font-weight:800;line-height:1.2;color:{C["title"]};display:flex;'
            f'align-items:center;gap:18px;white-space:nowrap">{marks}<span>{esc(title)}</span></h2>')


def subtitle(s):
    return f'<p style="font-size:26.4px;font-weight:400;line-height:1.4;color:{C["muted"]}">{esc(s)}</p>'


def at(x, y, w, inner, size=28, weight=400, colour="ink", step=0, more=""):
    """A line or a paragraph at a place on the slide. `inner` is HTML."""
    return (f'<p{build(step)} style="position:absolute;left:{F.n(x)}px;top:{F.n(y)}px;width:{F.n(w)}px;'
            f'font-size:{size}px;font-weight:{weight};line-height:1.35;color:{C[colour]};{more}">{inner}</p>')


def box(x, y, w, h, fill, step=0, more=""):
    return (f'<div{build(step)} style="position:absolute;left:{F.n(x)}px;top:{F.n(y)}px;width:{F.n(w)}px;'
            f'height:{F.n(h)}px;background:{C[fill]};{more}"></div>')


def card(x, y, w, h, step=0):
    return box(x, y, w, h, "white", step, "border-radius:14px;box-shadow:0 10px 30px rgba(13,10,92,0.08)")


def number(x, y, w, figure, label, step=0):
    """A large number with a line under it, as the Mumbai decks set one."""
    return (at(x, y, w, esc(figure), 64, 800, "vote", step, "line-height:1.15;white-space:nowrap")
            + "\n" + at(x, y + 86, w, esc(label), 26.4, 400, "muted", step))


def column(x, y, w, rule, title, lines, step=0, size=25):
    """A column under a coloured rule, as on the Mumbai decks' slides of three: a title and a few lines."""
    out = [box(x, y, w, 4, rule, step, "border-radius:2px"),
           at(x, y + 22, w, esc(title), 32, 800, "title", step, "line-height:1.2")]
    body = "".join(f'<span style="display:block;margin-top:14px">{line}</span>' for line in lines)
    out.append(at(x, y + 74, w, body, size, 400, "ink", step, "line-height:1.34"))
    return "\n".join(out)


def strong(s):
    return f'<span style="font-weight:600;color:{C["title"]}">{esc(s)}</span>'


SPOKEN = []                                     # (slide, seconds, words to say), to check the ten minutes


def slide(name, body, seconds, say, more, sources, style=PAGE):
    """A slide: its elements and its speaker notes, which the deck shows when s is pressed. The notes give the time
    the slide has, what to say in that time, what to add if asked, and where its numbers are from."""
    say, more, sources = (" ".join(text.split()) for text in (say, more, sources))
    SPOKEN.append((name, seconds, len(say.split())))
    time = " ".join(part for part in (f"{seconds // 60} min" if seconds >= 60 else "",
                                      f"{seconds % 60} s" if seconds % 60 else "") if part)
    notes = f"{time}. Say: {say} If asked: {more} Sources: {sources}"
    return "\n".join([f'<section class="slide" id="{name}" style="{style}">', *body, f"<aside>{esc(notes)}</aside>",
                      "</section>"])


# ---------------------------------------------------------------------------------------------------------- the slides
def cover():
    style = (f"background:{C['vote']};color:{C['white']};font-family:'Poppins', Arial, sans-serif;"
             "padding:150px 144px 120px;display:flex;flex-direction:column")
    chips = [
        f'<span style="display:inline-flex;align-items:center;gap:14px;font-size:28px;font-weight:500;'
        f'white-space:nowrap"><span style="flex:none;display:inline-flex;align-items:center;justify-content:center;'
        f'width:46px;height:46px;border-radius:50%;background:{C["white"]};color:{C["title"]};font-size:24px;'
        f'font-weight:600;line-height:1">{i + 1}</span>{esc(name)}</span>' for i, name in enumerate(F.KEY)]
    rows = "".join(f'<div style="display:flex;gap:52px">{"".join(row)}</div>' for row in (chips[:4], chips[4:]))
    body = [f'<p style="font-size:30px;font-weight:600;color:{C["block"]}">Post-quantum decoupled consensus</p>',
            '<h1 style="font-size:112px;font-weight:800;line-height:1.08;margin-top:14px">A Strawman for<br>'
            'PQ-DC Networking</h1>',
            f'<p style="font-size:38px;font-weight:500;line-height:1.3;margin-top:44px;color:{C["vote3"]}">'
            'Seven ideas for how finality votes travel and get aggregated</p>',
            f'<div style="position:absolute;left:{LEFT}px;top:704px;width:{CONTENT}px;display:flex;'
            f'flex-direction:column;gap:26px">{rows}</div>',
            f'<p style="position:absolute;left:{LEFT}px;top:952px;width:{CONTENT}px;font-size:24px;font-weight:500;'
            f'color:{C["vote3"]}">{F.V:,} validators · XMSS signatures · leanVM proofs · {F.SLOT:g} s slots'
            '<span style="float:right">Draft of 8 December 2026</span></p>']
    return slide("cover", body, 15, """
        A strawman for how finality votes travel and get aggregated in post-quantum decoupled consensus. Seven
        ideas, each built on the ones before it. Numbers are for 1,000,000 validators and 12 s slots.""",
                 """
        The deck follows the post idea by idea, and its drawings are the post's figures.""",
                 """
        posts/pq-dc-strawman.md; research/strawman/README.md traces its numbers to their scripts and sources.""", style)


def slack():
    last = (F.AGGREGATORS - 1) * F.DELAY
    gasper = f"{F.CUTOFF - F.VOTE_DUE:.1f}–{F.CUTOFF + last - F.VOTE_DUE:.1f} s"
    ours = f"{F.AGG_CUTOFF - F.SUPPORT_CUTOFF - F.SEND:g}–{F.AGG_CUTOFF - F.SUPPORT_CUTOFF:g} s"
    fig, bottom = panel("pipeline", {"scale": 0}, 300)
    half = (CONTENT - 64) / 2
    body = [heading("Finality votes can take their time"),
            subtitle("In decoupled consensus they do not feed fork choice, so they do not have to arrive within "
                     "seconds."),
            fig,
            number(LEFT, bottom + 40, half, f"{gasper} → {ours}", "for a vote to reach its aggregators", 1),
            number(LEFT + half + 64, bottom + 40, half, f"{F.AGGREGATE_DUE - F.CUTOFF:.1f} s → a slot",
                   "to prove and merge, so a staking mini PC can aggregate", 1)]
    return slide("slack", body, 50, """
        Post-quantum votes are heavy: a signature is 2.4 KB, and thousands of them are folded into one proof of about
        300 KB that takes seconds to make. In PQ Gasper a vote has 1.8 to 3.6 s to reach its aggregators, because
        fork choice needs the votes 3 s into the slot, and the aggregators have 2.4 s to prove. In decoupled
        consensus the finality votes do not feed fork choice. So a vote can have 8 to 12 s, and the aggregators a
        whole slot. The time comes from overlap, not from longer slots: a new cohort votes every slot, and three are
        in flight. Click: the two numbers to remember.""",
                 """
        A cohort's votes go out from 6 s into its slot, and the leaf aggregators stop collecting 12 s later. On a
        staking mini PC a leaf proof takes 5.0 s and a merge of 16 proofs 4.0 s; machines slower than that do not
        fit. The bars are drawn at those times. They leave the leaf proofs up to 8.8 s to reach a proposer that
        merges them itself, which is a budget and not a measurement.""",
                 """
        the post, its opening and idea 3 a) to c); research/strawman/README.md section 3.1; the pq spec,
        validator.md lines 594 to 599 at c8608e5.""")


def rounds():
    fig, _ = panel("round", {"round": 0, "height": 1, "float": 2}, 258)
    body = [heading("One vote per round, heights mid-round", (1, 2)), fig]
    return slide("round", body, 65, """
        Idea 1: every validator votes once per round, and a round is an epoch. The validator set is cut into 32
        cohorts, one for each slot: 31,250 votes per slot, which is what one PQ Gasper slot carries. This schedule
        is the regular path. It decides rewards and penalties, and it is fair: one paid vote per validator, one
        cohort per block. It is conservative, and it can later become the fallback. Click, idea 2: height and
        target can advance mid-round. A cohort's votes are in the block 3 slots later. The block that completes 2/3
        of the stake opens the next height and becomes its target: here the block of slot 27. The reference spec
        already works this way, and rounds stay as bookkeeping. Click: so heights float against rounds. A height
        takes 26 slots at 95 % participation, where a Gasper epoch takes 32.""",
                 """
        The round can shrink as the validator set consolidates: 16 slots at 500,000 validators, 8 at 250,000. At
        95 % participation 23 cohorts are 2/3 of the stake. A target is final two heights after it: 52 slots,
        10.4 minutes, where a Gasper checkpoint is final two epochs after it, 64 slots, 12.8 minutes. Averaged
        over blocks, with the wait for the next target or checkpoint, that is 774 s against 954 s. Near 2/3
        participation a height takes 35 slots and the average is 1,047 s.""",
                 """
        the post, ideas 1 and 2; research/strawman/results/round-length.md sections 5 and 8; README sections 3.2
        and 4.""")


def steps():
    fig, bottom = panel("pipeline", {"steps": 0}, 292)
    gap = 56
    w = (CONTENT - 2 * gap) / 3
    ways = [("fast", "Join 0 to 4 subnets",
             [f"On one aggregation subnet, a proposer merges its {F.LEAVES} leaf proofs itself, or takes the full "
              f"proof from the 4 selected nodes."]),
            ("vote", "Read the global topic",
             [f"After slot s + {F.K} the best aggregate is shared there for whoever missed it, such as a later "
              f"proposer."]),
            ("block", "Take it from the builder",
             [f"The simplest way. Finality votes are {strong(post('52.8 %'))} of what a proposal earns at the "
              f"median winning bid, so the incentives line up."])]
    body = [heading("A slot to propagate, a slot to aggregate", (3,)),
            subtitle("One cohort's way to its block, three slots later. A new cohort starts every slot, so three are "
                     "in flight."),
            fig,
            at(LEFT, bottom + 30, CONTENT, "A light way in, for proposers with few resources", 34, 800, "title", 1,
               "line-height:1.2")]
    body += [column(LEFT + i * (w + gap), bottom + 96, w, rule, title, lines, 1, 24)
             for i, (rule, title, lines) in enumerate(ways)]
    return slide("steps", body, 75, """
        Idea 3: one cohort's way to its block. Its votes are propagated via gossip for 12 s on 64 vote subnets. A
        leaf aggregator proves 4 vote subnets into one leaf proof. The leaf proofs are propagated via gossip on the
        4 aggregation subnets, 16 on each. On an aggregation subnet anyone can merge its 16 into a full proof, and
        4 selected nodes propagate the merge. In the good case that one proof already holds all the slot's votes,
        and the block of slot s + 3 includes it. The 4 subnets give redundancy. After the block, off the critical
        path, the four full proofs can be merged into the best aggregate, for the global topic. Click: this gives a
        light way in. A proposer joins between 0 and 4 aggregation subnets. On one, it merges the 16 leaf proofs
        itself, or takes the full proof. A later proposer can read the global topic. And the simplest is to take
        the aggregate from the builder: a slot's finality votes are about half of what a proposal earns.""",
                 """
        Perhaps 4 nodes are assigned to the last merge as well, so that every level has the same redundancy.
        Assigned aggregators can be found and attacked; only a private lottery would hide them, and that is not
        part of this design for now. A slot's finality votes are 52.8 % of what a proposal earns at the median
        winning bid and 40.5 % at the mean. The lighter the option, the more a proposer depends on others: on one
        aggregation subnet alone, 6 silenced leaf aggregators keep more than a third of a slot's votes out of its
        block. Those votes are not lost: the other three covers still hold them, so a later proposer can include
        them from the global topic.""",
                 """
        the post, idea 3; README section 3.4; research/strawman/analysis/rewards.md section 1; for PQ Gasper,
        posts/pq-gasper-builders.md.""")


def weave():
    fig, bottom = panel("weave", {"grid1": 0, "grid2": 1, "grid3": 1, "grid4": 1, "bars": 2}, 288)
    body = [heading("Woven aggregation", (4,)),
            subtitle(f"The {F.VOTE_SUBNETS} vote subnets as a 4 × 4 × 4 cube. Each aggregation subnet cuts it into "
                     f"{F.LEAVES} lines, along a direction of its own."),
            fig,
            at(LEFT, bottom + 12, CONTENT,
               esc(shown("weave", "Silence a vote's 4 aggregators, and only its own subnet is lost.")), 34, 800,
               "fastink", 2, "line-height:1.2")]
    return slide("weave", body, 55, """
        Idea 4. Every vote has 4 aggregators, as in PQ Gasper, and each aggregator proves 4 vote subnets. The idea
        is in which 4. If a vote's 4 aggregators all prove the same 4 subnets, silencing those 4 machines loses all
        4. Woven, the 64 vote subnets sit on a grid, drawn here as a cube, and each aggregation subnet cuts it into
        16 lines along a direction of its own: rows here. Click: columns, lines through the layers, and diagonals.
        One vote subnet is drawn larger. Its four aggregators, in dark orange, share that subnet only. Click:
        leaving a third of a slot's votes without any proof takes 37 silenced aggregators instead of 24. It needs a
        merge that unites overlapping proofs and counts each signer once, which leanVM's merge does.""",
                 """
        488 votes per subnet and slot, and a node joins 2 vote subnets, as today. A leaf proof covers 1,953
        signatures, the size of a PQ Gasper committee. The same 4 subnets are a 16th of the slot. The 37 is what
        the four covers hold together: the block of slot s + 3 carries one of them, and the best aggregate unites
        all four. The reference spec's merge concatenates in order and would need aligned covers, at 24.""",
                 """
        the post, idea 4; research/strawman/results/tree.txt section 4 and round-length.md section 7; the grid's
        directions are CUBE_DIRECTIONS of research/pq-aggregation/dispersed-assignment/sim/dispersal.py.""")


def caps():
    row = r"\| A %s aggregate[^|]*\| (\d+) \| (\d+) \| (\d+) \|"
    leaf, final = (re.search(row % kind, POST).groups() for kind in ("leaf", "final"))
    y, w, h, pad = 304, 784, 620, 44
    xl, xr = LEFT, LEFT + w + 64

    def head(x, title, line, step=0):
        return [at(x + pad, y + 36, w - 2 * pad, esc(title), 36, 800, "title", step, "line-height:1.2"),
                at(x + pad, y + 94, w - 2 * pad, esc(line), 24, 400, "muted", step)]

    def cell(x, top, width, s, size, weight, colour):
        return at(x, top, width, esc(s), size, weight, colour, more="text-align:right;line-height:1.2")

    # what fits under the cap, from the post's table
    cols = [(xl + pad + 318, 104), (xl + pad + 432, 124), (xl + pad + 566, 130)]
    body = [heading("A byte cap on the bitfields", (5,)),
            subtitle("An aggregate lists entries: an attestation data and a bitfield. Cap their bytes, at 16 or "
                     "64 KiB say, not their number."),
            card(xl, y, w, h), card(xr, y, w, h, 1)]
    body += head(xl, "What fits under the cap",
                 "The worst case: many attestation data, the votes split evenly. Compressed, with the best code.")
    body.append(at(xl + pad, y + 214, 320, "Attestation data that fit", 22, 600, "muted"))
    body += [cell(x, y + 214, width, s, 22, 600, "muted") for (x, width), s in zip(cols, ("today", "16 KiB", "64 KiB"))]
    for i, (name, scope, values) in enumerate((("A leaf aggregate", "its 4 committees", leaf),
                                               ("A final aggregate", "a whole slot", final))):
        top = y + 264 + i * 92
        body += [box(xl + pad, top - 10, w - 2 * pad, 2, "hair"),
                 at(xl + pad, top + 4, 320, esc(name), 26, 600, "ink", more="line-height:1.2"),
                 at(xl + pad, top + 38, 320, esc(scope), 20, 400, "muted", more="line-height:1.2")]
        body += [cell(x, top + 6, width, s, 42, 800, "muted" if j == 0 else "vote")
                 for j, ((x, width), s) in enumerate(zip(cols, values))]
    body.append(at(xl + pad, y + 446, w - 2 * pad,
                   f"A real fork is far smaller: a slot with 8 attestation data, 90&nbsp;% of its votes on one of "
                   f"them, takes {esc(post('3.5 KiB'))}.", 24, 400, "ink"))

    # the whole round in one bitfield
    body += head(xr, "The whole round in one bitfield",
                 f"The fast path needs it. It is {post('122 KiB raw')}, so it fits only when it compresses.", 1)
    for i, (share, cap) in enumerate(((post("88 %"), "64 KiB"), (post("98 %"), "16 KiB"))):
        top = y + 204 + i * 104
        body += [box(xr + pad, top - 10, w - 2 * pad, 2, "hair", 1),
                 at(xr + pad, top + 2, 250, esc(share), 64, 800, "vote", 1, "line-height:1.15;white-space:nowrap"),
                 at(xr + pad + 250, top + 26, w - 2 * pad - 250, f"participation, to fit under {cap}", 26, 400,
                    "ink", 1)]
    body += [at(xr + pad, y + 424, w - 2 * pad,
                "Perhaps a feature, for fairness: the fast path cannot move on with a bare quorum and leave the "
                "rest out.", 26, 600, "fastink", 1, "line-height:1.3"),
             at(xr + pad, y + 524, w - 2 * pad,
                "The cap could bind the aggregators on the network more strictly than the proposer.", 22, 400,
                "muted", 1)]
    return slide("caps", body, 50, """
        Idea 5. An aggregate says who voted for what in entries: an attestation data and a bitfield. Instead of
        fixing how many attestation data it may carry, we cap the bytes of its entries, at 16 or 64 KiB say. The
        worst case is many different attestation data, as after a fork. But then the bitfields are sparse, and
        sparse bitfields compress. With the best code, a leaf aggregate carries 157 attestation data under 16 KiB
        and a final aggregate 14, where today's beacon chain carries 1 and 8. Click: the whole round in one
        bitfield fits 64 KiB only from 88 % participation. That is perhaps a feature, for fairness: the fast path
        cannot leave validators out.""",
                 """
        A bitfield is addressed by slot and committee, by slot, or by round, which the fast path needs. The round's
        bitfield is 122 KiB raw, and it fits 16 KiB from 98 % participation. A slot with 8 attestation data, 90 %
        of its votes on one of them, takes 3.5 KiB. The cap could bind the aggregators on the network more strictly
        than the proposer, who may add more to its own block at its own risk, for example in place of a blob. What
        the best code costs to compute is not measured.""",
                 """
        the post, idea 5; the last section of research/strawman/results/tree.txt; README section 3.5.""")


def voluntary():
    fig, bottom = panel("voluntary", {"cube1": 0, "label": 0, "cube2": 1, "cube3": 1, "cube4": 2}, 288)
    body = [heading("Voluntary aggregation", (6,)),
            subtitle("The assignment is a floor: an aggregator may add any vote its node holds. Dark orange: what "
                     "one aggregator proves."),
            fig,
            at(LEFT, bottom + 26, CONTENT,
               esc(shown("voluntary", "Nothing relies on the additions: the 4 assigned aggregators stay the "
                                      "guarantee.")), 34, 800, "fastink", 2, "line-height:1.2")]
    return slide("voluntary", body, 45, """
        Idea 6. An aggregator is not bound to its assignment: it may add any vote its node holds, and the assignment
        becomes a floor. Here is one aggregation subnet with its 16 assigned lines, and in dark orange what one
        aggregator proves: its own line. With a third of the aggregators faulty, a vote is left with no honest
        aggregator 1 time in 81. Click: 1 in 160 if every aggregator adds one more vote subnet, and 1 in 1,240 if
        each proves a second line. Click: a large operator's node can prove whole layers. Nothing relies on the
        additions: the 4 assigned aggregators stay the guarantee.""",
                 """
        Proofs of overlapping sets of signers merge, which BLS aggregates do not, and large operators' nodes sit on
        many vote subnets anyway. The slot of proving time leaves room: one more vote subnet is 25 % more
        signatures. The three figures were computed for PQ Gasper's aggregators, and nothing was computed for whole
        layers. The voluntary 4 to 1 merge of idea 3 is the same idea one level up.""",
                 """
        the post, idea 6; posts/pq-gasper-multi-subnet-aggregation.md, With voluntary additions.""")


def fast():
    fig, bottom = panel("fast-path", {"buys": 0}, 296)
    body = [heading("A fast path: anyone may vote early", (7,)),
            subtitle("When a height opens, every validator can send its vote at once, without waiting for its slot."),
            fig,
            number(LEFT, bottom + 34, 900, f"{F.TO_FINAL} s → {F.FAST[0]}–{F.FAST[1]} s",
                   "from a block to finality: the regular path, and the fast path", 1),
            at(LEFT + 940, bottom + 46, CONTENT - 940,
               "Those votes are not paid: we assume that the default client sends them anyway. They need a signature "
               "per slot, slashing rules and a way for a block to count them.", 24, 400, "muted", 1)]
    return slide("fast", body, 60, """
        Idea 7. When a height opens, every validator can send its vote at once instead of waiting for its slot, on
        a path of its own: say nodes with 10 Gbit/s that carry and aggregate the votes. A height already opens in
        whichever block carries its quorum, so nothing new is needed for heights to open faster: the fast path only
        brings the quorum sooner. With 70 % of the stake voting at every height change, a height opens every 2 to 3
        slots. Click: that is 54 to 84 s from a block to finality, against 774 s on the regular path. The caveat:
        these votes are not paid, and we assume that the default client sends them anyway. They need a signature
        per slot, slashing rules, and a way for a block to count them.""",
                 """
        Voting as early as possible after its last assignment is a validator's surest way to have the round's vote
        on chain in time, and only the fast path lets a vote in before its slot. That covers one vote per round,
        which on its own does not open heights faster. A target block is justified 2 to 3 slots after it and final
        one height later. Later, research on one-round finality and a safety gadget could make those 3 slots
        finality. Under a byte cap of 64 KiB the fast aggregate needs 88 % of the validators in one block, and the
        54 to 84 s were computed with 70 %.""",
                 """
        the post, idea 7; README section 3.7; research/strawman/results/round-length.md section 8.""")


def rewards():
    fig, bottom = panel("fast-path", {"window": 0, "paid": 1}, 296)
    body = [heading(post("Rewards that do not depend on speed"), (7,)),
            subtitle("The proposer's reward follows the schedule. The validator's reward follows inclusion."),
            fig,
            at(LEFT, bottom + 44, CONTENT, "Early votes move no pay between proposers.", 44, 800, "fastink", 2,
               "line-height:1.2"),
            at(LEFT, bottom + 118, CONTENT,
               "Still a “perhaps”. Open: whether a late vote's reward shrinks, who includes it when no proposer is "
               "paid for it, and what an early vote must name to be paid.", 24, 400, "muted", 2)]
    return slide("rewards", body, 40, """
        How rewards stay aligned with the fast path. Today a vote is included only after its slot. Proposed: a vote
        may be included up to 32 slots early, and it is still rewarded up to 32 slots late. Click: the validator is
        paid as soon as its vote is included, and the proposer only in the slot the vote was first assigned to.
        Click: so early votes move no pay between proposers. The rule is still a "perhaps".""",
                 """
        Today's beacon chain pays a vote's source part for 5 slots and its target part for 32 or more; the head vote
        is not part of this comparison. A proposal is paid for at most one cohort, the validators due three slots
        before it, so what a proposer can add to its own reward is every vote of its cohort that is still missing.
        Open: whether a late vote's reward shrinks, who includes it when no proposer is paid for it, and what an
        early vote must name to be paid.""",
                 """
        the post, idea 7 a) and b); README section 3.6; Upgrading Ethereum, section 2.8.4, Rewards.""")


def complete():
    fig, _ = panel("complete", {"round": 0, "height": 1, "cohort": 2, "fast": 3}, 250, 2.2)
    body = [heading("The complete picture"), fig]
    return slide("complete", body, 35, """
        All seven ideas in one picture. A round of 32 slots, one cohort per slot. Click: the block that carries 2/3
        of the votes opens the next height. Click: one cohort's way to the block, through woven leaf proofs with
        voluntary extras and one aggregation subnet's full proof, into a block whose bitfields are under a byte
        cap. After the block, the best aggregate goes to the global topic. Click: and the fast path rides on the
        same blocks, proofs and bitfields.""",
                 """
        Ideas 1 to 6 are the regular path: one cohort per slot, three slots from a vote to its block, and a height
        every 26 slots at 95 % participation. The global topic is for whoever missed votes, such as a later
        proposer.""",
                 """
        the post, The complete picture.""")


def compare():
    gap = 56
    w = (CONTENT - 2 * gap) / 3
    cols = [("fast", "Carries over to PQ Gasper",
             [f"{strong('Woven aggregation:')} {esc(post('37 silenced aggregators instead of 24'))}",
              f"{strong('Voluntary aggregation:')} {esc(post('additions of up to 50 %'))} fit PQ Gasper's 2.4 s",
              f"{strong('Scoped bitfields')} under a byte cap",
              f"{strong('The broadcast primitives')}",
              f"{strong('The light way in:')} a global topic, and builders"]),
            ("vote", "Only PQ-DC has",
             [f"{strong('Time for the votes:')} {esc(post('8 to 12 s instead of 1.8 to 3.6 s'))}",
              f"{strong('A slot to prove,')} instead of 2.4 s",
              f"{strong('Heights that open mid-round')}",
              f"{strong('A fast path')} on the same machinery",
              f"{strong('Rewards')} that do not depend on speed",
              f'<span style="color:{C["muted"]}">Its cost, the available chain: '
              f"{esc(post('512 head votes per slot, 1.8 MB to every node'))}, and a last merge that waits for "
              f"them</span>"]),
            ("agg", "Built on Pollinate and WOOF",
             ["Two boxes: votes reach their aggregators within 12 s, proofs reach the proposer within a slot",
              f"{strong('Pollinate')} for the votes, {strong('WOOF')} for the aggregates. Gossipsub might do for a "
              f"first iteration",
              f"Pollinate spread 2,000 signatures over a subnet in {esc(post('2.15 s'))}; gossipsub took "
              f"{esc(post('9.31 to 15.10 s'))}",
              f"In Shadow, a paced pull got every vote to at least {esc(post('99.69 %'))} of each class of node; "
              f"tuned gossipsub did not"])]
    body = [heading("What carries over, and what does not")]
    body += [column(LEFT + i * (w + gap), 300, w, rule, title, lines, i) for i, (rule, title, lines) in enumerate(cols)]
    return slide("compare", body, 60, """
        What carries over to PQ Gasper: woven aggregation, voluntary aggregation, scoped bitfields under a byte cap,
        the broadcast primitives, and the light way in through a global topic and builders. Click: what only PQ-DC
        has. Time for the votes, a slot to prove, heights that open mid-round, a fast path on the same machinery,
        and rewards that do not depend on speed. Its cost is the available chain: 512 head votes per slot to every
        node, and a block proof that covers them. Click: underneath, the two broadcasts are treated as boxes. One
        gets votes to their aggregators within 12 s, the other gets proofs to the proposer within a slot. The plan
        is Pollinate for the votes and WOOF for the aggregates. Gossipsub might do for a first iteration, but the
        goal is to use the longer timeline in full.""",
                 """
        The pq spec's 64 aggregators, woven over 64 subnets, also take 37 silenced aggregators instead of 24.
        Additions of up to 50 % fit PQ Gasper's 2.4 s on all four benchmark machines. That nothing in the bitfields
        depends on decoupling is an inference: the format is not checked against the pq spec. In Shadow at this
        vote load, tuned gossipsub got every vote to 1 Gbit nodes in time, but not to EIP-7870 nodes. In Sukun's
        full-slot runs at 200 nodes nothing is lost with home nodes at 100 Mbit/s down and 50 up.""",
                 """
        the post's last four sections; README section 3.3 for Shadow; personal/sukun/pollinate-sim-results.md and
        personal/sukun/pollinate-woof-sims/n200.md.""")


def unsettled():
    items = [("A node's total load",
              f"With proofs and head votes on gossipsub next to the pulled votes, EIP-7870 uplinks ran at "
              f"{post('82 to 89 %')} and votes arrived late."),
             ("The merge that unites proofs",
              "A spec change, and the order of its statements is still to be confirmed with leanVM."),
             ("The proposer's last merge",
              f"It waits for the previous slot's head votes: with hops of 1 s, "
              f"{post('a staking mini PC has 4.5 s to spare')}."),
             ("The fast path",
              f"It rests on unpaid votes. Under a cap of 64 KiB it needs "
              f"{post('88 % of the validators in one block')}; the {post('54 to 84 s')} assume 70 %."),
             ("The reward rule",
              "A “perhaps”: whether a late vote's reward shrinks, who includes it, and what an early vote must name.")]
    body = [heading("Not settled yet")]
    for i, (title, line) in enumerate(items):
        top = 286 + i * 124
        body += [box(LEFT + 4, top + 12, 20, 20, "fast", i, "transform:rotate(45deg)"),
                 at(LEFT + 52, top, CONTENT - 52, esc(title), 32, 600, "ink", i, "line-height:1.2"),
                 at(LEFT + 52, top + 46, CONTENT - 52, esc(line), 24, 400, "muted", i)]
    body.append(at(LEFT, 938, CONTENT,
                   "The post: posts/pq-dc-strawman.md. Its numbers and their sources: research/strawman/README.md.",
                   22, 500, "title"))
    return slide("unsettled", body, 50, """
        What is not settled. A node's total load: with the proofs and head votes on gossipsub next to the pulled
        votes, EIP-7870 uplinks ran at 82 to 89 % and the votes arrived late. This is why the primitives matter.
        Click: the merge that unites proofs is a spec change. Click: the proposer's last merge waits for the
        previous slot's head votes. Click: the fast path rests on votes that nobody pays for, and under a cap of
        64 KiB it needs 88 % of the validators in one block. Click: and the reward rule is a "perhaps". The post
        and the research page have the numbers and their sources.""",
                 """
        The load was measured in Shadow at 512 hosts. With hops of 1 s the proposer has 4.5 s to spare on a
        staking mini PC, and 0.7 s if that merge costs as much as a merge of 16. The fast path's 54 to 84 s were computed with 70 %.""",
                 """
        the post, Not settled yet; research/strawman/README.md sections 3.10 and 7.""")


SLIDES = (cover, slack, rounds, steps, weave, caps, voluntary, fast, rewards, complete, compare, unsettled)


# ------------------------------------------------------------------------------------------------------------ the page
COMMENT = """<!--
  The 10-minute deck of the strawman post, posts/pq-dc-strawman.md: twelve slides, which follow the post idea by
  idea. Why finality votes can take their time, ideas 1 to 7, the complete picture, what carries over to PQ Gasper
  and what does not, and what is not settled. The speaker notes of each slide say what to say, how long it takes and
  where its numbers are from. Yann asked for it on 2026-12-08, in the Amp thread
  https://ampcode.com/threads/T-01a25334-8114-7035-bfd9-5a7ae58b12de : "The end result should be a 10 min
  presentation, as well as a human co-written post in posts/ and hackmd".
  Do not edit this file: posts/charts/strawman_deck.py writes it, from the figures of posts/charts/strawman_figures.py,
  so that the deck and the post show the same drawings and numbers. The template is that of the Mumbai decks in this
  folder.
  Keys: arrows or click to move, s for speaker notes, f for full screen. ?static shows every slide fully built, and
  ?build=2#5 shows slide 5 at its second step.
-->"""

CSS = """
  *, *::before, *::after { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  html, body {
    margin: 0;
    height: 100%;
    background: #0D0A5C;
    color: #36364C;
    font-family: "Poppins", Arial, sans-serif;
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  body { overflow: hidden; }

  /* ---- Deck: fixed 1920 x 1080 slides, scaled to fit ---- */
  .deck { position: fixed; inset: 0; }
  .slide {
    position: absolute;
    left: 50%;
    top: 50%;
    width: 1920px;
    height: 1080px;
    margin: -540px 0 0 -960px;
    transform: scale(var(--scale, 1));
    overflow: hidden;
    isolation: isolate;
    display: none !important;
  }
  .slide.on { display: flex !important; }
  .slide h1, .slide h2, .slide h3, .slide p { margin: 0; line-height: 1.4; }
  .slide aside { display: none; }

  /* Inside a frame that grows to fit the page, size the deck from its width. */
  html.framed, html.framed body { height: auto; }
  .framed .deck { position: relative; inset: auto; width: 100%; aspect-ratio: 16 / 9; overflow: hidden; }

  /* click-through builds */
  [data-build-in] { opacity: 0; transition: opacity 0.35s ease; }
  [data-build-in].shown { opacity: 1; }
  @media (prefers-reduced-motion: no-preference) {
    .anim .slide.on { animation: fadein 0.35s ease both; }
    @keyframes fadein { from { opacity: 0; } to { opacity: 1; } }
  }
  .static *, .static *::before, .static *::after { transition: none !important; animation: none !important; }

  /* speaker notes: press s */
  #notes {
    position: fixed;
    left: 2%;
    right: 2%;
    bottom: 2%;
    max-height: 42%;
    overflow: auto;
    padding: 14px 20px;
    border-radius: 10px;
    background: rgba(13, 10, 92, 0.95);
    color: #FAF7F3;
    font-size: 18px;
    line-height: 1.5;
  }
  #notes[hidden] { display: none; }

  /* ---- Print / PDF: open with ?static, one page per slide, fully built ---- */
  @page { size: 1920px 1080px; margin: 0; }
  @media print {
    html, body { height: auto; overflow: visible; background: none; }
    .deck { position: static; }
    .slide {
      position: relative;
      left: auto;
      top: auto;
      margin: 0;
      transform: none !important;
      display: flex !important;
      break-after: page;
    }
    [data-build-in] { opacity: 1 !important; }
    #notes { display: none !important; }
  }
"""

JS = """
(function () {
  "use strict";
  var params = new URLSearchParams(location.search);
  var ALL = params.has("static");   // stills and PDF exports show every slide fully built
  var STEP = params.has("build") ? parseInt(params.get("build"), 10) : NaN;   // a still of one step of a slide
  var framed = true;
  try { framed = window.self !== window.top; } catch (e) { framed = true; }
  if (framed) document.documentElement.classList.add("framed");
  var deck = document.querySelector(".deck");
  var slides = Array.prototype.slice.call(document.querySelectorAll(".slide"));
  var N = slides.length, cur = 0;
  var notes = document.getElementById("notes");

  function order(el) {
    var m = /(\\d+)/.exec(el.getAttribute("data-build-in"));
    return m ? +m[1] : 1;
  }
  var builds = slides.map(function (s) {
    var els = Array.prototype.slice.call(s.querySelectorAll("[data-build-in]"));
    return { els: els, n: els.reduce(function (m, el) { return Math.max(m, order(el)); }, 0), at: 0 };
  });
  function apply(i) {
    var b = builds[i];
    b.els.forEach(function (el) { el.classList.toggle("shown", b.at >= order(el)); });
  }

  function fit() {
    var k = framed ? deck.clientWidth / 1920 : Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
    document.documentElement.style.setProperty("--scale", k);
  }
  function showNotes() {
    var a = slides[cur].querySelector("aside");
    notes.textContent = a ? a.textContent : "";
  }
  function show(i, atEnd) {
    i = Math.max(0, Math.min(N - 1, i));
    slides[cur].classList.remove("on");
    cur = i;
    slides[cur].classList.add("on");
    if (location.hash !== "#" + (cur + 1)) {
      try { history.replaceState(null, "", location.search + "#" + (cur + 1)); } catch (e) { /* sandboxed frame */ }
    }
    builds[cur].at = atEnd || ALL ? builds[cur].n : 0;
    if (!isNaN(STEP)) builds[cur].at = Math.max(0, Math.min(STEP, builds[cur].n));
    apply(cur);
    showNotes();
  }
  // a click first plays the slide's next build step, then moves on; back lands on the previous slide fully built
  function next() {
    var b = builds[cur];
    if (b.at < b.n) { b.at++; apply(cur); } else if (cur < N - 1) show(cur + 1);
  }
  function prev() {
    var b = builds[cur];
    if (b.at > 0) { b.at--; apply(cur); } else if (cur > 0) show(cur - 1, true);
  }
  function fromHash() {
    var m = /^#(\\d+)$/.exec(location.hash);
    return m ? parseInt(m[1], 10) - 1 : 0;
  }

  document.addEventListener("keydown", function (e) {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    var k = e.key;
    if (k === "ArrowRight" || k === "ArrowDown" || k === "PageDown" || k === " " || k === "Enter" || k === "n") { e.preventDefault(); STEP = NaN; next(); }
    else if (k === "ArrowLeft" || k === "ArrowUp" || k === "PageUp" || k === "Backspace" || k === "p") { e.preventDefault(); STEP = NaN; prev(); }
    else if (k === "Home") show(0);
    else if (k === "End") show(N - 1);
    else if (k === "s") notes.hidden = !notes.hidden;
    else if (k === "f") {
      if (!document.fullscreenElement) document.documentElement.requestFullscreen && document.documentElement.requestFullscreen().catch(function () {});
      else document.exitFullscreen && document.exitFullscreen();
    }
  });
  document.addEventListener("click", function (e) {
    if (e.target.closest("a, button, #notes")) return;
    STEP = NaN;
    if (e.clientX < window.innerWidth * 0.25) prev(); else next();
  });
  var tx = null;
  document.addEventListener("touchstart", function (e) { tx = e.touches[0].clientX; }, { passive: true });
  document.addEventListener("touchend", function (e) {
    if (tx === null) return;
    var dx = e.changedTouches[0].clientX - tx;
    tx = null;
    if (Math.abs(dx) > 40) { STEP = NaN; if (dx < 0) next(); else prev(); }
  });
  window.addEventListener("resize", fit);
  window.addEventListener("hashchange", function () { show(fromHash(), true); });

  if (ALL || !isNaN(STEP)) document.documentElement.classList.add("static");
  else document.documentElement.classList.add("anim");
  fit();
  show(fromHash());
})();
"""


TALK, PACE = 600, 150                           # the talk's seconds, and the most words a minute to say


def deck():
    SPOKEN.clear()
    slides = [make() for make in SLIDES]
    assert sum(seconds for _, seconds, _ in SPOKEN) == TALK, sum(seconds for _, seconds, _ in SPOKEN)
    for name, seconds, words in SPOKEN:
        assert words * 60 <= PACE * seconds, f"{name}: {words} words to say in {seconds} s"
    page = "\n".join(["<!doctype html>", '<html lang="en">', "<head>", '<meta charset="utf-8">',
                      '<meta name="viewport" content="width=device-width, initial-scale=1">',
                      "<title>A Strawman for PQ-DC Networking</title>", COMMENT, f"<style>{CSS}</style>", "</head>",
                      "<body>", '<main class="deck">', "", "\n\n".join(slides), "", "</main>",
                      '<div id="notes" hidden></div>', "", f"<script>{JS}</script>", f"<style>\n{F.FACES}\n</style>",
                      "</body>", "</html>", ""])
    return page, slides


def stills(slides, folder):
    """A PNG of every step of every slide, as NN-K.png: slide NN after K clicks."""
    folder.mkdir(parents=True, exist_ok=True)
    for i, text in enumerate(slides, 1):
        last = max([int(k) for k in re.findall(r'data-build-in="fade (\d+)"', text)], default=0)
        for step in range(last + 1):
            target = folder / f"{i:02d}-{step}.png"
            subprocess.run([F.chrome(), "--headless=new", "--no-sandbox", "--hide-scrollbars",
                            "--force-device-scale-factor=1", "--window-size=1920,1080",
                            "--virtual-time-budget=2000", f"--screenshot={target}",
                            f"{DECK.as_uri()}?build={step}#{i}"], check=True, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
            print("wrote", target)


def main():
    page, slides = deck()
    DECK.write_text(page, encoding="utf-8")
    words = sum(n for _, _, n in SPOKEN)
    print("wrote", DECK, f"({len(slides)} slides, {TALK // 60} minutes, {words} words to say)")
    if "--stills" in sys.argv[1:]:
        stills(slides, Path(sys.argv[sys.argv.index("--stills") + 1]).resolve())


if __name__ == "__main__":
    main()
