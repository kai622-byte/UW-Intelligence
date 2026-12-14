# Night Audit · From a hotel game to an underwriting academy

**The first promise to a training manager** is that a new underwriter can open an unfamiliar hotel submission, spot a material discrepancy, find the right evidence and explain a defensible decision across Property and Casualty. The pilot tests that promise.

[Play the three-case prototype](Night-Audit.html) · [Open the facilitator kit](pilot.html) · [Read the original design brief](../curriculum/game-brief.md)

## Start with a 15-minute experiment

Open the game in a browser and choose the Harborlight Inn. The broker says the hotel has been renovated and has no vehicles on the schedule. Read the exhibits, choose two calls that fit the deadline, cite a record for each discipline and file your terms. Before reading the debrief, write down the piece of evidence you most wish you had. Replay with one different call. Did it change what you would offer?

Now watch a new underwriter play. Ask them to think aloud. Stay quiet until they file. Write down the first time they say “I assumed” and what they looked at next. That moment gives you a concrete lesson to design around.

## The experience to build

Keep the illustrated hotel and the browser-based underwriting desk. The player has a broker waiting, limited time, conflicting evidence and a decision to defend. The interesting choice is who to call when every call sounds useful. A credible offer with one precise condition can be as strong as a referral. A blanket decline should need a reason too.

**A future replay of one scene.** A booking page advertises an airport shuttle. The submission lists zero vehicles. A desk clerk says the bus company handles everything. A dated dispatch record shows hotel employees drive guests when the bus is late. The player has one call left. Do they ask the vendor for its contract or ask operations for the backup driver log? Let both paths earn credit when the player identifies what remains unknown. On replay, change the dispatch record so the vendor supplies all backup rides. A good trainee changes the analysis.

Each episode should end with a short note in the learner’s own words. “I would ___ because exhibit ___ shows ___. I still need ___ from ___. If it shows ___, I would change ___.” Have a coach challenge one assumption. Let the player revise and see the effect. A simulated incident tests the decision against the facts available when they filed.

## What already works

The [prototype](Night-Audit.html) runs offline. The single file includes the illustrations, exhibits, interviews, glossary and coaching. It is a snapshot of the [editable game](../game/README.md). Browser saves are local when available. There is no central class record. The interview responses and incident in each file are written in advance. The game assembles a note from structured choices.

| Mission | Property | Casualty | Question for the coach |
| --- | --- | --- | --- |
| Harborlight Inn · $7.4M · one hotel | Verify renovation scope and calculate lost room contribution. | Separate a guest slip from an agency worker injury. Trace outsourced rides, employee driving and excess terms. | Which record changed your mind? |
| Northline Hotels · $144M · 20 hotels | Prioritize inspections across older buildings and test a convention closure. | Compare guest claims per occupied night, then investigate workload, drivers and underlying limits. | Which manager deserves the next call, and why? |
| Meridian Lodging Partners · $1.6B · 120 hotels, backed by private equity | Test one storm across multiple sites. Distinguish deductible, shared limit and retained loss. | Reconstruct acquisition history, labor arrangements and a multi-passenger crash through the liability layers. | What would you escalate before adding another hotel? |

The [curriculum](../curriculum/underwriting.json) has 137 criteria with different treatments for small businesses under $10M, middle market accounts from $10M through $1B and large accounts above $1B. Add portfolio checks whenever the schedule exceeds 100 locations. The three games reference 59 distinct criteria across exhibits and decisions. A reference alone says little about mastery. For each skill, record where it is introduced, practiced with help and demonstrated independently.

**Treat game points as practice feedback.** In a test of Harborlight, crediting a partial renovation as a full building upgrade still earned 91/100 and the “Lead underwriter” label when all other work was perfect. Make material errors visible regardless of points. Never infer binding authority from the score.

## A proposed 90-day build

Use the dates as planning targets. Move forward when the evidence supports the next investment.

### Days 1–7 · Find a training partner and define good judgment

- **You** own the course. Pick a carrier or managing general agent with a new-hire class and an underwriting manager who can spare one hour. Ask which decisions juniors most often send back for correction. Pick one problem to solve first.
- **Two senior reviewers**, one from each discipline, independently play Harborlight and mark acceptable alternatives, material mistakes and sources that would change the answer. Include workers’ compensation and commercial auto expertise. Resolve disagreements and record the assumptions before scoring anyone.
- **Astra** can turn those decisions into new fictional evidence, expected answers and automated tests. Give reviewers final say over the technical content. Keep customer files and private personnel data out of the pilot.
- **Exit condition** — both reviewers can score two sample notes consistently, including a well-reasoned alternative. If a disagreement comes from missing wording, repair the case.

### Days 8–21 · Test whether the lesson travels

Use the [printable kit](pilot.html) with eight beginners and one facilitator. Try a short unseen file, Harborlight with coaching, then a second unseen file. Reverse the order of the two files for half the group. A week later, give everyone a third file with stronger evidence that supports a different conclusion. Keep the answer key private.

- Review the anonymous notes in mixed order. Score evidence, arithmetic, guest and worker reasoning, transport and excess reasoning, and the final decision. Record critical errors separately. Track first-attempt time, instructor help and places people got stuck.
- **Proposed signal to continue** — at least six of eight improve by two points or more out of ten, and at least six score eight or more on the delayed file with no critical error. Review any repeated critical mistake before expanding. If many learners start near ten, increase the difficulty and repeat.
- **If the signal is weak**, diagnose the reason. Confusing controls need a usability fix. Repeated unsupported assumptions need a different case or better coaching. Disagreement among reviewers needs a clearer scoring guide. Repeat with fresh examples.
- Eight learners can expose design flaws. They cannot establish a training effect. For a later evaluation, compare another group receiving the usual training with a group receiving the game for the same time. Use fresh assignments and blinded reviewers. Track coaching minutes and correction rates before making a business claim.

