# UW Intelligence project roadmap

**U.S. admitted retail · v0.2.0 baseline · December 15, 2026**

Start with the [agent guide](agent-behavior.md) and the [five fictional hotel files](hotel-investigation-briefs.md). The guide explains how to replay the 15 workshop scenarios. The work below describes the next decisions to explore. The examples test software behavior. Interviews and authorized historical submissions are still needed to evaluate underwriting judgment.

## Strategy and coordination

[Headquarter](t3-thread://v2/b664a8fe-6898-4fea-b793-813056f22934/2e09dc9f-242f-45d7-9389-d5619839fac8) owns product priorities, architecture, shared evidence and action formats, cross-team tradeoffs and integration into `main`. Each specialist owns the question below in its own checkout. The [training game](../game/README.md) remains a separate activity in [Underwriting Simulation Academy](t3-thread://v2/b664a8fe-6898-4fea-b793-813056f22934/mcp:launch:56247d2568b6e889167c47874112e616d4cc570858e60c76823d5589457e9789). Conversation links require access to the original T3 workspace. The repository contains the decisions and working files.

| Lead question | Specialist conversation | Next output |
| --- | --- | --- |
| [Which uncertainty could change our decision?](#decision-framework) | [Underwriting Decision Framework](t3-thread://v2/b664a8fe-6898-4fea-b793-813056f22934/mcp:launch:460c3a4547997e595897e9997ae5ffc95a17c103f94f21bfd1584442c26b01a1) | Materiality and stopping rules |
| [Which operations and records establish the exposure?](#industry-evidence) | [Industry Underwriting Intelligence](t3-thread://v2/b664a8fe-6898-4fea-b793-813056f22934/mcp:launch:605cee319c106b4fb7184b54e323268c75e5e0d5033df073e8a4b22973874ee7) | Restaurant delivery evidence by segment |
| [Why has this account reached us now?](#placement-research) | [Placement Intelligence](t3-thread://v2/b664a8fe-6898-4fea-b793-813056f22934/mcp:launch:51ca8e00a11410f8dcb0333f9c48d36fb615cbcae01add7e3ef7848afa1fed8b) | Incumbent exit scenarios |
| [What return do these terms support?](#actuarial-pricing) | [Actuarial Pricing Interaction](t3-thread://v2/b664a8fe-6898-4fea-b793-813056f22934/mcp:launch:8a671443f388ca9c7096f531a292a86b4c6a21910bb4147574419aded5ffac17) | Floor and improvement comparisons |
| [Can the agent support each conclusion with authorized evidence?](#workbench-integration) | [UW Workbench Integration](t3-thread://v2/b664a8fe-6898-4fea-b793-813056f22934/mcp:launch:91c01ad1007f008b3e29ed18f9219e77090656784be9fc0a67debd10b6160ee9) | Paired evaluation sheets |

**First shared decision.** When is an unresolved exposure important enough to pursue? Begin with the airport shuttle. Industry research identifies what can be measured. Placement research explains why the account is moving. Pricing identifies which assumptions could change. The decision framework turns these inputs into a specific next action. Integration tests whether the underwriter can trace it to evidence.

**How to coordinate.** Keep detailed work in the specialist checkout. Before implementation, check the branch against the current `main`. Share changes to common check IDs, examples and result formats with the affected teams. At a decision point, report the evidence, what changed, remaining uncertainty, tests, branch and commit, and the decision needed from headquarters. Record accepted decisions in the relevant guide and bring tested changes back to `main`. Git synchronizes files independently of T3 conversations.

**Baseline history.** The specialty library and placement research plan landed in `bdc2334`. The investigation engine, hotel cases and adapter followed in `f10a833`. The seven-principle action plan, screening, pricing review and workshop landed in `35ddfd5`. The review remains advisory. Underwriters retain their authority over broker requests, offers and binding.

## Decision framework

`feature/underwriting-decisions`

**Charter.** Turn the seven principles into evidence, follow-up and stopping rules. Own the next action and its explanation. The pricing reviewer owns the economics and the Workbench host verifies access and source identity.

**Current behavior.** The five hotel investigations shaped the rules. Preserve commercial discretion above the economic floor and record the rationale separately. Screen broadly, check related statements first and limit each conclusion to the sample. Investigate an incumbent exit independently of physical findings. Count only supported benefit during the term. The agent still relies on a reviewer for materiality and whether the search is exhausted.

**Next exercise.** Replay the airport shuttle with an advertisement, a staff exception and an alternative vendor register. Before asking the broker, write down two plausible answers, which decision would change, the cheapest reliable check and what would end the inquiry. Test an unknown vehicle owner separately from an unknown driver. Ask how to prioritize a possible severe passenger exposure when trip frequency is missing.

**Deliverable.** A decision table with one test per change in evidence. Keep one question across the four casualty lines, close only the sampled trips and flag any exposure that pricing still needs. Review the table with an underwriter before treating the proposed triggers as rules.

[Seven principles](admitted-retail-underwriting.md) · [Hotel cases](hotel-investigation-briefs.md) · [Action rules](../uw_intelligence/agent.py) · [Material gap example](../examples/assessments/transport-request.json) · [Decision tests](../tests/test_agent.py)

## Industry evidence

`feature/industry-intelligence`

**Charter.** Maintain the specialty criteria, evidence sources, segment differences and stable check identifiers. Give the decision and pricing teams a traceable account of what happened, who performed the work, how often and where evidence is missing.

**Current behavior.** The hotel guide grew into seven specialties across property, general liability, workers’ compensation, commercial auto and excess. Of 137 hotel decisions, 135 enter the engine. H125 and H126 stay outside investigation. The other 411 checks include shared and large-program items. The full scope reaches 546 unique checks. Detailed automated comparisons still focus on hotels.

Use annual revenue below $10M, $10M through $1B inclusive and above $1B. Preserve unknown revenue. More than 100 locations deepens review across lines. The large-casualty setting affects only casualty. Images and online reviews can suggest a check. Verify scope, recency and origin before relying on them.

**Next exercise.** Trace a restaurant overflow delivery through RS-A01 and RS-W03. Compare with hotel H084–H086. Reconcile dispatch, payroll duties, expenses and rental records. Who supplied the vehicle and driver? What could reveal business mileage when nobody claims reimbursement?

**Deliverable.** Three account-size variants with a documented match, exception and missing record. Separate employee cars, hired vehicles and vendor services. Preserve unknown quantities and identify possible double counting. Keep source files, compiled guide and tests aligned. The workbook is a separate snapshot.

[Field guide and sources](../intelligence/phase1/README.md) · [Industry criteria](../intelligence/phase1/industries.psv) · [WC and auto research](../research/03-workers-comp-and-auto.md) · [Scope logic](../uw_intelligence/catalog.py) · [Catalog tests](../tests/test_catalog.py)

## Placement research

`feature/placement-intelligence`

**Charter.** Establish who initiated the submission, what the insured still needs, what renewal terms remain available and why this carrier was approached. Track distribution route and market status independently. The broader Phase 1B plan includes wholesale and E&S. Current implementation stays with admitted retail.

**Current behavior.** A producer's report starts the inquiry. An established writer in the relevant line or a specialist with account history can raise urgency. Capture line, source and period. Check the producer's firsthand knowledge, dated notice, remaining offer and market context. A matching territorial withdrawal can explain placement. The roof discrepancy and water incidents stay open on their own evidence. Carrier identity alone never changes the technical indication.

**Next exercise.** Hold the hotel facts constant. Vary the broker report, territorial withdrawal, restricted renewal and conflicting correspondence. When does a written explanation settle the client's need? Which account-specific statement would reopen the technical investigation?

**Deliverable.** For each variant, record the source, requested terms, unanswered question, responder, urgency and stopping condition. Show which changed facts, if any, go back to the decision team. Keep the proposed interviews, historical reviews and premium-share hypothesis explicitly unvalidated.

[Phase 1B research plan](plans/2026-12-14-0017-phase-1b-placement-intelligence-plan.md) · [Manual pilot](../intelligence/phase1b/README.md) · [Incumbent example](../examples/assessments/established-incumbent.json) · [Comparison rules](../uw_intelligence/methods.py) · [Notice and survey](../examples/investigations/hotel-survey.json)

## Actuarial pricing

`feature/actuarial-pricing`

**Charter.** Connect verified exposure changes to the actuarial assumptions they challenge. Record rating support, commercial discretion, the broker's estimate and authority separately. Preserve the original indication, policy period and terms for comparison.

**Current behavior.** One fictional proposal at $112,000 clears a $108,000 floor against a $120,000 target and yields $3,360 after expected losses and costs. With sufficient evidence, support, authority and rationale it reaches discretionary review. Equality with the floor needs clarification. A separate roof case at $950,000 has a projected $20,000 underwriting deficit. A promised midyear repair shows $60,000 of possible benefit under optimistic assumptions and receives zero supported credit.

**Next exercise.** Compare the same terms above, exactly at and below the floor. Vary a missing rationale and exceeded authority independently. For roof work, test delayed completion, seasonal exposure, verification and savings already captured. Which evidence merits a model rerun, and what should the underwriter do exactly at the floor?

**Deliverable.** A side-by-side review that preserves each original result and records which input, authority check or assumption changed. Ask the pricing owner to resolve the floor rule. Keep improvement sensitivity separate from supported loss benefit and any authorized premium change.

[Pricing contract](pricing-review.md) · [Discretion](../examples/pricing/hotel-discretion.json) · [Roof promise](../examples/pricing/hotel-promise.json) · [Pricing logic](../uw_intelligence/pricing.py) · [Pricing tests](../tests/test_pricing.py)

## Workbench integration

`feature/workbench-integration`

**Charter.** Connect approved Workbench records to a reproducible, read-only investigation. Workbench owns access, assigned lines, approved methods, findings and workflow. The intelligence package returns evidence checks, unresolved questions and proposed actions.

**Current behavior.** The adapter was tested against Workbench snapshot 5f87b1a7 using simulated records. It rechecks the run, permissions, ledger and citations. With `with_actions=True`, remaining text on pages already read produces leads. A human still verifies meaning and scope. The adapter accepts no caller-supplied pages or pricing. The draft methods are undeployed.

**Next exercise.** Prepare a paired evaluation with the five unlabelled fictional packets. Keep model, access, budget and settings constant apart from the tested change. Use a fresh run per packet and record which methods were opened. Can the workflow propose a scoped observation from a page while preserving independent verification and an explicit unknown?

**Deliverable.** A baseline and candidate sheet scored from observed output. Record supported topics, missed topics and unsupported assertions separately. Check permission denial, stale or copied evidence, interrupted runs and line isolation. Return the findings to headquarters before any live rollout. No paired live-agent results exist yet.

[Host contract](workbench-investigation.md) · [Adapter](../uw_intelligence/workbench.py) · [Draft methods](../integration/hotel_skills/README.md) · [Evaluation protocol](../evaluation/README.md) · [Integration tests](../tests/test_workbench.py)
