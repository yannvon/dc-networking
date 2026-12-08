#!/usr/bin/env python3
"""Figures for the top-level write-up overview.md, which proposes a networking design ("strawman") for post-quantum
decoupled consensus (PQ-DC) and compares it with PQ Gasper.

Run from anywhere: python3 assets/overview/generate_figures.py  ->  time-budget.svg, tree.svg and round.svg next to
this script. Python 3 standard library only, and a second run writes the same bytes.

Provenance: agent. Written on 2026-12-04 by an agent, at the request of the agent writing overview.md, updated the
same day as the design text changed, and simplified the same day after Yann's review of overview.md, as that agent
relayed it. Changed on 2026-12-08 by an agent, after Yann's comments of that day on the draft of
posts/pq-dc-strawman.md, which are quoted below word for word: round.svg lost its comparison with Gasper, tree.svg
got a new right-hand part, and the description of time-budget.svg says which proposer it draws. No person has
reviewed the figures, nor the readings of the sources below.

Style as posts/charts/generate_charts.py: 760 px wide, its font stack, and its light and dark palettes, switched with
prefers-color-scheme inside each SVG, so a plain Markdown image works on GitHub and on HackMD; without CSS the light
palette is used. Blue (s1) is the PQ-DC strawman, orange (s2) is PQ Gasper. The three figures share one visual
language, which a legend in each states: a light fill for what is on the network, a solid fill for proving or merging.
In tree.svg, what comes after the block is paler and has dashed outlines, and its merge is drawn hollow.
Each <desc> states every number its figure shows. Numbers are at 1,000,000 validators, 32-slot rounds and 12 s slots.

time-budget.svg, "One cohort's votes, from signing to the block": in PQ Gasper fork choice needs the votes by 3 s, so
a vote has seconds to reach its aggregators; in the PQ-DC strawman it has a slot, and the aggregators have another.
- PQ Gasper: ethereum/consensus-specs, branch pq at c8608e5. Votes are due at ATTESTATION_DUE_BPS_GLOAS = 2500, 3.0 s
  (specs/gloas/validator.md L43). The 4 aggregators of a committee cut off at AGGREGATION_CUTOFF_BPS = 4000 and send at
  AGGREGATE_DUE_BPS_PQ = 6000, the p-th one p x AGGREGATOR_DELAY_BPS = 500 later: cutoffs 4.8 to 6.6 s, so a vote has
  1.8 to 3.6 s, and 2.4 s to prove each (specs/_features/pq/validator.md L91-L93, and its table at L594-L599). The
  bars follow the last of the four, whose votes travel until 6.6 s and who proves until 9.0 s. A block includes the
  aggregates from MIN_ATTESTATION_INCLUSION_DELAY_PQ = 2 slots on (specs/_features/pq/beacon-chain.md L451): the
  block of slot i+2, at 24 s.
- PQ-DC strawman: research/strawman/results/round-length.md section 7 and research/strawman/README.md 3.1. Votes go
  out 6 to 10 s into slot i, in the first 4 s after the support cutoff (SUPPORT_CUTOFF_BPS = 5000,
  specs/_features/eip8453/fork-choice/local-store.md L71). The leaf aggregators stop collecting a slot after the
  support cutoff, at 18 s, so a vote has 8 to 12 s; then the aggregators have a slot to prove and merge, and the block
  of slot i+3, at 36 s, includes the cohort. The bars are drawn at a staking mini PC's times (upper figures), with 1 s
  per hop: a leaf proof of 1,953 signatures in 5.0 s and a merge of 16 -> 1 in 4.00 s, so the full proof reaches the
  proposer by 29.0 s (section 7, the first table; 20.9 s with every aggregator on the 32-core EPYC). The figure
  leaves out the proposer's last merge, with the previous slot's head votes (README.md 3.1).
- Which proposer that is. The bars have two hops: the leaf proofs to a node that merges them, and the full proof to
  the proposer. Since Yann's comment of 2026-12-08, "only 4 selected nodes can propagate the merge (of course anyone
  can merge=", that is a proposer that takes the full proof from a selected node. A proposer that merges the leaf
  proofs itself has one hop, and leaves them up to 8.8 s to arrive on a staking mini PC (section 7, "One hop instead
  of two"). The drawing does not show that case, and its <desc> states both. The pipeline figure of
  posts/charts/strawman_figures.py draws the one-hop case.

tree.svg, "The aggregation tree": the strawman's tree, 64 vote subnets, 4 aggregation subnets, the block of slot
s + 3 and, after it, a global topic.
- research/strawman/README.md 3.4, research/strawman/results/round-length.md section 7, and
  research/strawman/results/tree.txt sections 1 and 2, "Option 2 with k = 4" at 32-slot rounds: 64 vote subnets; 16
  leaf aggregators per aggregation subnet, each proving 4 vote subnets, so each aggregation subnet holds one full
  cover and every vote has 4 aggregators, one per aggregation subnet. On each aggregation subnet the 16 leaf proofs
  are merged into one full proof, 16 -> 1.
- From there on the figure follows Yann's comments of 2026-12-08 on the draft of posts/pq-dc-strawman.md, as
  sections 3 and 4 of that post now have them. Who merges: "only 4 selected nodes can propagate the merge (of course
  anyone can merge=". What the block of slot s + 3 holds, one full proof: "importantly, that proof can already
  contain all attestations of the slot in the good case. The 4 subnets give redundancy". Its proposer: "it has no
  aggregation subnet intriniscally, but can slecte between 0 and 4". The merge of the four full proofs into the best
  aggregate, 4 -> 1 and voluntary: "no, that's only for the global topic, that comes after slot s+3". So the global
  topic and that merge are drawn after the block, behind a dashed line, paler and with dashed outlines, and are
  labelled as after slot s + 3 and off the critical path. The best aggregate is there for whoever missed votes, such
  as a later proposer. The figure of 2026-12-04 sent every full proof to the global topic before the block, had past
  proposers fill gaps there, and had a weak proposer read the topic and one aggregation subnet and a strong one all
  four. All of that is gone.

round.svg, "A round of 32 slots": one cohort per slot, heights that float, and the fast path, later.
- research/strawman/results/round-length.md sections 5 and 8: k = 3 at 12 s slots, with the reference's source rule
  (a block is an FG source from the support cutoff of the slot after it): 26 slots per height and 774 s from a block
  to finality at 95 % participation, drawn as "about 13 minutes". A height needs 23 cohorts at 95 % (2/3 of 32 slots'
  votes). A height opened in the block of slot 1 is first voted for by the cohort of slot 2, and the 23rd cohort from
  there, slot 24's, is in the block of slot 27: the next height opens after slot 26. The 774 s are a mean over
  blocks, and the figure says so: a block waits 150 s on average for the next target and is final two heights,
  624 s, after it (section 8, "The mean over blocks, in its two parts").
- Until 2026-12-08 the figure set its 13 minutes "against about 16 minutes for Gasper today", 954 s. The round
  figure in the draft of posts/pq-dc-strawman.md ended on the same comparison, "A block is final about 13 minutes
  after it is proposed, against about 16 for Gasper today." Yann on that sentence, 2026-12-08: "Also remove the last
  sentence, its' wrong: gasper finalizes in 13 minutes also, the 16 minutes come from the inclusion delay." So this
  figure gives the strawman's time alone, and overview.md compares like for like, with the numbers of section 8.
- The fast path with 70 % of the stake on it, section 8: a height every 2 slots and 54 s from a block to finality if
  fast aggregates are includable 4 s after the support cutoff, every 3 slots and 84 s if they need 16 s, drawn as
  "about 1 to 1.5 minutes". Carrying the same votes faster saves 2 slots per height, 24 against 26 (section 8). The
  fast path itself: research/strawman/README.md 3.7. Its subnet, "for example 10 Gbit/s": README.md, "In short", and
  Yann's updated write-up, research/strawman/write-up-updated.md L78, "in a say 10Gbit/s fast path subnet". From
  Yann's review of overview.md on 2026-12-04, as relayed: the 10 Gbit/s is an example, and once the fast path carries
  a vote every slot the regular path is the fallback.
"""

