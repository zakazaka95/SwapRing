import copy
import itertools
import json
import unittest
from local_demo import A, B, C, CONTRACT, UserError, args_for, example, load, replay, ROOT


class SwapRingTests(unittest.TestCase):
    def setUp(self):
        self.ex = copy.deepcopy(example)
        self.c, self.msg, self.ai, self.m = load(self.ex["contract"], "items")
        self.ai.first = self.ex["labels"]
        self.data = self.ex["inputs"]

    def state(self):
        return getattr(self.c, self.ex["view"])(0)

    def step(self, n):
        step = self.ex["steps"][n]
        self.msg.sender_address = {"owner": A, "peer": B, "guest": C}[step["actor"]]
        return getattr(self.c, step["method"])(*args_for(step, self.state() if n else {}, self.ex))

    def test_five_members_twenty_pairs_fit_without_truncation(self):
        roster = [{"slot": '"' * 127 + str(i), "needs": "\\" * 127 + str(i),
                   "rank": [j for j in range(5) if j != i]} for i in range(5)]
        peers = [B, C, "0x" + "5" * 40, "0x" + "6" * 40]
        self.c.open_ring(json.dumps(peers), json.dumps(roster))
        self.ai.first = {k: "SKIP" for k in self.m.questions(roster)}
        for who in peers:
            self.msg.sender_address = who
            self.c.respond(0, self.state()["ring_hash"], True)
        self.assertEqual(self.state()["report"]["seats"], list(range(5)))
        rows = json.loads(self.ai.prompts[0].split("\nROWS=")[1])
        self.assertEqual(rows, self.m.questions(roster))
        self.assertEqual(len(rows), 20)
        self.assertLessEqual(len(self.ai.prompts[0].encode()), 12288)

    def test_reproducible_walkthrough(self):
        proof = replay()
        saved = json.loads((ROOT / "evidence/local-demo.json").read_text("utf-8"))
        self.assertEqual(self.m.encode(proof), self.m.encode(saved))

    def test_malformed_and_missing_ballots_never_commit(self):
        for n in range(2):
            self.step(n)
        before = self.state()
        for value in ({}, dict(self.ex["labels"], extra="OTHER"), [], "{}", '{"a":2,"a":3}',
                      {k: False for k in self.ex["labels"]}, {k: "invented" for k in self.ex["labels"]}):
            self.ai.first = value
            with self.assertRaises(UserError):
                self.step(2)
            self.assertEqual(self.state(), before)

    def test_validator_rebuilds_labels_and_commitment(self):
        for n in range(2):
            self.step(n)
        before = self.state()
        self.ai.second = dict(self.ai.first)
        self.ai.second["M0S2"] = "FIT"
        with self.assertRaises(AssertionError):
            self.step(2)
        self.ai.second = None
        for field in ("binding", "prompt_sha256", "prompt_bytes"):
            self.ai.mutate = lambda r: {**r, field: "altered"}
            with self.assertRaises(AssertionError):
                self.step(2)
        self.assertEqual(self.state(), before)

    def test_complete_prompt_or_reject_before_model_call(self):
        with self.assertRaises(UserError):
            self.m.ballot("x", "", {"r": "x" * 12288}, ["A"])
        self.assertEqual(self.ai.prompts, [])
        self.assertRaises(UserError, self.m.text, "é" * 6, 10)
        self.assertRaises(UserError, self.m.decode, '{"x":{"a":1,"a":2}}')

    def test_unanimous_acceptance_and_pinned_allocation(self):
        self.step(0)
        self.step(1)
        self.assertFalse(self.ai.prompts)
        self.assertRaises(UserError, self.step, 1)
        self.assertRaises(UserError, self.c.assignment, 0, "x", A)
        self.step(2)
        pin = self.state()["result_hash"]
        self.assertEqual(self.c.assignment(0, pin, A)["seat"], 1)
        self.assertEqual(self.c.assignment(0, pin, C)["seat"], 0)
        self.assertRaises(UserError, self.c.assignment, 0, pin, CONTRACT)
        self.assertRaises(UserError, self.c.assignment, 0, "changed", B)
        self.assertNotIn(A, self.ai.prompts[0])
        self.assertNotIn("rank", self.ai.prompts[0])
        self.assertRaises(UserError, self.step, 2)

    def test_withdrawal_cancels_before_last_acceptance(self):
        self.step(0)
        self.step(1)
        pin = self.state()["ring_hash"]
        self.assertEqual(self.c.respond(0, pin, False), "CANCELLED")
        self.assertRaises(UserError, self.step, 2)
        self.assertFalse(self.ai.prompts)

    def test_no_proxy_signature_or_changed_terms(self):
        self.step(0)
        pin = self.state()["ring_hash"]
        self.msg.sender_address = CONTRACT
        self.assertRaises(UserError, self.c.respond, 0, pin, True)
        self.msg.sender_address = B
        self.assertRaises(UserError, self.c.respond, 0, "bad", True)
        self.assertRaises(UserError, self.c.respond, 0, pin, 1)
        self.assertEqual(self.state()["signed"], [0])

    def test_duplicate_members_and_bad_preferences(self):
        self.assertRaises(UserError, self.c.open_ring, json.dumps([B, B]), json.dumps(self.data["roster"]))
        for ranking in ([0], [1, 1], [False], [3], []):
            self.data["roster"][0]["rank"] = ranking
            self.assertRaises(UserError, self.step, 0)
        self.assertEqual(self.c.count, 0)

    def test_a_tail_reconsiders_after_a_cycle_leaves(self):
        roster = [{"rank": v} for v in ([1, 3], [2], [1], [0])]
        labels = {self.m.pair(i, j): "FIT" for i, r in enumerate(roster) for j in r["rank"]}
        result = self.m.clear(roster, labels)
        self.assertEqual(result["seats"], [3, 2, 1, 0])
        self.assertEqual([r["cycles"] for r in result["rounds"]], [[[1, 2]], [[0, 3]]])

    def test_all_skipped_keep_their_seats(self):
        self.ai.first = {k: "SKIP" for k in self.ai.first}
        for i in range(3):
            self.step(i)
        self.assertEqual(self.state()["report"]["seats"], [0, 1, 2])

    def test_no_blocking_coalition_for_all_three_member_preferences(self):
        # Enumerate every strict list above the owner's original seat, including empty lists.
        choices = []
        for i in range(3):
            other = [j for j in range(3) if j != i]
            choices.append([list(p) for n in range(3) for p in itertools.permutations(other, n)])
        for prefs in itertools.product(*choices):
            rows = [{"rank": p} for p in prefs]
            labels = {self.m.pair(i, j): "FIT" for i, p in enumerate(prefs) for j in p}
            allocation = self.m.clear(rows, labels)["seats"]
            self.assertEqual(sorted(allocation), [0, 1, 2])
            rank = [p + [i] for i, p in enumerate(prefs)]
            for size in range(1, 4):
                for group in itertools.combinations(range(3), size):
                    for alternative in itertools.permutations(group):
                        gains = [rank[i].index(allocation[i]) - (rank[i].index(j) if j in rank[i] else 9)
                                 for i, j in zip(group, alternative)]
                        self.assertFalse(min(gains) >= 0 and max(gains) > 0)


if __name__ == "__main__":
    unittest.main()