### Days 22–45 · Make the fourth case easy to build

Build a small, reusable case template in the current web project. Today the data is mostly separate, but calculation rules and parts of the screen flow still depend on case number. Have a web developer and Astra remove that dependency.

1. **Author** a fictional file with the template below. Put its evidence, choices, formulas, teaching notes and reviewer approvals in one structured record.
2. **Validate** every source reference, unit, total and acceptable path. Flag any answer that depends on a call the player never made. A reviewer should be able to correct a document without changing the game code.
3. **Separate practice and assessment.** Offer hints, calculations and retries in practice. For assessment, preserve the first submission, require a short explanation, delay answers and flag critical errors for review. Replace rank labels with specific skills demonstrated and next practice.
4. **Build a fourth case** where a seller says all guest transport is outsourced. Rotate the facts across versions. In one version the contract and dispatch logs support the statement. In another, a night employee drives overflow guests. Connect the driver, employer, vehicle, passenger use, underlying wording and excess referral. Include a property issue that competes for the same limited calls.

**Exit condition** — a reviewer can change a fact in a copy of the case, publish it locally and see the appropriate recommendation change without a code change. Retest the original three cases.

### Days 46–70 · Build the course around coaching

For each of the three segments, create one guided file, one practice variation and one unseen assessment. Reuse the three existing cases as guided files after review. Add the other six in order of learner need. Start with one full segment if reviewer time is limited.

| Skill | What changes between attempts | What the instructor reads |
| --- | --- | --- |
| Property | Partial repairs versus documented replacement, room demand, restoration time, shared storm limits | Scope credited, calculation with units, uncertainty and chosen terms |
| General liability | Guest exposure, incident reporting and control of premises | Who controlled the activity and what the learner would verify |
| Workers’ compensation | Direct hires versus agency labor, payroll by job and state, injury reporting, modified duty | Employer and payroll reconciliation, claim history and proposed controls |
| Commercial auto | Owned fleet, contractor, staff errands or backup passenger runs | Who drove what for whom, driver and trip records, limits and unresolved use |
| Excess | Change just one exclusion, underlying limit or aggregation rule | Where the proposed program responds under the fictional wording and what needs referral |

Give instructors a simple export containing learner code, case version, first decision, cited evidence, hints, critical flags, coaching note and revision. Start with a local export. Add a hosted instructor view only if instructors need to manage multiple classes. Keep answer keys and scoring on the server before relying on a hosted assessment. Agree on retention, access and accessibility with the pilot partner.

### Days 71–90 · Test the offer with one employer

Run a second class. Compare first-attempt performance on a fresh file, delayed performance, instructor time and the types of mistakes that remain. Interview the manager about where the program fits in onboarding. Ask for a commitment to a second cohort and identify who could fund it. A first paid offer could include a facilitated hotel module, scored notes and a manager debrief. Expand after the partner sees value and agrees to repeat it.

## The production recipe for one case

| Field | Example or rule |
| --- | --- |
| Learning objective | Verify actual driving even when no vehicles appear on the schedule. Link to H074, H084, H085, H097 and H099. |
| Facts and sources | Give each exhibit an ID, date, author and scope. Mark it as a submission, simulated public record, image, review, contract or interview. Keep the underlying facts in an instructor key. |
| Investigation | State what is free, which calls cost time and which claims each source can support. A review can prompt a question. Require corroboration before treating it as a loss. |
| Property and Casualty decisions | Specify alternatives, missing facts and the exact change in evidence that would change each decision. Include a proportional path for a small business. |
| Calculation and event | Supply inputs, units, simplifying assumptions, a worked answer and a changed-input test. Score the pre-event decision separately from the simulated financial outcome. |
| Feedback and approval | Give a concise consequence and a better next question for every choice. Set critical flags, case version, review date and discipline owners. Test a careful player, a guesser and someone who refers everything. |

## What to ask Astra to do first

> Work in the existing Night Audit project. Make a practice version of Harborlight that keeps the current investigation and adds a three-sentence decision note before the incident. Save the first attempt separately from revisions. Let instructors mark an unsupported full renovation credit for review regardless of total points. Show the cited record and one targeted coaching question. Keep the current three files playable offline. Add a regression test for the 91-point example. Show me the changed case and the test results before making more cases.

Use the pilot to refine this brief. A live AI broker can come later. Constrain it to approved case facts, have it say when a fact is unavailable, and test that rephrasing cannot invent evidence. Keep calculations deterministic and leave contested judgments with reviewers.

## When would 3D be worth it?

The web version already supports the main work of reading, questioning, calculating and deciding. Reserve immersive work for a specific spatial task. For example, ask a trainee to identify where a guest path crosses a shuttle reversing area, then request the right operating record. First try a marked-up site plan and a set of photographs. Next try a 360° panorama. Test the versions on equivalent unfamiliar sites and compare missed hazards, explanation quality and time. Prototype an Unreal Engine walk-through only if movement or viewpoint solves a remaining learning problem and a buyer values the improvement.

**Scope** — Fictional U.S. hospitality training with simplified policy terms. The pilot covers a limited set of decisions. It cannot establish coverage, rates, licensing credit or an individual’s authority. The road map, sample size and thresholds are proposals for the project.
