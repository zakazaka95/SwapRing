# SwapRing | Studio walkthrough

Deploy [the exact standalone source](SwapRing.py) with an empty constructor on Studio Devnet. Use three distinct test accounts A, B and C, with zero value on every call and test network fees only. Wait for finality after each write. Use the actual ID returned by the opening write for i. The local fixture uses case 0.

Open [example.json](example.json). Let `json(field)` mean `JSON.stringify(example.inputs[field])`. Only inputs, account addresses, the case number and actual readback values belong in the calls. The labels and expected outputs are solely for checking the result. Do not send them to the contract.

1. Use A, B and C in roster order. A calls `open_ring(JSON.stringify([B,C]), json(roster))`. Check the entire `get_round(i)` record, including which member owns each seat.
2. B calls `respond(i, ring_hash, true)`. The ring must remain INVITING. C signs the same hash with `respond(i, ring_hash, true)`.
3. Read `assignment(i, result_hash, account)` for A, B and C. Expect seats `[1,2,0]`. The rejected first choice for A cannot enter the allocation.

## Record the observed result

Use all three consents, the pairwise fit results, the cleared cycle and three assignment reads. Save the deployed source comparison, chain ID, Explorer contract URL, finalized transaction hashes and the final `get_round(i)` response. If the real model produces a different receipt, preserve it and report the difference. A synthetic local report is never a substitute for a transaction.

Expected local outcome — After three acceptances the cycle moves A to seat 1, B to seat 2 and C to seat 0.
