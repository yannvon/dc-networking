"""Part D: item 6 of Yann's write-up of 2026-12-03, the cap on a final aggregate. Stdlib only: python3 final_aggregate.py >> ../results/tree.txt

Yann's cap: "an attestation data and bitfield of up to say `max (8 * 128kB / subslots_per_round, 16kB)`
(compressed)". Read here as: the data and bitfields of all attestations in one block's final
aggregate, not counting the proof, with subslots_per_round = subrounds per round. kB is taken
as KiB (128 KiB = 2^20 bits, 16 KiB = 2^17 bits = MAX_VALIDATORS_PER_AGGREGATE bits); the
kB = 1,000 B reading is printed once next to it.

All of it is the agent's own bitlist arithmetic: raw SSZ bits, the entropy floor (no code can do
better on average for absences or votes scattered at random), and one plain code (a list of the
absent validators' positions at fixed width). No figure of the unpublished bitfield compression
research is used. The participation and fork scenarios are assumptions, named where they are used.
"""
import math

KIB = 1024
V_LIST = (1_000_000, 716_800)
ROUND_LENGTHS = (8, 32)
SUBROUNDS = (8, 16, 32)

# reference spec: ethereum/consensus-specs pq branch at c8608e5, specs/_features/eip8453 (constants in pq/ where shared)
COMMITTEES_PER_ROUND = 2_048          # beacon-chain.md L480
MAX_VALIDATORS_PER_AGGREGATE = 131_072  # beacon-chain.md L481
MAX_ATTESTATIONS_PQ = 16              # pq/beacon-chain.md L467; eip8453/beacon-chain.md L2267
DATA = (8 + 32) + 1 + (8 + 32)        # AttestationData: target HeightCheckpoint, timeout, finality HeightCheckpoint (L601-L616, L778-L781)
COMMITTEE_BITS = COMMITTEES_PER_ROUND // 8   # AttestationCommitteeBits, a 2,048-bit vector (L247-L256)
ROUND_EPOCH = 8 + 8                   # Attestation.round and .epoch
ADDRESS = 3                           # the agent's (subround, committee) or (subround) address for one entry, bytes

# section 6, added 2026-12-08
CAPS_KIB = (16, 32, 64)               # Yann's outline of 2026-12-08: "Bitfield constraint - to say 16kB or 64kB"; 32 is section 1's
LEAF_COMMITTEES = 4                   # a leaf aggregator proves 4 vote subnets, one committee each (README 3.4)
MAX_ATTESTATIONS_ELECTRA = 8          # today: ethereum/consensus-specs master at 5b3e787 (2026-12-07), specs/electra/beacon-chain.md L324


