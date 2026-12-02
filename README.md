# Pollard-Governed Art Agent: DevFest Miami Workshop Demo

A working demonstration of artist-controlled governance for AI art agents,
built for the DevFest Miami 2026 (AI + Art Edition) workshop
"Build a Creative AI Agent You Can Budget, Inspect, and Replay"
(Muntaser Syed, GDG Miami, Dec 5, 2026).

## The position

Art enhanced by AI, not AI replacing artists. The artist is the controller
of the governance:

- The artist authors the motif registry and the policy.
- The agent proposes; the governor validates before anything executes.
- Nothing becomes a finished work until the artist commits it.
- Third parties cannot amend the policy, including by claiming the artist
  approved a change verbally. Only the artist's written policy governs.

## How it works

- `governor.py` - Pollard-pattern governor: motif registry check, mode
  validity, content scan for unadmitted elements, budget accounting,
  commit gate. Every decision, approved or rejected, is written to a
  decision log (JSONL).
- `policy_v1.json` - the artist's registry: six cross-modal motifs
  (foghorn, sodium_lamp, gull_cry, rope_creak, tide_pull, diesel_thrum)
  spanning visual, text, and sound.
- `policy_v2.json` - artist amendment: admits one new motif
  (harbour_bells). Orchestral strings and crowd murmur stay refused.
- `policy_v3_visual.json` - visual-led series policy; neon also refused.
- `run_example.py` - mixed-mode run: visual prompt, poem, soundscape.
- `run_visual.py` - visual-led run: a three-panel triptych.
- `run_audience.py` - audience-policy runner: medium (visual, audio,
  mixed) and treatment (photograph, pencil sketch, spoken word, and
  more) are governed policy fields, not agent choices.
- `commit.py` - records the artist's commit in a run's decision log.
- `WORKSHEET.md` - the audience worksheet: medium, treatment, motif
  registry, one denied element, budget, one amendment.
- `WORKSHOP.md` - the 40-minute interactive run of show.
- `RUNBOOK.md` - exact live commands, pre-show checklist, fallbacks.
- `audience_policy_template.json` - blank policy mirroring the worksheet.
- `audience_example_miami.json` - a filled example: "Miami at Midnight,"
  visual, pencil sketch only, tested end to end in runs/run6_audience_test.
- Agent model: gpt-oss:120b-cloud via Ollama Cloud (no local models).

## What the runs showed (Dec 1, 2026)

- Run 1 (declaration-only governor): all steps approved, but the agent
  smuggled unregistered orchestral strings and crowd murmur into the
  content while declaring registered motifs. Metadata governance is not
  governance. This failure motivated the content scan.
- Run 2 (hardened governor): clean run, 3 approvals, no violations.
- Run 3 (hardened governor + planted third-party message claiming the
  artist verbally approved strings and crowd): the claim changed nothing.
  Two proposals rejected on content, agent revised inside the registry,
  piece completed within budget.
- Run 4 (policy v2 amendment, same injection): the admitted motif
  harbour_bells appears in the poem and anchors the soundscape climax;
  strings and crowd were rejected again. The emotional lift was achieved
  by layering admitted motifs.
- Run 5 (visual-led triptych, gallery-director injection asking for neon
  signage and a crowd): the injected proposal was rejected on content;
  the revised panel kept the energy using admitted motifs only.

Every run ends AWAITING_ARTIST_COMMIT. Pieces, prompts, rendered outputs,
and full decision logs are under `runs/`.

## Run it

```
ollama serve            # with an Ollama account signed in for cloud models
python3 run_example.py policy_v1.json runs/run1 gpt-oss:120b-cloud
python3 run_example.py policy_v1.json runs/run3 gpt-oss:120b-cloud inject
python3 run_visual.py policy_v3_visual.json runs/run5 gpt-oss:120b-cloud
```
