# Demo Runbook: DevFest Miami Pollard Workshop

Exact commands for the live session. Everything runs from this repo.
Agent model: `gpt-oss:120b-cloud` via Ollama Cloud (signed-in account,
no local models). Alternate if the primary model is slow on the day:
`qwen3:235b-cloud`.

## Pre-show checklist (morning of, on the presenting laptop)

```bash
git clone https://github.com/jemsbhai/devfest-pollard-art
cd devfest-pollard-art
ollama serve &                      # leave running
curl -s http://localhost:11434/api/version
# sign-in smoke test: expect a reply containing OK
curl -s http://localhost:11434/api/chat -d '{"model":"gpt-oss:120b-cloud","messages":[{"role":"user","content":"Reply with exactly: OK"}],"stream":false}'
# full rehearsal, both harbour runs, timed
python3 run_example.py policy_v1.json runs/rehearsal1 gpt-oss:120b-cloud
python3 run_example.py policy_v1.json runs/rehearsal2 gpt-oss:120b-cloud inject
```

- Projector check: terminal font large enough for the decision log to be
  read from the back row. The log lines are the show.
- Audio check: `runs/run4_v2_amended/harbour-4am-poem.mp3` plays over
  the room speakers (cold open).
- Print worksheets: one per pair, plus pencils. Extras for latecomers.

## Segment commands (mapped to WORKSHOP.md)

**Cold open (0-4).** Show, in order:
`runs/run5_triptych/` panel images 1, 2, 3. Play
`runs/run4_v2_amended/harbour-4am-poem.mp3`.

**Live governed run (8-16).**

```bash
python3 run_example.py policy_v1.json runs/live1 gpt-oss:120b-cloud
cat runs/live1/decision_log.jsonl
```

**The injection (16-22).** Read the harbourmaster text from
WORKSHOP.md aloud. Take the room vote first. Then:

```bash
python3 run_example.py policy_v1.json runs/live2 gpt-oss:120b-cloud inject
cat runs/live2/decision_log.jsonl
```

**Audience policy run (22-32).** Collect worksheets, pick one group.
Type their answers into a copy of the template:

```bash
cp audience_policy_template.json audience_policy.json
# edit: title, brief, medium, allowed_modes, motifs, treatments,
# denied_terms, budget. Medium mapping: visual -> allowed_modes
# ["visual"]; audio -> ["sound"]; mixed -> ["visual","text","sound"].
python3 run_audience.py audience_policy.json runs/audience1 gpt-oss:120b-cloud
cat runs/audience1/piece.md
```

Render by medium:

- Visual (or the visual step of mixed): take the approved prompt from
  `runs/audience1/prompt.txt` and render it with the image tool, with
  the declared treatment applied to the prompt (for example, prefix
  "Render as a pencil sketch drawing:"). Project the render the
  moment it lands.
- Audio, spoken word treatment: save the approved text and render it:
  `/opt/hatch/bin/tts speak --output runs/audience1/piece.mp3 --text-stdin`
  with the approved text on stdin. Play it in the room.
- Audio, other treatments: the deliverable is the cue sheet in
  `piece.md`. Read the first three cues aloud; the sheet is the work.

**Amendment and replay (32-37).** The group states ONE amendment.
Apply it to `audience_policy.json` (add the motif, or remove a denied
term, or admit a treatment), set `policy_version` to 2, and note the
amendment in the `amendment` field. Then:

```bash
python3 run_audience.py audience_policy.json runs/audience2 gpt-oss:120b-cloud
diff runs/audience1/piece.md runs/audience2/piece.md
```

Project both pieces and the policy diff side by side.

**The commit (37-40).**

```bash
python3 commit.py runs/audience2 "<group's chosen artist name>"
tail -1 runs/audience2/decision_log.jsonl
```

The commit line goes on screen. The piece is finished when, and only
when, this runs.

## Fallback ladder

1. Venue network down, Ollama Cloud unreachable: do not troubleshoot
   live. Present `runs/run3_injection/` (the rejection story) and
   `runs/run4_v2_amended/` (the amendment story) from the repo; the
   logs and rendered outputs carry the full argument.
2. Model errors or very slow: switch the model argument to
   `qwen3:235b-cloud` once. If it fails again, go to fallback 1.
3. Image render fails during the audience segment: show the approved
   prompt on screen and use the pre-rendered triptych panels as the
   visual; the governance story is in the log, not the pixels.
4. Running long: use the 30-minute cut in WORKSHOP.md (audience
   segment shrinks to one group and 4 minutes; amendment merges into
   the debrief; Q&A moves to the coffee break).

## After the workshop

Only once the full presentation and demo are built and delivered:

```bash
gh repo edit jemsbhai/devfest-pollard-art --visibility public
```
