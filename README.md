# SwapRing — A workshop exchange no pair can make

[Studio contract](https://explorer-studio-dev.genlayer.com/address/0x851Ea55a8dA809b396C71C850A14d79eC36244b4) · [Finalized transactions](DEPLOYMENT.md) · [Recorded case](evidence/basic-demo.json)

A printmaker wants ceramics, a potter wants bookbinding, and the bookbinder wants printing. Each two-person negotiation fails. Their three-seat cycle works.

[Contract](SwapRing.py) · [Example](example.json) · [Studio walkthrough](STUDIO-TEST.md) · [Final local state](evidence/local-demo.json)

## Who decides what

Two to five distinct addresses share a roster in account order. A listed seat is ranked above keeping one's original seat only if the written fit is positively confirmed. Participants approve the complete permutation rules. An explicit refusal cancels the pending ring. Last acceptance performs classification and clearing together.

## How to check the result

Each remaining member points at the owner of the best confirmed available seat or at themselves. Clear every disjoint cycle simultaneously, then remove exactly those members and seats. Every finite functional graph contains a cycle, so the algorithm finishes in at most five rounds. The transcript includes skipped edges, successive choices, cycles and a final permutation.

**Sample outcome** — After three acceptances the cycle moves A to seat 1, B to seat 2 and C to seat 0.

1. Use A, B and C in roster order. A calls `open_ring(JSON.stringify([B,C]), json(roster))`. Check the entire `get_round(i)` record, including which member owns each seat.
2. B calls `respond(i, ring_hash, true)`. The ring must remain INVITING. C signs the same hash with `respond(i, ring_hash, true)`.
3. Read `assignment(i, result_hash, account)` for A, B and C. Expect seats `[1,2,0]`. The rejected first choice for A cannot enter the allocation.

In these steps `json(field)` means JSON.stringify of that field in the example's inputs. The result ID comes from the opening call. Always read the current state with `get_round(i)`.

## Consensus boundary

The opening record binds chain, deployment, case number and the named accounts. The model receives only the relevant written evidence. A full prompt over 12,288 UTF-8 bytes is rejected before evaluation. Every validator evaluates that same input independently and compares a canonical receipt including every operational label, the evidence commitment, the prompt byte count and its digest. A different classification cannot pass simply because the final outcome happens to match. All calculations after that comparison use deterministic Python. The input is public. Use fictional or approved public material only.

## Reproduce the evidence

Use Python 3.12. The first two commands require only the standard library. They run the contract with simulated accounts and controlled classifications, compare every stage of the walkthrough and check the named test results against the saved reports.

```sh
python -B check_tests.py
python -B local_demo.py
```

125 preference profiles checked for blocking subgroups. Another case includes all twenty pairings across five participants.

For the second check, install the pinned test packages in an isolated environment. [GenLayer Direct Mode](https://docs.genlayer.com/developers/intelligent-contracts/testing) uses the SDK named in the contract header. The first SDK setup can download a public runner bundle unless GENVM_PREBUILT_DIR points to an extracted copy. The recorded checks used the v0.6.0-rc20 release.

```sh
python -m pip install -r requirements-direct.txt
python -B direct_check.py
python -B interface_check.py
```

Direct Mode checks persisted state after each write, round-trips return values and replays the captured validator. The Windows adapter passes the SDK startup message over a pipe because Windows cannot unlink an open file. The model responses remain controlled. These reports make no claim about a live model, validator majority or finalized transaction.

- [Named unit results and source hashes](evidence/unit-tests.json)
- [Inputs, method arguments and saved state](evidence/local-demo.json)
- [Direct Mode checks](evidence/direct-mode.json)
- [SDK interface and verified views](evidence/interface.json)

## Boundary of the claim

A roster describes seats within a single cooperative workshop round. An external organizer must recognize the assignments and prevent reuse across rounds. A participant can misstate a preference. Unclear fits are skipped. Each offered description and requirement is capped at 128 UTF-8 bytes to fit twenty fully escaped comparisons.
