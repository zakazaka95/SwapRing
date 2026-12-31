# SwapRing on Studio Devnet

[Open the verified deployment](https://explorer-studio-dev.genlayer.com/address/0x851Ea55a8dA809b396C71C850A14d79eC36244b4) · chain 61997 · case 0

Three test accounts approved the same roster. The assignment reads returned seats 1, 2 and 0 respectively, completing the three-way exchange.

The deployment and all 3 calls finalized with majority agreement. Each transaction carried zero value. Only devnet fees applied. Each participant is a separate synthetic test account.

| Account role | Transaction | Status | Initial validators |
| --- | --- | --- | ---: |
| owner | [deployment](https://explorer-studio-dev.genlayer.com/tx/0x224e063d1bf59e6369b5af488b47ae7f0c8fbc71cd7919dff23ac7ef1803402a) | FINALIZED | 5 |
| owner | [step-1-open_ring](https://explorer-studio-dev.genlayer.com/tx/0xe1a5ecfb69ff9a92e935adb21a9673f347baca6da19460642ed217aa3b7f2e83) | FINALIZED | 5 |
| peer | [step-2-respond](https://explorer-studio-dev.genlayer.com/tx/0x0d061366d98cbb647a2b1f740c5fa7eb22d65a750e3437658867a949a60bb5bd) | FINALIZED | 5 |
| guest | [step-3-respond](https://explorer-studio-dev.genlayer.com/tx/0x575d6c926b1d7148f30f01ca99a3348687aed17a81f58fc2955b9750890099af) | FINALIZED | 5 |

## Inspect this case

Read `get_round(0)` and compare the response with `finalState` in the [recorded demo](evidence/basic-demo.json). The checks array records the additional view calls, arguments and returned values.

The source bytes and SDK schema were compared with the Studio deployment. Run `python -B verify_studio.py` to recompute each transition locally from the recorded verdict. The transaction links above provide the independent network records.

Source SHA-256 `eeaa0f8634cf2b555bcc38849baf8f04b94d296015dc584d0f4bddcb817ff789`

[Walkthrough](STUDIO-TEST.md) · [Contract source](SwapRing.py)