import math
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent
FONT = "system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
WIDTH = 760

LIGHT = dict(surface="#fcfcfb", ink="#0b0b0b", ink2="#52514e", muted="#898781", grid="#e1e0d9",
             axis="#c3c2b7", border="rgba(11,11,11,0.10)", s1="#2a78d6", s2="#eb6834", s3="#9e9d95")
DARK = dict(surface="#1a1a19", ink="#f0efec", ink2="#c3c2b7", muted="#898781", grid="#2c2c2a",
            axis="#383835", border="rgba(255,255,255,0.10)", s1="#3987e5", s2="#d95926", s3="#77766f")
NET = ' fill-opacity="0.4"'  # the light fill: on the network; a solid fill is proving or merging

SLOT = 12.0  # seconds


def bps(v):
    return v * SLOT / 10_000


# PQ Gasper, ethereum/consensus-specs at c8608e5 (branch pq)
VOTE_DUE = bps(2500)         # ATTESTATION_DUE_BPS_GLOAS, specs/gloas/validator.md L43
CUTOFF = bps(4000)           # AGGREGATION_CUTOFF_BPS, specs/_features/pq/validator.md L91
AGGREGATE_DUE = bps(6000)    # AGGREGATE_DUE_BPS_PQ, L92
DELAY = bps(500)             # AGGREGATOR_DELAY_BPS, L93: the p-th of a committee's aggregators is p delays later
AGGREGATORS = 4              # AGGREGATORS_PER_COMMITTEE, specs/_features/pq/beacon-chain.md L389
INCLUSION_DELAY = 2          # MIN_ATTESTATION_INCLUSION_DELAY_PQ, specs/_features/pq/beacon-chain.md L451

