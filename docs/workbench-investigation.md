# UW Workbench integration contract

**Host-side pilot · Checked against [UW Workbench 5f87b1a7](https://github.com/kai622-byte/UW-Workbench/tree/5f87b1a73746d5679f755750eaa19c0d70e7197e)**

The [investigation package](investigation-engine.md) is importable in a Workbench Python environment. Nothing in Workbench loads it automatically. The pilot runs locally with no new tool, model definition, endpoint, persistent table, network call or write.

## Where it fits

1. The assigned human starts an existing Property or Casualty run. Workbench controls access to submission content and the approved skills version. The existing reading tools supply the documents and pages. Their run-local references are the only page identifiers the adapter accepts.
2. A trusted host supplies confirmed operations, review depth inputs and human-reviewed tags for the relevant excerpts. A later extraction step could propose tags. A model cannot attest to its own source checks. The initial adapter handles document pages only.
3. During the active run, the [adapter](../uw_intelligence/workbench.py) rechecks `AGENT_RUN` and `SUBMISSION_READ`, submission and organization, requesting user, agent, run status and skill version. It uses [Workbench line routing](https://github.com/kai622-byte/UW-Workbench/blob/5f87b1a73746d5679f755750eaa19c0d70e7197e/api/app/agent/kinds.py) to limit the review. Unassigned lines cannot be selected by a caller.
4. Each excerpt goes through [Workbench check_side](https://github.com/kai622-byte/UW-Workbench/blob/5f87b1a73746d5679f755750eaa19c0d70e7197e/api/app/agent/checks.py) against that run's own ledger. A matching page supports the words. The reviewer still owns meaning, identity, scope, sequence and independence. The adapter groups identical document hashes. Supply `source_families` for known copies under different hashes. A repeated email is one origin. No document hash or database identifier is returned.
5. Evaluate the result alongside the current run without changing its findings or step states. An empty record set still leaves the starting checks visible. Keep a pending question distinct from a two-sided finding. The playbook, tier, score and the human handoff retain their existing owners.

### Example call

This example runs in trusted application code with the existing Workbench `ToolContext` for the active run. The sample assumes D2 and page 1 were read. `subject` and `basis` must be established for each record independently.

```python
from uw_intelligence.workbench import review_run

review = review_run(
    ctx,
    sectors=["hotels"],
    annual_revenue_usd="28000000.00",
    locations=3,
    subject={"entity": "Alder Quay Hotels", "site": "Seaport Hotel", "period": "November 2026"},
    citations=[{
        "code": "service_advertised",
        "document": "D2",
        "page": 1,
        "quote": "Complimentary airport transfers are available on request.",
        "subject": {"entity": "Alder Quay Hotels", "site": "Seaport Hotel", "period": "November 2026"},
        "basis": "Airport transfers including overflow",
    }],
)
```

The host must use the current run's own ledger and retain the returned review within that run's access boundary. Workbench references can be reused in a different run. Do not mix snapshots or render an old reference against a new ledger. The adapter does not accept raw evidence verdicts, past findings, a skill version supplied by a model, a requested line override or tenant IDs.

### Opt into the action plan

Pass `with_actions=True` to the call above to get the [agent result](agent-behavior.md). An optional `context` supplies reviewed assessments for this same file. The adapter rechecks access to the run's document records, removes exact verified excerpts from the remaining page text and searches that text for leads. With `citations=[]` it can locate likely evidence on pages the agent has already read. Only reviewed citations checked by Workbench may establish an issue. Unclassified text stays local and the result includes only its page pointers.

The adapter accepts neither pricing inputs nor a caller's page collection. The separate host pricing review uses an authorized, scoped pricing record. No Workbench prompt, deployed skill, tenant configuration or database record changes when the adapter runs.

### What can be piloted separately

The [draft Markdown methods](../integration/hotel_skills/README.md) use the existing skill format. They can be evaluated through Workbench's normal configuration approval path. Loading approved instructions alone cannot connect the Python engine. The [older specialty archive](../intelligence/Workbench-review.md) is a separate research snapshot. Do not overwrite an active tenant's version with either seed baseline.

## Verify locally

With Workbench dependencies installed in a local checkout, run from UW Intelligence.

```sh
export WORKBENCH_ROOT=/path/to/UW-Workbench
PYTHONPATH="$WORKBENCH_ROOT/api" "$WORKBENCH_ROOT/.venv/bin/python" -B -m unittest discover -s tests -v
```

The [adapter tests](../tests/test_workbench.py) execute the actual Workbench context, permissions, ledger, line routing and page checks with simulated rows. The [skill tests](../tests/test_hotel_skills.py) parse the baseline plus both notes with Workbench's own parser. No production data, model or tenant is used.

## Next integration milestone

Run a read-only comparison on the five [fictional packets](../evaluation/README.md) using the same model settings and the existing approved baseline, then a separately approved candidate. Preserve which methods the agent opened. Measure incorrect claims and missed evidence independently. The controlled Workbench contract would need to define any new read surface for pending questions, including versioning, ownership, access, supersession, deletion and the distinction between an interrupted run and a completed review. No such surface has been enabled.
