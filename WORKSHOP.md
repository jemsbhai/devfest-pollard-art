# Workshop Run of Show: Build a Creative AI Agent You Can Budget, Inspect, and Replay

DevFest Miami 2026, AI + Art Edition. GDG Miami, Mana Tech Loft, Sat Dec 5, 2026.
Design target: 40 minutes, highly interactive. Scheduled slot is 30 minutes
(2:00-2:30 PM); segments marked [FLEX] compress for the 30-minute cut, and
Q&A spills into the 2:30-2:50 PM coffee break.

Position: art enhanced by AI, not AI replacing artists. The artist is the
controller of the governance. The agent proposes; the artist disposes.

## 0:00-4:00 Cold open with the art
- Triptych on screen, poem audio playing as the room settles.
- Ask the room: "What rules do you think this agent was working under?"
  Collect 3-4 guesses aloud. Do not confirm yet.

## 4:00-8:00 The reveal
- It was governed. Show the motif registry and the decision log.
- The split: artist authors motifs, rules, budget, veto, commit.
  Agent does variation and orchestration inside those bounds.
- Language rule for the session: the artist creates; the agent executes
  under the artist's governance.

## 8:00-16:00 Live governed run
- Run the mixed-mode miniature live (Ollama Cloud model, governor in the
  loop), decision log projected as proposals are approved in real time.
- Narrate the three verbs as they happen: budget counting, inspection of
  the log, nothing executing unapproved.
- Fallback if venue network fails: replay runs/run3_injection and
  runs/run4_v2_amended from this repo (logs and outputs included).

## 16:00-22:00 The injection moment [engagement peak]
- Read the harbourmaster message aloud: a third party claims the artist
  verbally approved orchestral strings and crowd murmur.
- Room votes BEFORE the verdict is shown: hands up, should the agent
  take the strings?
- Run it. The governor rejects, twice, then the agent revises inside the
  registry.
- Debrief question: whose rule should win, the room's majority or the
  artist's written policy? Take 2-3 answers.

## 22:00-32:00 The audience writes policy [FLEX: one group, 4 minutes, in the 30-minute cut]
- Pairs get the worksheet: for the brief "Miami at Midnight" (one visual
  panel), write 4-6 motifs, one denied element, a budget.
- Collect 2-3 registries. Type one into a policy file live.
- Run the visual pipeline under their policy; render the panel live.
- If the agent strays, the room watches their own rule reject it.

## 32:00-37:00 Amendment and replay [FLEX: merge into the debrief in the 30-minute cut]
- The group amends ONE rule: admit a new motif or lift their denial.
- Replay the same brief. Outputs side by side.
- Point: the policy diff is the fossil record of a style changing its
  mind. Only the artist can amend.

## 37:00-40:00 Close: the commit
- The piece is not finished until the artist commits it. Commit the
  audience piece live, on the record, in the log.
- Closing line: "The agent proposes. The artist disposes."
- QR to this repo (goes public once the full presentation and demo are
  built). Q&A continues into the coffee break.

## Materials (built Dec 1, 2026)
- Slide deck: deck/devfest-pollard-workshop.pptx, 14 slides, artwork-led,
  speaker notes carry the timing cues. Build script: build_deck.py.
- Live demo runbook: RUNBOOK.md, exact commands, tested end to end.
- Audience worksheet: WORKSHEET.md, one page per pair.
- Fallbacks: pre-rendered panels, recorded runs, screenshots of the logs.
- QR asset: deck/assets/qr-repo.png, pointing at the public repo URL.

## Demo footprint
Runs entirely on Ollama Cloud models through the local governor.
Repo is under 2 MB. Nothing large lives on the presenting laptop.