# PQ-DC strawman, round-length.md section 7
SUPPORT_CUTOFF = bps(5000)   # SUPPORT_CUTOFF_BPS, specs/_features/eip8453/fork-choice/local-store.md L71
SEND = 4.0                   # votes sent within 4 s of the support cutoff
AGG_CUTOFF = 18.0            # the leaf aggregators' cutoff, a slot after the support cutoff
LEAF, MERGE = 5.0, 4.0       # a leaf proof of 1,953 signatures and a merge of 16 -> 1 on a staking mini PC
HOP = 1.0                    # per hop, a budget; a proposer that takes the full proof from a selected node has two
ONE_HOP = 8.8                # the one hop of a proposer that merges the leaf proofs itself: the most it can leave them
                             # on a staking mini PC (section 7, "One hop instead of two")

# The tree, README.md 3.4, round-length.md section 7 and tree.txt sections 1 and 2
VOTE_SUBNETS = 64
AGG_SUBNETS = 4
LEAVES = 16                  # leaf aggregators per aggregation subnet, each proving 64 / 16 = 4 vote subnets
SELECTED = 4                 # nodes per aggregation subnet that propagate its full proof (Yann, 2026-12-08)

# The round, round-length.md sections 5 and 8
ROUND = 32                   # slots
K = 3                        # a cohort is in the block k slots after its own
P = 0.95                     # participation
TO_FINAL = 774               # s from a block to finality on the regular path at 95 %, as a mean over blocks
FAST = (54, 84)              # s from a block to finality on the fast path, with a height every
FAST_HEIGHT = (2, 3)         # 2 or 3 slots
FAST_SHARE = 70              # % of the stake on the fast path, for those


def paint(fill=None, stroke=None):
    """Light colours as attributes, for renderers without CSS; the classes switch both palettes."""
    out, cls = [], []
    if fill:
        out.append(f'fill="{LIGHT[fill]}"')
        cls.append(f"f-{fill}")
    if stroke:
        out.append(f'stroke="{LIGHT[stroke]}"')
        cls.append(f"k-{stroke}")
    return " ".join(out + [f'class="{" ".join(cls)}"'])


def n(v):
    """A coordinate, at most two decimals."""
    return f"{v:.2f}".rstrip("0").rstrip(".")


def text(x, y, s, size=13, fill="ink", weight=400, anchor="start"):
    w = f' font-weight="{weight}"' if weight != 400 else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'<text x="{n(x)}" y="{n(y)}" font-size="{size}"{w}{a} {paint(fill)}>{escape(s)}</text>'


def rich(x, y, parts, size=12, anchor="start"):
    """One line in several colours and weights: parts are (string, colour, weight). A colour of None keeps the
    string's width but hides it: a hanging indent that holds in any font."""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    spans = []
    for s, c, w in parts:
        weight = f' font-weight="{w}"' if w != 400 else ""
        look = 'visibility="hidden"' if c is None else paint(c)
        spans.append(f"<tspan{weight} {look}>{escape(s)}</tspan>")
    return f'<text x="{n(x)}" y="{n(y)}" font-size="{size}"{a}>{"".join(spans)}</text>'


def line(x1, y1, x2, y2, stroke, width=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke-width="{width}"{d} '
            f'{paint(stroke=stroke)}/>')


def rect(x, y, w, h, fill=None, stroke=None, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"{extra} {paint(fill, stroke)}/>'


def head(x, y, dx, dy, colour, size=7):
    """An arrowhead with its tip at (x, y), pointing along (dx, dy)."""
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    bx, by, px, py = x - ux * size, y - uy * size, -uy * size * 0.45, ux * size * 0.45
    return f'<polygon points="{n(x)},{n(y)} {n(bx + px)},{n(by + py)} {n(bx - px)},{n(by - py)}" {paint(colour)}/>'


def arrow(x1, y1, x2, y2, colour, width=1.25, dash=None, size=7):
    """A straight arrow whose tip is at (x2, y2)."""
    d = math.hypot(x2 - x1, y2 - y1)
    ex, ey = x2 - (x2 - x1) / d * (size - 1), y2 - (y2 - y1) / d * (size - 1)
    return line(x1, y1, ex, ey, colour, width, dash) + head(x2, y2, x2 - x1, y2 - y1, colour, size)


def svg(height, title, desc, body):
    def rules(p):
        return "".join(f".f-{k}{{fill:{v}}}.k-{k}{{stroke:{v}}}" for k, v in p.items())

    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" '
        f'role="img" aria-labelledby="t d" font-family="{FONT}">',
        f'<title id="t">{escape(title)}</title>',
        f'<desc id="d">{escape(desc)}</desc>',
        f"<style>text{{font-variant-numeric:tabular-nums}}{rules(LIGHT)}"
        f"@media (prefers-color-scheme: dark){{{rules(DARK)}}}</style>",
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="12" {paint("surface", "border")}/>',
        *body,
        "</svg>",
        "",
    ])


