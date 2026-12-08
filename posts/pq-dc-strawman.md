# A Strawman for PQ-DC Networking

**In decoupled consensus, finality votes do not feed fork choice, so they do not have to arrive within seconds. This strawman uses that slack: a vote gets 8 to 12 s to reach its aggregators and they get a slot to prove, where PQ Gasper allows 1.8 to 3.6 s and 2.4 s.**

Post-quantum votes are heavy. An XMSS signature is 2.4 KB, and thousands of them are folded into one leanVM proof of about 300 KB that takes seconds to make. [Decoupled consensus](https://ethresear.ch/t/unblocking-faster-finality-with-decoupled-consensus/24527) splits the work: a small committee votes on the head every slot, and the whole validator set votes for finality, a part of it each slot. This post is about how those finality votes travel and get aggregated, at 1,000,000 validators and 12 s slots. It is a strawman in seven ideas, each built on the ones before it, with a picture where an idea needs one and the whole picture at the end.

## 1. Every validator votes once per round, and a round is an epoch

The validator set is cut into 32 cohorts, one for each slot of a 32-slot round. At 1,000,000 validators a cohort is 31,250 votes, which is what one PQ Gasper slot carries. This schedule is the regular path.

- **a) It decides rewards and penalties, and it is fair to everyone.** Each validator has one paid vote per round, and each block has one cohort to include.
- **b) It is conservative, and it can become the fallback.** Once the fast path of idea 7 carries finality, the regular path is what remains when that fails. The round can also shrink over time: one proposal keeps a slot at 31,250 votes as the validator set consolidates, which gives 16-slot rounds at 500,000 validators and 8-slot rounds at 250,000 ([round length](../research/strawman/README.md#4-round-length-decided-on-2026-12-03)).

![A round of 32 slots, 6.4 minutes: one cohort of 31,250 validators votes in each slot, so every validator votes once per round. Each cohort's votes are in the block 3 slots later, and the block of slot 27 carries the 23rd cohort, 2/3 of the stake at 95 % participation, so the next height opens there, mid-round. Below, heights of 26 slots floating against rounds of 32.](charts/strawman-round.png)

## 2. Height and target can advance mid-round

The finality gadget advances through heights, and the block that opens a height is its target, the block that the height's votes justify. Once blocks carry votes for the target from 2/3 of the stake, the block that completes that quorum opens the next height and becomes its target. So height and target both advance mid-round, without waiting for the round to end. In the picture above that block is the one of slot 27. The reference spec already works this way ([heights and targets](../research/strawman/README.md#32-heights-and-targets)). Rounds stay as bookkeeping: which slot a validator votes in, and what it is paid.

At 95 % participation, 23 cohorts are 2/3 of the stake and a height takes 26 slots, where a Gasper epoch takes 32. A target is final two heights after it: 52 slots, 10.4 minutes, where a Gasper checkpoint is final two epochs after it, 64 slots, 12.8 minutes. Any other block first waits for the next target, as it waits for the next checkpoint in Gasper. Averaged over blocks, that is 774 s from a block to finality, against 954 s for Gasper today. Near 2/3 participation a height takes 35 slots and the average is 1,047 s ([numbers](../research/strawman/results/round-length.md)).

## 3. A slot to propagate, a slot to aggregate, and a light way in

The slot structure and the aggregation are kept simple, and they lean on what decoupling frees up.

- **a) A longer timeline.** A cohort's votes go out from 6 s into its slot, the reference's support cutoff, and the leaf aggregators stop collecting 12 s later. With the sends spread over the first 4 s, every vote has 8 to 12 s to arrive. In PQ Gasper it has 1.8 to 3.6 s, because fork choice needs the votes 3 s into the slot.
- **b) A full slot to aggregate.** Aggregators have a slot to prove and merge, where PQ Gasper gives them 2.4 s. A staking mini PC needs 5.0 s for a leaf proof and 4.0 s for a merge of 16 proofs, which leaves the leaf proofs up to 8.8 s to reach a proposer that merges them itself. Machines much slower than that do not fit ([timing](../research/strawman/README.md#31-rounds-and-subrounds)).
- **c) Pipelining.** The time comes from overlap, not from longer slots. A new cohort votes every slot while the two before it are aggregated, so three are in flight, CPUs and links are used evenly, and the block of slot s + 3 includes the cohort of slot s.
- **d) A light way in, for aggregators and proposers with few resources.** One aggregation subnet and one merge are enough for a proposer, and it can go lighter than that.

One cohort takes the steps drawn below. The votes are propagated via gossip for 12 s. Each leaf aggregator proves 4 vote subnets into one leaf proof (4 → 1), and the leaf proofs are propagated via gossip on the 4 aggregation subnets, 16 on each. Anyone on an aggregation subnet can merge its 16 leaf proofs into a full proof (16 → 1), but only 4 selected nodes may propagate the merge. In the good case that one proof already contains all attestations of the slot, and the block of slot s + 3 includes it. The 4 aggregation subnets give redundancy.

A proposer has no aggregation subnet of its own: it can join between 0 and 4 of them. On one, it merges the 16 leaf proofs itself or takes the full proof that the selected nodes propagate, and needs nothing else. On several, it takes the best full proof it sees. Lighter still, final aggregates are shared on a global topic for whoever missed them, such as a later proposer, off the critical path. And a proposer can take the aggregate straight from its builder, which is the simplest option, and the incentives line up: including a slot's finality votes is 52.8 % of what a proposal earns at the median winning bid and 40.5 % at the mean ([rewards analysis](../research/strawman/analysis/rewards.md#1-the-revenue-premise); for PQ Gasper, the [builders post](pq-gasper-builders.md)).

The global topic comes after slot s + 3. There a node that holds the four full proofs can merge them into the best aggregate (4 → 1, voluntary). Perhaps 4 nodes are assigned to that last merge each slot as well, so that every level has the same redundancy: 4 aggregators for each vote, 4 nodes that propagate each full proof, and 4 for the best aggregate. Assigned aggregators can be found and attacked, at this level as at the others. Only a private lottery (a VRF) would hide them, and that is not part of this design for now.

The lighter the option, the more a proposer depends on others. On one aggregation subnet alone, 6 silenced leaf aggregators keep more than a third of a slot's votes out of its block. Those votes are not lost: the other three covers still hold them, so the best aggregate does, and a later proposer can include them from the global topic ([aggregation](../research/strawman/README.md#34-aggregation-option-2-four-aggregation-subnets)).

![The steps of one cohort, each with a small drawing of what it works on. Votes gossip for 12 s on 64 vote subnets. 4 to 1: a leaf aggregator proves 4 of them. The leaf proofs gossip on the 4 aggregation subnets, 16 on each, drawn as boxes of short strokes that run in each subnet's direction. 16 to 1: in one aggregation subnet, anyone can merge its 16 and 4 selected nodes propagate the merge. The block of slot s + 3 holds all the slot's votes in the good case. After the block, pale and off the critical path: a voluntary merge of 4 to 1 into the best aggregate, on the global topic. Below, to scale at a staking mini PC's times: 8 to 12 s per vote, 5 s to prove, up to 8.8 s for the leaf proofs to arrive and 4 s to merge, which ends at the block of slot s + 3, against 1.8 to 3.6 s and 2.4 s in PQ Gasper, with three cohorts in flight.](charts/strawman-pipeline.png)

## 4. Woven aggregation over 64 vote subnets

Votes go out on 64 vote subnets, 488 per subnet and slot, and a node joins 2 of them, as today. Proofs go out on 4 aggregation subnets. Each slot an aggregation subnet has 16 leaf aggregators, and each of them proves 4 vote subnets: 1,953 signatures, the size of a PQ Gasper committee. So each aggregation subnet covers every vote once, and every vote has 4 aggregators, as in PQ Gasper.

The idea is in which 4 vote subnets an aggregator takes. If a vote's 4 aggregators all prove the same 4 subnets, silencing those 4 machines loses all 4, a 16th of the slot. Woven, the 64 vote subnets sit on a 4 × 4 × 4 grid, and each aggregation subnet cuts the grid into lines along a direction of its own. Two aggregators then share at most one vote subnet, and the 4 machines that silence one subnet silence nothing else. Leaving a third of a slot's votes without any proof takes 37 silenced aggregators instead of 24 ([numbers](../research/strawman/results/round-length.md)). That is what the four covers hold together: the block of slot s + 3 carries one of them, and the best aggregate of idea 3 unites all four.

Woven proofs overlap, so merging them needs a merge that unites proofs and counts each signer once. leanVM's merge does. The reference spec's merge concatenates in order and would need aligned covers, at 24 ([what the merge must do](../research/strawman/README.md#34-aggregation-option-2-four-aggregation-subnets)).

![The 64 vote subnets as a 4 by 4 by 4 cube, drawn once per aggregation subnet with the 16 lines of 4 vote subnets that its leaf aggregators prove: rows in aggregation subnet 1, columns in 2, lines through the layers in 3 and wrapped diagonals in 4. One vote subnet is drawn larger, and the line through it is dark in every cube: its four aggregators share that subnet only. Aggregators to silence before a third of a slot's votes have no proof left: 24 aligned, 37 woven.](charts/strawman-weave.png)

## 5. A byte cap on the bitfields

An aggregate says who voted for what in entries: an attestation data and a bitfield. We address a bitfield by (slot, committee) for single committees, of which a leaf aggregator concatenates 4; by (slot, _) for all committees of a slot; or by (round, _) for the whole round, which the fast path needs. Instead of fixing how many attestation data an aggregate may carry, we cap the bytes of its entries, at 16 or 64 KiB say, next to a proof of about 300 KB.

The case to design for is the worst one, with many different attestation data, as after a fork. Many attestation data also mean sparse bitfields, and sparse bitfields compress. So the figures that count are compressed ones, with the best code: one that says, for each validator, which attestation data it signed. At 1,000,000 validators, when the votes split evenly, which is the worst split ([numbers](../research/strawman/results/tree.txt), its last section):

| Attestation data that fit | Today | Under 16 KiB | Under 64 KiB |
|---|---:|---:|---:|
| A leaf aggregate, over its 4 committees | 1 | 157 | 679 |
| A final aggregate, over a whole slot | 8 | 14 | 381 |

Today's beacon chain carries 1 attestation data per aggregate on the network and 8 per block, so both caps do better, and with fewer aggregators. A real fork is far smaller than the worst split: a slot with 8 attestation data, 90 % of its votes on one of them, takes 3.5 KiB. What such a code costs to compute is not measured, and each attestation data is a statement of its own for the prover ([final aggregate](../research/strawman/README.md#35-the-final-aggregate)).

The whole round in one bitfield is 122 KiB raw and fits only when it compresses: under 64 KiB from 88 % participation, under 16 KiB from 98 %. That is perhaps a feature, for fairness: under 64 KiB an aggregate over the whole round has to hold 88 % of the validators, so the fast path cannot move on with a bare quorum and leave the rest out. At 70 % participation the round's bitfield is 108 KiB.

The cap could bind the aggregators on the network more strictly than the proposer, who may add more to its own block at its own risk, for example in place of a blob. A blob is 128 KiB, more than the whole round's bitfield takes raw, though a block's bytes reach every node and a blob's do not.

## 6. Voluntary aggregation

With entries addressed like this, an aggregator is not bound to its assignment. It may add any vote its node holds, and the assignment becomes a floor. That adds resilience and puts big nodes to use: proofs of overlapping sets of signers merge, which BLS aggregates do not, and large operators' nodes sit on many vote subnets anyway. The slot of proving time leaves room, and one more vote subnet is 25 % more signatures.

If every aggregator adds up to 25 % and a third of the aggregators are faulty, a vote is left with no honest aggregator 1 time in 160 instead of 1 in 81, and 1 in 1,240 if every aggregator doubles its load. These figures were computed for PQ Gasper's aggregators ([multi-subnet aggregation](pq-gasper-multi-subnet-aggregation.md#with-voluntary-additions)). Nothing relies on the additions: the 4 assigned aggregators stay the guarantee. The voluntary 4 → 1 merge of idea 3 is the same idea one level up.

The picture shows what one aggregator proves as its node grows: its line, one more vote subnet, a second line and, on a large operator's node, whole layers of the grid.

![One aggregation subnet's cube four times, with its 16 assigned lines pale and what one aggregator proves in dark orange: its assignment, a line of 4 vote subnets; one more vote subnet, 25 % more signatures; a second line, twice the load; and two whole layers of the cube, on a large operator's node. A vote left with no honest aggregator, if a third are faulty and every aggregator proves this much: 1 in 81, 1 in 160 and 1 in 1,240.](charts/strawman-voluntary.png)

## 7. A fast path: any validator may vote early

When a height opens, every validator can send its vote at once instead of waiting for its slot, on a path of its own: say nodes with 10 Gbit/s that carry and aggregate the votes. A height opens in whichever block carries its quorum (idea 2), so heights need no new machinery to open faster: the fast path only brings the quorum sooner.

- **a) The proposer's reward follows the schedule.** A proposal is paid for at most one cohort, the validators due three slots before it. A vote that another block includes pays no proposer there: its proposer reward exists only in the slot the vote was first assigned to. So early votes move no pay between proposers, and what a proposer can add to its own reward is every vote of its cohort that is still missing.
- **b) The validator's reward follows inclusion.** A vote may be included up to 32 slots before the slot it is due in, and it is still rewarded up to 32 slots after. Perhaps the validator is paid as soon as its vote is included. Today's beacon chain includes a vote only after its slot, and pays its source part for 5 slots and its target part for 32 or more ([Upgrading Ethereum, 2.8.4 Rewards](https://eth2book.info/latest/part2/incentives/rewards/#timeliness)).
- **c) The result is a credible path to justification in 3 slots.** With 70 % of the stake voting at every height change, a height opens every 2 to 3 slots. A target block is justified 2 to 3 slots after it and final one height later: 54 to 84 s from a block to finality, against 774 s on the regular path ([fast path](../research/strawman/README.md#37-the-fast-path-as-an-extension-point)). Later, research on one-round finality (1RF) and a safety gadget could make those 3 slots finality.

Why validators would send those votes. Voting as early as possible after its last assignment is a validator's surest way to have the round's vote on chain in time, and only the fast path lets a vote in before its slot. That covers one vote per round, which on its own does not open heights faster. The votes at every height change are not paid, and we assume that the default client sends them anyway. They need a signature per slot, for which the key layout has room, slashing rules, and a way for a block to count them.

![Top, around the slot a vote is due in. Today's beacon chain includes a vote only after its slot, and pays its source and target parts for 5 slots, then the target part only. Proposed: a vote is includable up to 32 slots early and still rewarded up to 32 slots late; the validator is paid as soon as its vote is included, and the proposer only in the slot the vote was first assigned to. Bottom, on the round of ideas 1 and 2: the regular path opens the next height after 26 slots, the fast path every 2 to 3 slots, drawn at 3.](charts/strawman-fast-path.png)

## The complete picture

Ideas 1 to 6 are the regular path: one cohort per slot, three slots from a vote to its block, and a height every 26 slots at 95 % participation. The fast path of idea 7 rides on the same blocks, proofs and bitfields.

![The seven ideas in one picture: a round of 32 slots with one cohort per slot (1), the block that opens the next height mid-round (2), the fast path under it (7), and one cohort's way to the block (3): woven leaf proofs (4) with voluntary extras (6), one aggregation subnet's full proof, and a block whose bitfields are under a byte cap (5). After the block, off the critical path, the best aggregate on the global topic.](charts/strawman-complete.png)

## Built on Pollinate and WOOF

Everything above treats the two broadcasts as boxes: one gets votes to their aggregators within 12 s, the other gets proofs to the proposer within a slot. Underneath, the plan is to build on Pollinate for the votes and on WOOF for the aggregates. Gossipsub might do for a first iteration, but the goal is to use the longer timeline in full through new primitives.

What is measured so far, in Shadow at this vote load: tuned gossipsub got every vote to 1 Gbit nodes in time, but not to EIP-7870 nodes, where 60.9 % of full nodes held every vote at the cutoff in the worst slot. A paced pull, which announces votes and sends them on request, got every vote to at least 99.69 % of each class of node, at about one copy per vote ([attestation broadcast](../research/strawman/README.md#33-attestation-broadcast)). Sukun's Pollinate, which also announces and requests, spread a burst of 2,000 signatures over a subnet in 2.15 s, where gossipsub took 9.31 to 15.10 s ([Pollinate results](../personal/sukun/pollinate-sim-results.md)). In his full-slot runs at 200 nodes, with the votes on Pollinate and the aggregates on WOOF, nothing is lost with home nodes at 100 Mbit/s down and 50 up, and with 50 down and 25 up, 95.7 % of the votes are in a block ([200 nodes](../personal/sukun/pollinate-woof-sims/n200.md)).

## What carries over to PQ Gasper

- **Woven aggregation.** The `pq` spec's 64 aggregators, woven over 64 subnets, also take 37 silenced aggregators instead of 24 ([multi-subnet aggregation](pq-gasper-multi-subnet-aggregation.md)).
- **Voluntary aggregation,** within the 2.4 s that PQ Gasper leaves for proving: additions of up to 50 % fit on all four benchmark machines.
- **Scoped bitfields under a byte cap.** Nothing in them depends on decoupling.
- **The broadcast primitives.** Pollinate was measured on one subnet of PQ Gasper's size.
- **The light way in,** through a global topic and builders, which the [builders post](pq-gasper-builders.md) proposes for PQ Gasper.

## What only PQ-DC has

- **Time for the votes:** 8 to 12 s instead of 1.8 to 3.6 s, because finality votes do not feed fork choice.
- **A slot to prove,** instead of 2.4 s, with three cohorts pipelined, so a staking mini PC can aggregate.
- **Heights that open mid-round:** finality follows the votes, not the epoch boundary.
- **A fast path on the same machinery:** early votes count at once, with a credible path to justification in 3 slots.
- **Rewards that do not depend on speed:** the schedule pays the proposer, and a validator is paid whenever its vote is included.

It also has costs that PQ Gasper does not: the available chain's 512 head votes per slot, 1.8 MB to every node, and a block proof that covers them, so the proposer's last merge waits for them.

## Not settled yet

- **A node's total load.** With the proofs and head votes on gossipsub next to the pulled votes, in Shadow at 512 hosts, EIP-7870 uplinks ran at 82 to 89 % on average and the votes arrived late in every class of node. This is why the primitives matter.
- **The merge that unites proofs** is a spec change, and the order of its statements is still to be confirmed with leanVM.
- **The proposer's last merge** waits for the previous slot's head votes. With hops of 1 s a staking mini PC has 4.5 s to spare, and 0.7 s if that merge costs as much as a merge of 16.
- **The fast path's open ends.** It rests on default clients sending votes that nobody pays for, and it needs a signature per slot and slashing rules. Under a cap of 64 KiB its aggregate also needs 88 % of the validators in one block, where the 54 to 84 s were computed with 70 %.
- **The reward rule is a "perhaps".** Open: whether a late vote's reward shrinks, who includes it when no proposer is paid for it, and what an early vote must name to be paid.

More in the [open problems](../research/strawman/README.md#310-open-problems) and the [open questions](../research/strawman/README.md#7-questions-for-yann) of [`research/strawman/`](../research/strawman/README.md), where the design's numbers are traced to their scripts and sources.
