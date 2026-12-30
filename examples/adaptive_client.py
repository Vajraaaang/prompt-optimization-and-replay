#!/usr/bin/env python3
"""Adaptive prompt-selection client with early stopping over a sealed synthetic archive.

Demonstrates a realistic response-dependent evaluation policy:
- Maintains empirical reward estimates per candidate prompt configuration.
- Concentrates probability mass up to the 0.1 ceiling on the top-10 candidates.
- Stops early once a consensus threshold is reached across observed completions.
- Illustrates why each trajectory consumes strictly unused response slots.
"""

from __future__ import annotations

from collections import Counter
import json
from random import Random

from prompt_replay import open_session, purchase


def run_adaptive_policy(sealed_bank: bytes, session_seed: int, early_stop_votes: int = 4) -> dict:
    ask = open_session(sealed_bank, rng=Random(session_seed))
    prompt_scores = [0.0] * 20
    prompt_visits = [0] * 20
    answer_votes: Counter[str] = Counter()
    transcript: list[tuple[int, str]] = []

    for turn in range(1, 11):
        # Rank prompts by empirical score (breaking ties deterministically by index),
        # and assign uniform weight 1 to the top-10 candidates (exact mass 0.1 each).
        ranked = sorted(range(20), key=lambda i: (-prompt_scores[i], prompt_visits[i], i))
        top10 = set(ranked[:10])
        weights = [1 if i in top10 else 0 for i in range(20)]

        label, text = ask(weights)
        transcript.append((label, text))

        answer = text.rsplit("Answer: ", 1)[-1]
        answer_votes[answer] += 1
        prompt_visits[label] += 1
        # Synthetic proxy reward: agreement with the current plurality answer
        leader = answer_votes.most_common(1)[0][0]
        prompt_scores[label] += 1.0 if answer == leader else 0.0

        # Response-dependent early stopping (preserved by the exact transcript theorem)
        top_answer, top_count = answer_votes.most_common(1)[0]
        if turn >= 5 and top_count >= early_stop_votes:
            return {
                "stopped_early": True,
                "turns": turn,
                "consensus": top_answer,
                "votes": dict(answer_votes),
                "transcript": transcript,
            }

    top_answer, _ = answer_votes.most_common(1)[0]
    return {
        "stopped_early": False,
        "turns": 10,
        "consensus": top_answer,
        "votes": dict(answer_votes),
        "transcript": transcript,
    }


def main() -> None:
    # Synthetic completion generator: label-dependent answer probabilities
    gen_rng = Random(7)
    counters = [0] * 20

    def synthetic_call(label: int) -> str:
        counters[label] += 1
        p_correct = 0.45 + 0.02 * (label % 10)
        ans = "A" if gen_rng.random() < p_correct else gen_rng.choice(["B", "C", "D"])
        return f"[synthetic] label={label:02d} slot={counters[label]-1} Answer: {ans}"

    bank = purchase(synthetic_call, rng=Random(314))
    total_bought = sum(map(len, json.loads(bank)))
    print(f"Synthetic archive acquired: {total_bought} prepaid completions (Cap-35 plan)\n")

    for sid in (101, 202, 303):
        out = run_adaptive_policy(bank, session_seed=sid)
        # Verify no physical slot was repeated inside the trajectory
        seen_strings = [txt for _, txt in out["transcript"]]
        assert len(seen_strings) == len(set(seen_strings)), "duplicate slot detected!"
        status = "early-stopped" if out["stopped_early"] else "full-horizon"
        print(
            f"Session seed={sid} | {status:<13} | turns={out['turns']:2d} | "
            f"consensus={out['consensus']} | votes={out['votes']}"
        )

    print(
        "\nNote: Multiple sessions run on the SAME bank each have the exact marginal live law,\n"
        "but are statistically dependent across sessions (TV >= 0.8264 on shared fixed menus)."
    )


if __name__ == "__main__":
    main()