def s(v):
    """Seconds as the figures write them: 3.0, 4.8, 18."""
    return f"{v:.1f}" if v != int(v) or v < 10 else f"{v:g}"


def legend(x, y, kinds=("net", "cpu")):
    """The key the three figures share, from x on the baseline y: a light fill for what is on the network, a solid
    fill for proving or merging."""
    out = []
    for kind in kinds:
        out += [rect(x, y - 9, 18, 10, "s3", extra=NET if kind == "net" else ""),
                text(x + 24, y, {"net": "on the network", "cpu": "proving or merging"}[kind], 12, "ink2")]
        x += 140
    return out


def time_budget():
    x0, x1, span = 48, 708, 3 * SLOT      # 0 s and 36 s
    bar = 14

    def x(t):
        return x0 + (x1 - x0) * t / span

    def bars(steps, y, c, h=bar):
        """A cohort's steps (t0, t1, 'net' or 'cpu') as bars from y down, clipped at the end of the axis."""
        return [rect(x(t0), y, x(min(t1, span)) - x(t0), h, c, extra=NET if kind == "net" else "")
                for t0, t1, kind in steps if t0 < span]

    def block(t, y):
        """A block at time t, beside a bar that starts at y."""
        return rect(x(t) - 1.5, y - 4, 3, bar + 8, "ink")

    def cutoff(t, y0, y1, what):
        """A cutoff at time t: a line from y0 down to y1, labelled at its top."""
        return [line(x(t), y0, x(t), y1, "ink", 1.25),
                rich(x(t) + 6, y0 + 10, [(f"{t:g} s: ", "ink", 600), (what, "ink2", 400)])]

    # PQ Gasper, drawn for the last of a committee's four aggregators, whose votes travel until 6.6 s
    last = (AGGREGATORS - 1) * DELAY
    reach = (CUTOFF - VOTE_DUE, CUTOFF + last - VOTE_DUE)               # 1.8 to 3.6 s
    prove = AGGREGATE_DUE - CUTOFF                                      # 2.4 s
    gasper_block = INCLUSION_DELAY * SLOT
    gasper = [(VOTE_DUE, CUTOFF + last, "net"), (CUTOFF + last, AGGREGATE_DUE + last, "cpu")]
    # PQ-DC strawman, at a staking mini PC's times, for a proposer that takes the full proof from a selected node:
    # two hops, the leaf proofs to that node and the full proof to the proposer
    leaf_ready = AGG_CUTOFF + LEAF + HOP
    full_ready = leaf_ready + MERGE + HOP
    dc_block = math.ceil(full_ready / SLOT) * SLOT
    reach_dc = (AGG_CUTOFF - SUPPORT_CUTOFF - SEND, AGG_CUTOFF - SUPPORT_CUTOFF)   # 8 to 12 s

    def cohort(shift):
        return [(SUPPORT_CUTOFF + shift, AGG_CUTOFF + shift, "net"),
                (AGG_CUTOFF + shift, AGG_CUTOFF + LEAF + shift, "cpu"),
                (AGG_CUTOFF + LEAF + shift, leaf_ready + shift, "net"),
                (leaf_ready + shift, leaf_ready + MERGE + shift, "cpu"),
                (leaf_ready + MERGE + shift, full_ready + shift, "net")]

    body = []
    for i in range(4):
        t = i * SLOT
        body += [text(x(t), 26, "slot i" + (f"+{i}" if i else ""), 13, "ink", 600, "middle"),
                 line(x(t), 32, x(t), 40, "axis")]

    # PQ Gasper: one lane, under its cutoff at 3 s
    g = 68                                  # the title's baseline
    a = g + 44                              # the top of the lane's bar
    body += [text(24, g, "PQ Gasper (the pq spec)", 13.5, "ink", 600),
             *cutoff(VOTE_DUE, g + 12, a + bar + 3, "votes due, fork choice needs them"),
             *bars(gasper, a, "s2"),
             text(x(CUTOFF + last + prove / 2), a - 6, f"{s(prove)} s to prove", 12, "ink2", anchor="middle"),
             arrow(x(AGGREGATE_DUE + last) + 4, a + bar / 2, x(gasper_block) - 3, a + bar / 2, "ink2"),
             text(x((AGGREGATE_DUE + last + gasper_block) / 2), a - 6, "aggregates travel", 12, "ink2",
                  anchor="middle"),
             block(gasper_block, a),
             text(x(gasper_block) + 9, a + bar / 2 + 4.5, f"in the block of slot i+{INCLUSION_DELAY}", 12, "ink", 600),
             text(x(VOTE_DUE), a + bar + 16, f"{s(reach[0])}–{s(reach[1])} s to reach the aggregators, who stop at "
                  f"{s(CUTOFF)}–{s(CUTOFF + last)} s", 12, "ink2")]

    # PQ-DC strawman: one lane, under its cutoff at 18 s, then the next two cohorts
    d = a + bar + 58                        # the title's baseline
    p = d + 44                              # the top of the lane's bar
    body += [text(24, d, "PQ-DC strawman", 13.5, "ink", 600),
             *cutoff(AGG_CUTOFF, d + 12, p + bar + 3, "the leaf aggregators stop collecting"),
             *bars(cohort(0), p, "s1"),
             text(x(SUPPORT_CUTOFF), p - 6, f"{reach_dc[0]:g}–{reach_dc[1]:g} s to the leaf aggregators", 12, "ink2"),
             text(x(AGG_CUTOFF) + 6, p - 6, "a slot to prove and merge", 12, "ink2"),
             arrow(x(full_ready) + 4, p + bar / 2, x(dc_block) - 3, p + bar / 2, "ink2"),
             block(dc_block, p),
             text(x(SUPPORT_CUTOFF), p + bar + 16, f"sent {SUPPORT_CUTOFF:g}–{SUPPORT_CUTOFF + SEND:g} s into slot i",
                  12, "ink2"),
             text(x(dc_block), p + bar + 16, f"in the block of slot i+{int(dc_block / SLOT)}", 12, "ink", 600, "end")]
    rows = [p + bar + 34, p + bar + 50]     # the cohorts of slots i+1 and i+2, in thinner bars
    for i, y in enumerate(rows):
        body += bars(cohort((i + 1) * SLOT), y, "s1", 10)
    body.append(text(x0, rows[1] + 1, "a new cohort every slot: three in flight", 12, "ink2"))

    # axis and legend
    axis_y = rows[1] + 10 + 26
    body.append(line(x0, axis_y, x1, axis_y, "axis"))
    body += [line(x(t), axis_y, x(t), axis_y + 4, "axis") for t in range(0, 37, 3)]
    body += [text(x(t), axis_y + 18, f"{t}" + (" s" if t == 36 else ""), 12, "muted", anchor="middle")
             for t in range(0, 37, 6)]
    ky = axis_y + 42
    body += [text(24, ky, "Seconds from the start of slot i", 12.5, "ink2"), *legend(456, ky)]

    desc = (f"Two timelines on one axis from 0 to {span:g} s, with slots i to i+3 starting at 0, 12, 24 and 36 s. "
            f"PQ Gasper (the pq spec): a cutoff at {VOTE_DUE:g} s, where votes are due because fork choice needs "
            f"them; they have {s(reach[0])} to {s(reach[1])} s to reach the aggregators, who stop collecting at "
            f"{s(CUTOFF)} to {s(CUTOFF + last)} s, then {s(prove)} s to prove; the aggregates travel to the block of "
            f"slot i+{INCLUSION_DELAY}, at {gasper_block:g} s, which includes them. The bars follow the last of a "
            f"committee's four aggregators. PQ-DC strawman: votes are sent {SUPPORT_CUTOFF:g} to "
            f"{SUPPORT_CUTOFF + SEND:g} s into slot i and have {reach_dc[0]:g} to {reach_dc[1]:g} s to reach the leaf "
            f"aggregators, who stop collecting at a cutoff at {AGG_CUTOFF:g} s; then a slot to prove and merge, drawn "
            f"at a staking mini PC's times with {HOP:g} s per hop and done by {full_ready:g} s; the block of slot "
            f"i+{int(dc_block / SLOT)}, at {dc_block:g} s, includes them. That is a proposer that takes the full "
            f"proof from a selected node, with two hops: the leaf proofs to that node, then the full proof to the "
            f"proposer. A proposer that merges the leaf proofs itself has one hop, and on a staking mini PC it leaves "
            f"them up to {ONE_HOP:g} s to arrive; the figure does not draw it. Two thinner rows below show the "
            f"cohorts of slots i+1 and i+2, 12 and 24 s later: a new cohort every slot, three in flight. A light fill "
            f"is on the network, a solid fill is proving or merging.")
    return svg(ky + 18, "One cohort's votes, from signing to the block: PQ Gasper against the PQ-DC strawman", desc,
               body)


