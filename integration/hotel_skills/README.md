# Hotel investigation methods for UW Workbench

These optional Markdown files give the existing Workbench agents two methods they can open during investigation.

- [Property](notes/property/hotel-investigation/SKILL.md) compares the request, roof work, water incidents and response records.
- [Casualty](notes/casualty/hotel-investigation/SKILL.md) traces passenger trips to the operator and employer, then checks only the assigned lines.

Each note uses [Phase 1 hotel identifiers](../../intelligence/phase1/knowledge.json). The notes do not install a tool, invoke the Python engine, write a finding, or guarantee that an agent will choose to read them. Workbench continues to control the tools, permissions and approved skill version.

## Build a local draft

Use an unpacked baseline with both `casualty/` and `property/` at the root. For organization-specific review, use the complete approved export. Workbench loads a full version, so omitted baseline files would be missing in the draft. The builder can check the folder structure and presence of each recording method, but only the reviewer can verify completeness against an organization's approved version.

Run from the UW Intelligence repository root. Choose a new output path outside the baseline and keep the resulting archive private.

```sh
python3 integration/hotel_skills/build.py /path/to/skills /path/to/hotel-draft.zip
```

The builder preserves existing Markdown bytes and refuses a collision with either new method. It never uploads or approves a version. Use Workbench's normal review and approval process for any future pilot.

## Verify against Workbench

The optional test uses the seed folder and the Workbench parser in memory. With the Workbench Python environment installed, run the following from UW Intelligence.

```sh
export WORKBENCH_ROOT=/path/to/UW-Workbench
PYTHONPATH="$WORKBENCH_ROOT/api" "$WORKBENCH_ROOT/.venv/bin/python" -B -m unittest discover -s tests -p 'test_hotel_skills.py' -v
```

Tested against [Workbench main snapshot 5f87b1a7](https://github.com/kai622-byte/UW-Workbench/tree/5f87b1a73746d5679f755750eaa19c0d70e7197e). Both additions fit one reader page and passed the figure scan. This test measures format compatibility only and needs no tenant, database or live model.
