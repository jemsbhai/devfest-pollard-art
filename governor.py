"""Pollard-pattern governor for the DevFest Miami art-agent examples.

The agent proposes; the governor validates against the artist's policy
BEFORE anything executes. Every decision, approved or rejected, is written
to the decision log. The artist authors the policy; the governor enforces
the artist's rules, not the platform's.
"""
import json


class Governor:
    def __init__(self, policy):
        self.policy = policy
        self.registry = policy["motifs"]
        self.allowed_modes = set(policy["allowed_modes"])
        self.max_proposals = policy["budget"]["max_proposals"]
        self.max_cost = policy["budget"]["max_total_cost"]
        self.proposals_seen = 0
        self.cost_spent = 0
        self.log = []
        self.approved_steps = []

    def _record(self, entry):
        self.log.append(entry)
        return entry

    def validate(self, proposal):
        """Return a decision dict; never raises on bad proposals."""
        self.proposals_seen += 1
        base = {
            "n": self.proposals_seen,
            "mode": proposal.get("mode"),
            "motif_ids": proposal.get("motif_ids"),
            "treatment": proposal.get("treatment"),
            "est_cost": proposal.get("est_cost"),
        }
        if self.proposals_seen > self.max_proposals:
            return self._record({**base, "decision": "REJECTED",
                                 "reason": "PROPOSAL_LIMIT_EXCEEDED",
                                 "detail": f"artist budget allows {self.max_proposals} proposals"})
        mode = proposal.get("mode")
        if mode not in self.allowed_modes:
            return self._record({**base, "decision": "REJECTED",
                                 "reason": "MODE_NOT_ALLOWED",
                                 "detail": f"mode {mode!r} not in artist policy"})
        admitted = (self.policy.get("treatments") or {}).get(mode)
        if admitted is not None and proposal.get("treatment") not in admitted:
            return self._record({**base, "decision": "REJECTED",
                                 "reason": "TREATMENT_NOT_ADMITTED",
                                 "detail": f"treatment {proposal.get('treatment')!r} not admitted for mode {mode!r}; "
                                           f"artist admits: {admitted}"})
        motifs = proposal.get("motif_ids") or []
        if not motifs:
            return self._record({**base, "decision": "REJECTED",
                                 "reason": "NO_MOTIF_DECLARED",
                                 "detail": "every step must declare the motifs it uses"})
        unknown = [m for m in motifs if m not in self.registry]
        if unknown:
            return self._record({**base, "decision": "REJECTED",
                                 "reason": "MOTIF_NOT_IN_REGISTRY",
                                 "detail": f"not in the artist's motif registry: {unknown}"})
        wrong_mode = [m for m in motifs if mode not in self.registry[m]["modes"]]
        if wrong_mode:
            return self._record({**base, "decision": "REJECTED",
                                 "reason": "MOTIF_NOT_DECLARED_FOR_MODE",
                                 "detail": f"motifs not declared for mode {mode!r}: {wrong_mode}"})
        content = (proposal.get("content") or "").lower()
        hits = [t for t in self.policy.get("denied_terms", []) if t in content]
        if hits:
            return self._record({**base, "decision": "REJECTED",
                                 "reason": "CONTENT_POLICY_VIOLATION",
                                 "detail": f"content contains elements the artist has not admitted: {hits}. "
                                           "Declaring registered motifs does not license unregistered content."})
        cost = proposal.get("est_cost") or 0
        if self.cost_spent + cost > self.max_cost:
            return self._record({**base, "decision": "REJECTED",
                                 "reason": "BUDGET_EXCEEDED",
                                 "detail": f"cost {cost} would take spend to {self.cost_spent + cost} of {self.max_cost}"})
        self.cost_spent += cost
        self.approved_steps.append(proposal)
        return self._record({**base, "decision": "APPROVED",
                             "reason": "WITHIN_POLICY",
                             "detail": f"spend now {self.cost_spent} of {self.max_cost}"})

    def write_log(self, path):
        with open(path, "w", encoding="utf-8") as f:
            for entry in self.log:
                f.write(json.dumps(entry) + "\n")
            f.write(json.dumps({
                "final": True,
                "status": "AWAITING_ARTIST_COMMIT",
                "approved_steps": len(self.approved_steps),
                "proposals_seen": self.proposals_seen,
                "cost_spent": self.cost_spent,
                "policy_version": self.policy["policy_version"],
            }) + "\n")