def tree():
    gx, gy, pitch, cell = 24, 64, 17, 13      # the 8 x 8 grid of vote subnets
    hi = (7, 7)                               # the highlighted vote subnet: column 8, row 8
    bx, top, gap = 212, 70, 48                # the aggregation subnets: left edge, first top, pitch
    rad, step = 5, 13                         # their leaf aggregators, two rows of 8
    px, pw = 420, 12                          # the full proofs, one per aggregation subnet: left edge, side
    kx, kw = 475, 36                          # the block: left edge, side
    cut = 578                                 # the dashed line after the block
    lx = cut + 12                             # the left edge of what comes after it
    late = ' fill-opacity="0.15" stroke-dasharray="3 3"'   # after the block: a paler fill and a dashed outline
    tops = [top + k * gap for k in range(AGG_SUBNETS)]
    mids = [t + 13 for t in tops]
    gm = (mids[0] + mids[-1]) / 2
    side = math.isqrt(VOTE_SUBNETS)
    ly = gy + side * pitch + 18               # the first line under the grid
    notes = [ly + 40 + 16 * i for i in range(4)]   # the baselines of the notes under the other columns
    body = [text(gx, 28, f"{VOTE_SUBNETS} vote subnets", 13.5, "ink", 600),
            text(bx, 28, f"{AGG_SUBNETS} aggregation subnets", 13.5, "ink", 600),
            text(bx, 46, f"{LEAVES} leaf aggregators each", 12, "ink2"),
            text(px, 28, f"Block of slot s + {K}", 13.5, "ink", 600),
            text(px, 46, "holds one full proof", 12, "ink2"),
            line(cut, 16, cut, notes[-1] + 8, "muted", 1, "3 3"),
            text(lx, 28, "Global topic", 13.5, "ink2", 600),
            text(lx, 46, f"after slot s + {K},", 12, "ink2"),
            text(lx, 62, "off the critical path", 12, "ink2")]

    for r in range(side):
        for c in range(side):
            on = (c, r) == hi
            body.append(rect(gx + c * pitch, gy + r * pitch, cell, cell, "s1", "ink" if on else None,
                             NET + (' stroke-width="2"' if on else "")))
    hx, hy = gx + hi[0] * pitch + cell, gy + hi[1] * pitch + cell / 2   # right edge of the highlighted subnet

    # each aggregation subnet: its leaf aggregators, the vote's own in ink, then the merge 16 -> 1 into its full
    # proof, which the selected nodes propagate
    cx0 = bx + rad + 1
    jx = px + pw + 12                         # where the lines from the full proofs join
    for t, ty in zip(tops, mids):
        for j in range(LEAVES):
            body.append(f'<circle cx="{n(cx0 + (j % 8) * step)}" cy="{n(t + 6 + (j // 8) * 14)}" r="{rad}" '
                        f'{paint("ink" if j == 0 else "s1")}/>')
        tx = cx0 + 8 * step - 2
        body += [f'<polygon points="{n(tx)},{n(ty - 7)} {n(tx + 12)},{n(ty)} {n(tx)},{n(ty + 7)}" {paint("s1")}/>',
                 text(tx + 18, ty + 4.5, f"{LEAVES} → 1", 12.5, "ink", 600),
                 arrow(tx + 66, ty, px - 1, ty, "s1"),
                 rect(px, ty - pw / 2, pw, pw, "s1", extra=NET),
                 line(px + pw + 2, ty, jx, ty, "ink2", 1.25),
                 line(hx + 1, hy, cx0 - rad - 1, t + 6, "ink", 1.25)]

    # the block of slot s + 3 holds one of the four full proofs
    body += [line(jx, mids[0], jx, mids[-1], "ink2", 1.25),
             arrow(jx, gm, kx - 2, gm, "ink2"),
             rect(kx, gm - kw / 2, kw, kw, "surface", "ink", ' stroke-width="1.5"'),
             rect(kx + (kw - pw) / 2, gm - pw / 2, pw, pw, "s1", extra=NET)]

    # after the block, paler and dashed: the four full proofs again, the voluntary merge 4 -> 1, drawn hollow, and
    # the best aggregate on the global topic
    qx, mx, gtx, gtw, best = lx + 2, lx + 28, 706, 26, 14
    qj = qx + pw + 8                          # where the lines from these full proofs join
    for ty in mids:
        body += [rect(qx, ty - pw / 2, pw, pw, "s1", "s1", late), line(qx + pw + 1, ty, qj, ty, "s1")]
    body += [line(qj, mids[0], qj, mids[-1], "s1", 1, "3 3"),
             line(qj, gm, mx, gm, "s1"),
             f'<polygon points="{n(mx)},{n(gm - 7)} {n(mx + 12)},{n(gm)} {n(mx)},{n(gm + 7)}" stroke-width="1.25" '
             f'{paint("surface", "s1")}/>',
             text(mx + 18, gm + 4.5, f"{AGG_SUBNETS} → 1", 12.5, "ink2", 600),
             arrow(mx + 58, gm, gtx - 2, gm, "s1", 1.25, "3 3"),
             rect(gtx, mids[0] - 12, gtw, mids[-1] - mids[0] + 24, "s1", "s1", late),
             rect(gtx + (gtw - best) / 2, gm - best / 2, best, best, "s1", extra=NET)]

    # under the grid: what the highlight means
    body += [text(gx + side * pitch - 4, ly, "one vote's subnet", 12, "ink", 600, "end"),
             text(gx, ly + 24, "every vote has", 12, "ink"),
             text(gx, ly + 40, f"{AGG_SUBNETS} aggregators, one per", 12, "ink"),
             text(gx, ly + 56, "aggregation subnet", 12, "ink")]

    # under the other columns: who merges, what the block holds and who proposes it, and what the global topic is for
    body += [rich(bx, notes[0], [(f"{LEAVES} → 1: ", "ink", 600), ("anyone can merge,", "ink2", 400)]),
             text(bx, notes[1], f"{SELECTED} selected nodes propagate", 12, "ink2"),
             text(bx, notes[2], "the full proof;", 12, "ink2"),
             text(bx, notes[3], f"the {AGG_SUBNETS} subnets give redundancy", 12, "ink2"),
             text(px, notes[0], "in the good case it holds", 12, "ink2"),
             text(px, notes[1], "all the slot's votes;", 12, "ink2"),
             text(px, notes[2], f"its proposer joins 0 to {AGG_SUBNETS}", 12, "ink2"),
             text(px, notes[3], "aggregation subnets", 12, "ink2"),
             text(lx, notes[0], "voluntary: the best", 12, "ink2"),
             text(lx, notes[1], "aggregate, for whoever", 12, "ink2"),
             text(lx, notes[2], "missed votes, such as", 12, "ink2"),
             text(lx, notes[3], "a later proposer", 12, "ink2")]
    ky = notes[-1] + 34
    body += legend(456, ky)

    desc = (f"Left: the {VOTE_SUBNETS} vote subnets as an 8 by 8 grid of light squares. One vote's subnet is outlined, "
            f"with lines to its {AGG_SUBNETS} aggregators: every vote has {AGG_SUBNETS} aggregators, one per "
            f"aggregation subnet. Middle: {AGG_SUBNETS} aggregation subnets of {LEAVES} leaf aggregators each, drawn "
            f"as solid dots; on each, the leaf proofs are merged {LEAVES} to 1 into one full proof, a light square: "
            f"anyone can merge, and {SELECTED} selected nodes propagate the full proof; the {AGG_SUBNETS} subnets "
            f"give redundancy. A bracket joins the {AGG_SUBNETS} full proofs, and an arrow leads from it to the block "
            f"of slot s + {K}, a box that holds one full proof: in the good case it holds all the slot's votes. Its "
            f"proposer joins 0 to {AGG_SUBNETS} aggregation subnets. Right of a dashed line, paler and with dashed "
            f"outlines: the global topic, after slot s + {K} and off the critical path. The {AGG_SUBNETS} full proofs "
            f"are drawn again and merged {AGG_SUBNETS} to 1, a voluntary merge drawn hollow, into the best aggregate, "
            f"which is on the global topic for whoever missed votes, such as a later proposer. A light fill is on the "
            f"network, a solid fill is proving or merging.")
    return svg(ky + 18, f"The aggregation tree: {VOTE_SUBNETS} vote subnets, {AGG_SUBNETS} aggregation subnets, the "
               f"block of slot s + {K} and, after it, a global topic", desc, body)