def cap_bytes(subrounds, kb=KIB):
    return max(8 * 128 * kb // subrounds, 16 * kb)


def H(*shares):
    """Entropy in bits of a distribution given by its shares (the rest of 1 is one more outcome)."""
    rest = 1 - sum(shares)
    out = 0.0
    for p in (*shares, rest):
        if p > 1e-12:
            out -= p * math.log2(p)
    return out


def floor_bytes(n, *shares):
    """Entropy floor for n validators whose votes split by `shares` (the rest absent)."""
    return n * H(*shares) / 8


def separate_floor_bytes(n, shares):
    """One sparse bitfield per vote value, each at its own floor."""
    return sum(n * H(p) / 8 for p in shares)


def absent_list_bytes(n, p):
    """A plain code: the positions of the validators that did not vote (or did, if fewer), at fixed width,
    or the raw bits when those are smaller."""
    width = math.ceil(math.log2(n))
    return min(min(p, 1 - p) * n * width / 8, n / 8)


def kib(b):
    return f"{b / KIB:.1f} KiB"


def section_cap():
    print("# 1. What the cap allows")
    for s in SUBROUNDS:
        c = cap_bytes(s)
        print(f"{s} subrounds per round: cap {kib(c)} ({cap_bytes(s, 1000) / 1000:.0f} kB with kB = 1,000 B, "
              f"{(1 - cap_bytes(s, 1000) / c) * 100:.1f} % fewer bytes)")
        for V in V_LIST:
            n = V / s
            raw = n / 8
            print(f"  V = {V:,}: a subround has {n:,.0f} validators, {raw / KIB:.1f} KiB of raw bits for one vote value; "
                  f"the cap holds {c / raw:.2f} such raw bitlists; a full bitlist of V is {V / 8:,.0f} B")
    print()


def section_need():
    print("# 2. What one block has to carry against the cap: the subrounds that completed since the last block")
    print("scenarios (assumptions): one target at participation 99 / 95 / 90 / 80 / 67 %; forked: 8 targets at 90 % + 7 x 1 %, "
          "3 % absent; split: 8 targets of 12.5 % each, none absent")
    forked = (0.90,) + (0.01,) * 7
    split = (0.125,) * 8
    for V in V_LIST:
        for R in ROUND_LENGTHS:
            for s in SUBROUNDS:
                c = cap_bytes(s)
                per_slot = s / R                     # subrounds completed per slot
                n = max(V / s, V / R)                # new votes in the block that takes them: a whole subround at least
                entries = 8 * max(1, round(per_slot))
                overhead = entries * (DATA + ADDRESS)
                raw8 = 8 * n / 8 + overhead
                fork = separate_floor_bytes(n, forked) + overhead
                worst = separate_floor_bytes(n, split) + overhead
                one = floor_bytes(n, 0.95) + max(1, round(per_slot)) * (DATA + ADDRESS)
                print(f"V = {V:,}, {R}-slot rounds, {s} subrounds per round ({per_slot:g} per slot), cap {kib(c)}: "
                      f"{n:,.0f} new votes; 8 targets raw {kib(raw8)} = {raw8 / c * 100:.0f} % of the cap; "
                      f"forked at its floor {kib(fork)} = {fork / c * 100:.0f} %; split 8 ways {kib(worst)} = {worst / c * 100:.0f} %; "
                      f"one target at 95 %: {kib(one)}, so {c / one:.1f} such blocks' worth fit at the floor, "
                      f"{c / (n / 8 + DATA):.1f} raw")
    print("per block of 125,000 / 31,250 new votes (8- / 32-slot rounds at V = 1,000,000), one target:")
    for n in (125_000, 31_250):
        print(f"  {n:,}: raw {kib(n / 8)}; " + ", ".join(
            f"{p * 100:.0f} %: floor {kib(floor_bytes(n, p))}, plain code {kib(absent_list_bytes(n, p))}"
            for p in (0.99, 0.95, 0.90, 0.80, 2 / 3)))
        print(f"  {n:,}: forked, 8 targets: joint floor {kib(floor_bytes(n, *forked))}, one bitfield per target "
              f"{kib(separate_floor_bytes(n, forked))}; split 8 ways: joint floor {kib(floor_bytes(n, *split[:-1]))}, "
              f"one bitfield per target {kib(separate_floor_bytes(n, split))}")
    for V in V_LIST:
        leaf = V / 32 / 16                   # a leaf proof at PQ Gasper's load: one PQ Gasper committee
        print(f"an intermediate (leaf) aggregate at V = {V:,}: {leaf:,.0f} signers, raw bits {leaf / 8:,.0f} B per vote value, "
              f"{16 * KIB * 8 // math.ceil(leaf)} such vote values raw in 16 KiB")
    print()


def section_tight():
    print("# 3. Item 6 b): can the cap make progress wait for a large majority?")
    for V in V_LIST:
        for R in ROUND_LENGTHS:
            n = V / R
            sizes = {p: floor_bytes(n, p) for p in (0.1, 1 / 3, 0.5, 2 / 3, 0.9, 0.99)}
            print(f"V = {V:,}, {R}-slot rounds, one slot's votes, one target, floor: "
                  + ", ".join(f"{p * 100:.0f} %: {kib(b)}" for p, b in sizes.items()))
    print("the floor is the same at p and 1 - p, largest at 50 %, and grows with every extra target and backlog slot")
    print()


def section_worst():
    print("# 4. Item 6 d): the worst case of many vote values")
    for V in V_LIST:
        committee = V / COMMITTEES_PER_ROUND
        width = math.ceil(math.log2(committee))
        entry = DATA + ADDRESS + math.ceil(width / 8)
        print(f"V = {V:,}: a committee has {committee:.1f} members, so at most {math.ceil(committee)} vote values in one committee "
              f"(2^20 / 2^11 = {2 ** 20 // 2 ** 11}); the smallest entry, one vote with its data: {entry} B")
        for s in SUBROUNDS:
            c = cap_bytes(s)
            print(f"  cap {kib(c)} ({s} subrounds): up to {c // entry:,} distinct (data, committee) entries in one block, "
                  f"each its own signed message and proof statement")
        # the reference: 16 attestations, one data and one round each, at most 131,072 members of marked committees
        per_att = MAX_VALIDATORS_PER_AGGREGATE // math.ceil(committee)
        print(f"  reference: at most {MAX_ATTESTATIONS_PQ} vote values (data and round) per block; an attestation marks at most "
              f"{per_att} committees of {math.floor(committee)}{'' if committee == int(committee) else f' or {math.ceil(committee)}'} members, so at most "
              f"{MAX_ATTESTATIONS_PQ * per_att:,} statements per block; "
              f"raw bits at most {MAX_ATTESTATIONS_PQ * MAX_VALIDATORS_PER_AGGREGATE / 8 / KIB:.0f} KiB plus "
              f"{MAX_ATTESTATIONS_PQ} x ({COMMITTEE_BITS} + {DATA} + {ROUND_EPOCH}) B of committee bits, data, round and epoch")
    print()


def section_reference_fit():
    print("# 5. The reference's limits against one slot's votes")
    for V in V_LIST:
        committee = V / COMMITTEES_PER_ROUND
        for R in ROUND_LENGTHS:
            per_slot_committees = COMMITTEES_PER_ROUND // R
            members = per_slot_committees * committee
            per_att = math.floor(MAX_VALIDATORS_PER_AGGREGATE / members)
            atts_per_value = math.ceil(members / MAX_VALIDATORS_PER_AGGREGATE)
            print(f"V = {V:,}, {R}-slot rounds: a slot's {per_slot_committees} committees have {members:,.0f} members; "
                  f"one vote value of one slot takes {atts_per_value} attestation(s); one attestation holds {max(per_att, 0)} slot(s) "
                  f"of one value if they share a round; 8 values of one slot take {8 * atts_per_value} of the block's {MAX_ATTESTATIONS_PQ}; "
                  f"{per_slot_committees * 8:,} statements for 8 values")
    print(f"one round per aggregate: with 8-slot rounds a block that holds slots of two rounds needs separate attestations for them")
    print()


def joint_fit(n, per_data, cap):
    """The most attestation data that n validators can split evenly over under a cap, coded jointly: per attestation
    data its data and address, and log2(d) bits per validator to say which of the d it signed."""
    if per_data > cap:
        return 0
    d = 1
    while (d + 1) * per_data + n * math.log2(d + 1) / 8 <= cap:
        d += 1
    return d


def separate_fit(n, per_data, cap):
    """The same with one bitfield per attestation data, each at its own floor."""
    d = 0
    while (d + 1) * per_data + separate_floor_bytes(n, (1 / (d + 1),) * (d + 1)) <= cap:
        d += 1
    return d


def exact_bytes(n, counts):
    """What an enumerative code needs: log2 of the number of ways to pick groups of the given sizes among n
    validators (the rest absent), in bytes."""
    rest = n - sum(counts)
    bits = (math.lgamma(n + 1) - sum(math.lgamma(c + 1) for c in (*counts, rest))) / math.log(2)
    return bits / 8


def section_scopes():
    """Added 2026-12-08 by an agent, for item 5 of Yann's outline of that day (../post-outline-as-sent.md L13):
    caps of 16 and 64 kB, and how many attestation data they carry in each of his three scopes. The joint code and
    the enumerative sizes were added the same day, after his reply in the thread: "I don't care about raw bitfields,
    if there are many different attesation data, it also means bitfield is sparse and can be compressed, no?" and
    "best compression seems to do better than what you have?"."""
    R = 32
    per_slot = COMMITTEES_PER_ROUND // R
    forked = (0.90,) + (0.01,) * 7
    print("# 6. Caps of 16, 32 and 64 KiB against the three scopes (Yann, 2026-12-08), 32-slot rounds")
    print('Yann: "We encode bitfiled by (slot, committe_index) tuples (for sinlge committees concatenated, e.g., 4 for a basic '
          'aggregator, or (slot, _) for all committees, or (round, _) for entire round bitfield." An entry is one attestation data '
          f"({DATA} B), one address per bitfield ({ADDRESS} B, the agent's) and the bits. kB is taken as KiB, as in section 1; "
          f"32 KiB is section 1's cap at 32-slot rounds. A leaf (basic) aggregator proves {LEAF_COMMITTEES} of a slot's {per_slot} committees")
    print(f"today's beacon chain: 1 attestation data per aggregate on the network and at most {MAX_ATTESTATIONS_ELECTRA} per block "
          f"(MAX_ATTESTATIONS_ELECTRA); the reference: at most {MAX_ATTESTATIONS_PQ} per block (MAX_ATTESTATIONS_PQ)")
    for V in V_LIST:
        committee, slot = V / COMMITTEES_PER_ROUND, V / R
        bits_c, bits_s, bits_r = math.ceil(math.ceil(committee) / 8), math.ceil(slot / 8), math.ceil(V / 8)
        one = DATA + ADDRESS + bits_c
        leaf = DATA + LEAF_COMMITTEES * (ADDRESS + bits_c)
        whole_slot = DATA + ADDRESS + bits_s
        whole_round = DATA + ADDRESS + bits_r
        single = DATA + ADDRESS + math.ceil(math.ceil(math.log2(committee)) / 8)
        fork = separate_floor_bytes(slot, forked) + 8 * (DATA + ADDRESS)
        fork_joint = floor_bytes(slot, *forked) + 8 * (DATA + ADDRESS)
        leaf_n = LEAF_COMMITTEES * committee
        leaf_data = DATA + LEAF_COMMITTEES * ADDRESS
        print(f"V = {V:,}: raw bits of a committee {bits_c} B, of a slot {bits_s:,} B, of the round {bits_r:,} B; "
              f"an entry with raw bits: one committee {one} B, a leaf aggregator's {LEAF_COMMITTEES} committees {leaf} B, "
              f"a slot {whole_slot:,} B, the round {whole_round:,} B ({kib(whole_round)})")
        for c in CAPS_KIB:
            cap = c * KIB
            split = separate_fit(slot, DATA + ADDRESS, cap)
            print(f"  cap {c} KiB, attestation data carried with raw bits: {cap // one} of one committee each; "
                  f"{cap // leaf} of a leaf aggregator's {LEAF_COMMITTEES} committees; {cap // (per_slot * one)} for every one of a "
                  f"slot's {per_slot} committees, addressed by committee; {cap // whole_slot} of a whole slot; {cap // whole_round} of "
                  f"the whole round. At the entropy floor, one bitfield per attestation data: a slot split evenly over up to {split}; "
                  f"a forked slot (8 attestation data: 90 % + 7 x 1 %, 3 % absent) takes {fork / cap * 100:.0f} % of the cap. "
                  f"Single votes, each with its own data ({single} B): {cap // single}")
            print(f"  cap {c} KiB, compressed, votes split evenly and coded jointly (in brackets: one bitfield per attestation "
                  f"data): a leaf aggregator's {LEAF_COMMITTEES} committees over up to {joint_fit(leaf_n, leaf_data, cap)} "
                  f"({separate_fit(leaf_n, leaf_data, cap)}) attestation data; a whole slot over up to "
                  f"{joint_fit(slot, DATA + ADDRESS, cap)} ({split}). A forked slot (8 attestation data: 90 % + 7 x 1 %, "
                  f"3 % absent), coded jointly: {kib(fork_joint)}, {fork_joint / cap * 100:.0f} % of the cap")
        floors = ", ".join(f"{p * 100:g} % voted: {kib(floor_bytes(V, p))}" for p in (0.70, 0.80, 0.90, 0.95, 0.99))
        fits = []
        for c in CAPS_KIB:
            p = next(q for q in range(500, 1001) if DATA + ADDRESS + floor_bytes(V, q / 1000) <= c * KIB)
            fits.append(f"{c} KiB from {p / 10:g} % voted")
        print(f"  the round's bits for one attestation data, at the entropy floor: {floors} (raw: {kib(bits_r)}); "
              f"with its data and address it fits " + ", ".join(fits))
        even8 = (slot / 8,) * 8
        print(f"  an enumerative code, which numbers the possible outcomes, stays within the floor: a slot split evenly over 8 "
              f"attestation data takes {kib(exact_bytes(slot, even8))} against {kib(floor_bytes(slot, *(1 / 8,) * 7))}; "
              f"the round at 95 % voted takes {kib(exact_bytes(V, (0.95 * V,)))} against {kib(floor_bytes(V, 0.95))}, "
              f"at 70 % {kib(exact_bytes(V, (0.70 * V,)))} against {kib(floor_bytes(V, 0.70))}")
    print()


if __name__ == "__main__":
    section_cap()
    section_need()
    section_tight()
    section_worst()
    section_reference_fit()
    section_scopes()
