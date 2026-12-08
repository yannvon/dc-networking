How about we structure the post by Proposals / Ideas?

1. Round structure: Validators scheduled to vote once per round - for now conservative round = epoch.  a) This determines rewards & penalties. guarantees fairness for all partiicpants
b) this can later become the fallback - can of course also be reduced over time
2. Height can progress mid-round
3. Slot structure & aggregation design: Simple and leverage 
a) longer timeline
b) full slot
c) pipelining CPU & bandwidth utilization
d) create a very lightweight option for low-ressource aggregators and low-ressource proposers (single 16->1 aggregation subnet is enough - potentially even just a global subnet with proposers - or even direct from builder -> simplest & incentive aligned, since aggregates are biggest share of revenue (link builder post))
Here show the 12sec attestation propagation - then 4 -> 1 aggregation -> then aggregate prop -> then local aggreation 16->1 followed by voluntary 4->1 to get best possible aggregate. The global topic is here for the final aggregate for any nodes that might have missed it, such as future proposer. (this last part is outside critical path) 
4. Woven aggregation - present idea and 64 subnets structure
5. Bitfield constraint - to say 16kB or 64kB: link to research done, and run numbers of how many attestation_data from different committee can be carried. we want to support a worst case that contains many different attestation data. We encode bitfiled by (slot, committe_index) tuples (for sinlge committees concatenated, e.g., 4 for a basic aggregator, or (slot, _) for all committees, or (round, _) for entire round bitfield. The round will be important for fast path idea later. Here perhaps more research is needed. What's important, is that we want to be able to tolerated at least as many attestation_data (targets) as in current beaconchain, which is only 1 per intermediate aggregate, and 8 in final aggregate (I think - double check). This should do better with less aggregators.
6. voluntary aggregation - adds resilience and leverages big nodes
7. fast path - adds a path where each validator can send an attestation at a hight change (say carried by 10 Gbit/s nodes). It leverages 2) (mid round progress), so no new machinery needed. It's also incentive aligned, since sending early means you increase your chance to get your attestation in. Details:
a) rewards are capped the validators that should have voted 3 slots ago - any additional attestations included that haven't yet been rewarded this epoch will automatically go to the next proposer. (this makes it especially important to include all attestations to squeeze all rewards of attestations missed so far). 
b) new idea (fix research accordingly): Perhaps we say that attestations can be included up to 32 slots in advance, but are not rewarded past the slot where they should make it in. (this flips current beacon chain around - in a way that is very itneresting - link benjaminions eth book chapter on this.) this further incentiviszes early voting (at least 1 per epoch - but then machinery exists, and might as well be re-used at no cost)
c) the result is a credible path to 3 slot justification (in the future 3 slot finality using 1RF research + safety gadget 100% safety is also enforced)


For each new idea, add a visualization, building up a complete picture at the end.

Then mention that it's built on top of pollinate & buzz - but that this is abstracted here. perhaps gossipsub could work for a first iteration, but the goal would be to leverage the longer timelines more fully through new primitives.

Then give a short list of what carries over to PQ gasper.

Then give a short list of advantages unique to PQ DC.

<!-- Yann's outline for the strawman post, as he sent it on 2026-12-08 in the Amp thread https://ampcode.com/threads/T-01a25334-8114-7035-bfd9-5a7ae58b12de, word for word above this comment, typos included. The post posts/pq-dc-strawman.md follows it, and research/strawman/README.md quotes it by line as "P L<n>". His earlier write-ups are write-up-as-sent.md ("W L<n>") and write-up-updated.md ("W2 L<n>"). -->