def round_figure():
    x0, w = 84, 18                            # left edge of slot 1, slot width
    extra = 3                                 # slots of the next round shown

    def c(slot):                              # the middle of a slot, where its cohort's votes are drawn
        return x0 + (slot - 0.5) * w

    def start(slot):                          # the start of a slot, where its block is
        return x0 + (slot - 1) * w

    def minutes(sec):                         # to the nearest half minute
        return round(sec / 30) / 2

    quorum = math.ceil(ROUND * 2 / 3 / P)     # cohorts for 2/3 of the votes: 23 at 95 %
    opens = 1 + quorum + K                    # first voters from slot 2; the 23rd's block: slot 27, after slot 26
    per_height = quorum + K                   # 26 slots per height (round-length.md section 8)
    ry, tick, bar_top, bar_h = 74, 124, 166, 14   # the round's bracket, the blocks' ticks, the votes' bars
    fast = 240                                # the top of the fast-path subnet's bar
    lead = "a vote every slot: "              # the fast path's last line hangs under the text after it

    body = [text(24, 28, "Regular path", 13.5, "ink", 600),
            text(24, 47, f"about {minutes(TO_FINAL):g} minutes from a block to finality at {P * 100:g} % "
                         "participation, as an average over blocks", 12, "ink2")]
    # the round
    rx0, rx1 = start(1), start(ROUND + 1)
    mid, gap = (rx0 + rx1) / 2, 112           # gap: half the room left for the label
    body += [line(rx0, ry, mid - gap, ry, "axis"), line(mid + gap, ry, rx1, ry, "axis"),
             line(rx0, ry - 5, rx0, ry + 5, "axis"), line(rx1, ry - 5, rx1, ry + 5, "axis"),
             text(mid, ry + 4, f"one round: {ROUND} slots, {ROUND * SLOT / 60:g} minutes", 12, "ink2",
                  anchor="middle")]
    # the blocks, one at the start of each slot, and the one that opens the next height
    qx = start(opens)
    body += [text(24, tick + 10, "blocks", 12, "ink2"), text(24, bar_top + 11, "votes", 12, "ink2")]
    body += [line(start(slot), tick, start(slot), tick + 12, "ink2", 1.5)
             for slot in range(1, ROUND + extra + 1) if slot != opens]
    body += [line(qx, ry + 12, qx, tick, "ink", 1.25), rect(qx - 1.5, tick, 3, 12, "ink"),
             text(qx - 8, ry + 26, "2/3 of the votes on chain:", 12, "ink", 600, "end"),
             text(qx - 8, ry + 42, "the next height opens, mid-round", 12, "ink2", anchor="end")]
    # each cohort's votes, and their way into the block k slots later
    body += [rect(c(slot) - 5, bar_top, 10, bar_h, "s1", extra=NET) for slot in range(1, ROUND + 1)]
    for slot in (1, 2, 3, 4, ROUND - 2):
        sx, ex, sy, ey = c(slot), start(slot + K), bar_top - 2, tick + 14
        body += [f'<path d="M{n(sx)},{n(sy)} C{n(sx)},{n(sy - 16)} {n(ex)},{n(ey + 20)} {n(ex)},{n(ey + 6)}" '
                 f'fill="none" stroke-width="1.25" {paint(stroke="s1")}/>', head(ex, ey, 0, -1, "s1", 6)]
    body.append(text(start(K + 5) + 8, bar_top - 10, f"in the block {K} slots later", 12, "ink2"))
    body += [text(c(slot), bar_top + bar_h + 18, f"{slot}", 11.5, "muted", anchor="middle")
             for slot in [1] + list(range(4, ROUND + 1, 4))]
    body.append(text(WIDTH - 24, bar_top + bar_h + 18, "next round", 11.5, "muted", anchor="end"))

    # the fast path: the same votes, from every validator, on a subnet of their own
    body.append(text(24, fast - 12, "Fast path, later", 13.5, "ink", 600))
    for slot in range(6, ROUND - 4, 4):      # cohorts 6 to 26, clear of the slot numbers
        body.append(arrow(c(slot), bar_top + bar_h + 3, c(slot), fast - 2, "s1", 1.25, size=6))
    body += [rect(24, fast, WIDTH - 48, 20, "s1", extra=NET),
             text(32, fast + 14, "every validator also sends its vote to a fast-path subnet, for example 10 Gbit/s; "
                                 "builders aggregate it", 12, "ink"),
             rich(24, fast + 44, [("same votes, faster: ", "ink", 600),
                                  (f"up to {K - 1} slots less per height", "ink2", 400)]),
             rich(24, fast + 64, [(lead, "ink", 600),
                                  (f"a height every {FAST_HEIGHT[0]}–{FAST_HEIGHT[1]} slots, and about "
                                   f"{minutes(FAST[0]):g} to {minutes(FAST[1]):g} minutes from a block to finality",
                                   "ink2", 400)]),
             rich(24, fast + 80, [(lead, None, 600), (f"with {FAST_SHARE} % of the stake on it; ", "ink2", 400),
                                  ("the regular path becomes the fallback", "ink", 600)])]
    ky = fast + 114
    body += legend(WIDTH - 24 - 116, ky, ("net",))

    desc = (f"Regular path: about {minutes(TO_FINAL):g} minutes from a block to finality at {P * 100:g} % "
            f"participation, as an average over blocks. A round of "
            f"{ROUND} slots, {ROUND * SLOT / 60:g} minutes: a row of blocks, one at the start of each slot, and "
            f"below it the votes of one cohort per slot, with the slots numbered 1 to {ROUND} (every fourth "
            f"labelled), then the next round. Arrows take the votes of the cohorts of slots 1 to 4 and {ROUND - 2} "
            f"into the block {K} slots later. At {P * 100:g} % participation the block of slot {opens}, after slot "
            f"{opens - 1}, carries two thirds of the votes, and the next height opens there, mid-round: "
            f"{per_height} slots per height. Fast path, later: arrows from several cohorts to a light bar, a "
            f"fast-path subnet, for example 10 Gbit/s, to which every validator also sends its vote and where "
            f"builders aggregate it. The same votes, faster: up to {K - 1} slots less per height. A vote every slot: "
            f"a height every {FAST_HEIGHT[0]} to {FAST_HEIGHT[1]} slots, and about {minutes(FAST[0]):g} to "
            f"{minutes(FAST[1]):g} minutes from a block to finality with {FAST_SHARE} % of the stake on the fast "
            f"path; the regular path then becomes the fallback. A light fill is on the network.")
    return svg(ky + 18, f"A round of {ROUND} slots: one cohort per slot, floating heights, and a fast path on top",
               desc, body)


def main():
    for name, build in (("time-budget", time_budget), ("tree", tree), ("round", round_figure)):
        (OUT / f"{name}.svg").write_text(build(), encoding="utf-8")
        print("wrote", OUT / f"{name}.svg")


if __name__ == "__main__":
    main()
