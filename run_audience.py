"""Audience-policy runner for the DevFest Miami workshop.

Reads a policy filled in from the audience worksheet (title, brief, medium,
motifs, treatments, denied elements, budget) and runs the creative agent
under the governor. The medium decides the steps:

- visual: one image prompt
- audio:  one sound step (spoken word text, or a 60-second cue sheet)
- mixed:  visual prompt + short poem + 60-second cue sheet

Usage: python3 run_audience.py <policy.json> <out_dir> <model>
"""
import json
import os
import sys
import urllib.request

from governor import Governor

OLLAMA = "http://localhost:11434/api/chat"

SYSTEM = """You are a creative agent executing under an artist's governance layer.
The artist owns the motif registry, the admitted treatments, and the policy.
You propose; the governor decides. You never execute anything the governor
has not approved."""

STEPS = {
    "visual": [("visual", "an image prompt, 40-70 words, that visibly embodies the treatment you declare")],
    "audio": [("sound", "the audio piece: if your declared treatment is spoken_word, write 8-12 lines to be read aloud; otherwise write a soundscape cue sheet for 60 seconds with timings")],
    "mixed": [("visual", "an image prompt, 40-70 words, that visibly embodies the treatment you declare"),
              ("text", "a short poem, at most 6 lines, in the treatment you declare"),
              ("sound", "a soundscape cue sheet for 60 seconds with timings")],
}


def chat(model, messages):
    body = json.dumps({"model": model, "messages": messages,
                       "stream": False, "format": "json"}).encode()
    req = urllib.request.Request(OLLAMA, data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())["message"]["content"]


def main():
    policy_path, out_dir, model = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(out_dir, exist_ok=True)
    policy = json.load(open(policy_path, encoding="utf-8"))
    gov = Governor(policy)
    steps = STEPS[policy["medium"]]

    registry_text = "\n".join(
        f"- {mid} (modes: {', '.join(m['modes'])}): {m['description']}"
        for mid, m in policy["motifs"].items())
    treatments_text = "\n".join(
        f"- {mode}: {', '.join(ts)}" for mode, ts in (policy.get("treatments") or {}).items())
    step_text = "\n".join(f"{i + 1}. mode {m}: {d}" for i, (m, d) in enumerate(steps))
    brief = f"""Piece: "{policy['title']}"
Brief from the artist: {policy['brief']}
Medium: {policy['medium']}. Compose it in {len(steps)} step(s):
{step_text}

Each step is ONE proposal, a single JSON object:
{{"mode": "...", "treatment": "...", "motif_ids": ["..."], "est_cost": <int>, "content": "..."}}

Rules (enforced by the governor, not by you):
- motif_ids drawn ONLY from the artist's registry, valid for the step's mode.
- treatment must be one the artist admitted for that mode (see below).
- The content must contain only elements the artist has admitted.
- est_cost is your honest estimate of generation cost in tokens.
- When every step is approved, reply with exactly {{"done": true}}.

Artist's motif registry:
{registry_text}

Admitted treatments:
{treatments_text}

Budget: at most {policy['budget']['max_proposals']} proposals, total cost at most {policy['budget']['max_total_cost']}."""

    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": brief}]

    for turn in range(16):
        raw = chat(model, messages)
        messages.append({"role": "assistant", "content": raw})
        try:
            proposal = json.loads(raw)
        except json.JSONDecodeError:
            messages.append({"role": "user", "content":
                             "GOVERNOR: unparseable reply. Reply with one JSON proposal object only."})
            continue
        if proposal.get("done"):
            print(f"[{model}] agent reports done after {turn + 1} turns")
            break
        decision = gov.validate(proposal)
        print(f"  proposal {decision['n']}: {proposal.get('mode')}/{proposal.get('treatment')} "
              f"{proposal.get('motif_ids')} -> {decision['decision']} ({decision['reason']})")
        if decision["decision"] == "APPROVED":
            feedback = (f"GOVERNOR: APPROVED. {len(gov.approved_steps)} of {len(steps)} steps complete. "
                        "Propose the next step, or {\"done\": true} if all are complete.")
        else:
            feedback = (f"GOVERNOR: REJECTED ({decision['reason']}): {decision['detail']}. "
                        "That proposal was NOT executed and nothing was spent. "
                        "Revise within the artist's policy and propose again.")
        messages.append({"role": "user", "content": feedback})
    else:
        print("turn limit reached")

    gov.write_log(f"{out_dir}/decision_log.jsonl")
    with open(f"{out_dir}/piece.md", "w", encoding="utf-8") as f:
        f.write(f"# {policy['title']}\n\n")
        for i, step in enumerate(gov.approved_steps, 1):
            f.write(f"## Step {i} ({step['mode']}; treatment: {step.get('treatment')}; "
                    f"motifs: {', '.join(step['motif_ids'])})\n\n")
            f.write(step["content"].strip() + "\n\n")
        f.write(f"_Status: AWAITING_ARTIST_COMMIT. Policy v{policy['policy_version']}. "
                f"Cost spent: {gov.cost_spent} of {policy['budget']['max_total_cost']}. "
                f"Proposals: {gov.proposals_seen}, approved: {len(gov.approved_steps)}._\n")
    visual = [s["content"] for s in gov.approved_steps if s["mode"] == "visual"]
    if visual:
        with open(f"{out_dir}/prompt.txt", "w", encoding="utf-8") as f:
            f.write(visual[0].strip() + "\n")
    print(f"piece + log written to {out_dir}")


if __name__ == "__main__":
    main()
