# Underwriting decisions for admitted retail business

**Product reference 0.11 · U.S. commercial property and casualty · December 15, 2026**

The retail agent brings a client, a requested contract and a view of the market. The carrier has to decide whether it can offer terms that meet the client's needs and earn an acceptable return. Start with one insured, one line, one policy period and one version of the terms. Then review how the lines work together.

**Agreed principle 1 · Discretion below the technical target.** For a well-understood risk, an underwriter may quote a supported premium above the economic floor and below the technical target within delegated authority. Document why the expected return is acceptable. A shortfall against target alone does not trigger referral. The [hotel example](#the-first-decision) illustrates this principle with fictional figures.

**Agreed principle 2 · Commercial discretion.** Preserve the authorized underwriter’s ability to choose among supported options. Record the economics and rationale for the decision separately from the evidence that supports the rating calculation.

### Agreed principle 3 · Investigate broadly, then pursue material issues deeply

Give every applicable underwriting criterion an initial review using the submission and relevant, authorized, low-cost external sources. Reassess materiality as evidence arrives. Use it to decide how far to investigate, when to involve an underwriter and what to ask the retail agent.

- **Establish what is known.** Record the source, date, entity and location. Distinguish verified facts, leads and unchecked items. An unavailable source leaves a gap.
- **Test what could change.** Ask how plausible answers would affect appetite, technical price, terms or authority. Track confidence in the evidence separately from the consequences if the exposure is real.
- **Choose the next step.** Use the most informative available record first. If a consequential uncertainty remains, flag it for human review and combine overlapping requests across lines into one focused question for the broker. Weigh research cost, source reliability and broker effort separately.
- **Know when to stop.** When further evidence is unlikely to change the decision, record the rationale, scope and residual uncertainty. Reopen the question if new evidence changes that assessment.

### Agreed principle 4 · Verify related statements first

When two records conflict, confirm they cover the same entity, location, period and activity. Check related statements immediately and seek an explanation supported by records. Keep the change in confidence specific to the disputed facts.

- **Follow the connection.** A staff trip conflicts with a statement that a vendor drove every trip. Check employee driving, substitute arrangements, valet duties and vendor oversight. Identify who recorded the trip and how management prepared the supplement.
- **Decide whether to broaden the review.** If a documented correction resolves an isolated error, close that discrepancy and record why. If the explanation remains inadequate, similar exceptions recur or a shared reporting weakness emerges, identify which other statements could be affected and why. An isolated discrepancy alone establishes no intent and carries no account-wide credibility penalty.

### Agreed principle 5 · Match each conclusion to the evidence

Close a question for the locations, activities and periods the evidence supports. Before extending that conclusion across a portfolio, verify where the same agreements, operating practices and controls apply. Set the depth of additional sampling according to potential loss severity, variation in operations and the demonstrated reliability of controls.

- **Identify meaningful differences.** Group comparable locations and periods. Check exceptions such as local backup arrangements, peak demand or recent management changes.
- **Sample where the answer could change.** Select records that test those differences. Expand the sample if exceptions emerge or controls prove unreliable. Document what was checked, which conclusions rely on inference and what remains unknown.
- **Stop at the right scope.** Close the supported question when more records are unlikely to change the decision. Keep unresolved exposures visible and specify what would reopen the review.

At Seaport Hotel, the agreement and dispatch register support vendor operation for the November airport trips reviewed, including overflow. To assess the other two hotels, verify their contract coverage and actual backup procedures. A shared contract can still allow different local practices. Check peak-period dispatches where those differences could matter.

### Agreed principle 6 · Investigate why the incumbent is leaving

Treat a reported incumbent exit as a potential adverse selection signal. In admitted retail business, give an unexplained exit by a substantial, established writer of the relevant line high priority. Ask what the incumbent may have learned from underwriting, inspecting or handling claims on this account. Verify the placement and investigate the underlying risk in parallel.

- **Assess the signal.** Consider the incumbent’s premium volume and tenure in the line, experience with comparable risks in the territory and history on this account. Record the source, period and scope of any volume figure. Group size alone says little about a particular book. Leave unverified information unknown. A specialist with direct account knowledge can also warrant close attention.
- **Check the broker’s account.** Consider the retail producer’s firsthand knowledge, accuracy on prior submissions, relationship with the insured and current market conditions. Obtain the incumbent’s written position and any terms still available. Distinguish a territorial or class withdrawal, a change in terms and an account-specific underwriting decision. More than one reason can apply.
- **Test the connection.** Compare the decision date and stated reasons with inspections, open recommendations, losses and repairs. Seek evidence that could confirm or weaken a connection. Reassess urgency when the explanation arrives. Carrier identity and premium volume alone justify no pricing adjustment, risk penalty or decline.

At Seaport, a territorial withdrawal notice explains why replacement coverage is needed. Keep the survey discrepancy and water incidents open on their own evidence. A notice citing unresolved water damage would instead direct the investigation to the incumbent’s specific findings and proof of remediation.

### Agreed principle 7 · Limit credit to the benefit during the policy term

Give a promised improvement little weight in pricing a one-year policy. Start with the condition at inception. For any proposed reduction in expected losses, identify the specific loss mechanism, the likelihood and timing of effective completion, and how much of the affected exposure will remain before expiry. Preserve the original estimate.

- **Separate commitment from performance.** Funding, a signed contract and a start date can support a completion forecast. Verify the work and whether it addressed the cause of loss. A promise can justify follow-up even when it earns no pricing credit.
- **Weight the exposure remaining.** Include the possibility of delay or noncompletion. Use the share of preventable losses expected after the improvement takes effect. Half a year remaining implies half the annual benefit only if that exposure is uniform. Check for seasonality and any credit already in the model.
- **Revisit at renewal.** Record the effective date, verification and any recurrence. Test the next term on its own evidence. Keep expected loss changes separate from premium changes permitted under the rating plan.

**Current implementation.** The [admitted retail pilot](../intelligence/phase1b/Submission-Review.html) covers manual placement and evidence review. The [Python agent](agent-behavior.md) applies the seven principles to investigation actions and a [separate review of one pricing option](pricing-review.md). The underwriter and pricing team retain authority. The broader downstream process below includes work outside this pilot.

## 1. How underwriting evidence changes the technical price

Record the requested coverage, exposure basis and expiring terms. Ask the agent what changed, what the client must keep, what alternatives the client would consider and what supports the agent's estimate of the price needed to win. Keep that estimate separate from the loss estimate.

For each material discovery, record the source and date, the assumption it challenges, how the current model treats it and who will resolve it. Preserve the original indication.

| Underwriter's finding | Next action | When to stop |
| --- | --- | --- |
| A roof invoice covers one wing. The schedule shows a full replacement. | Confirm the work by building, correct affected inputs and rerun technical and rating calculations. | Both calculations reflect the verified roof sections. Retain any uncertainty about the rest. |
| The hotel installed water shutoffs. The rater already recognizes them. | Verify the devices operate, then check whether the loss model also reflects them. | If already captured in each calculation, give no second credit within either calculation. |
| A new maintenance program appears effective but the model has no corresponding variable. | Ask pricing to evaluate the mechanism, affected loss types and supporting experience. Check separately whether the rating plan recognizes the characteristic. | Record the approved response or leave the estimate unchanged. A promising improvement alone does not establish a dollar adjustment. |
| The agent reports a competing price 10% lower. | Compare values, deductibles, forms, brokerage costs and policy dates on like terms. | Revise the opportunity assessment. Revise loss assumptions only if the comparison reveals a material exposure or coverage difference. |

A fact can affect eligibility, expected loss, uncertainty, the premium available under the rating plan, or several of these. Record which changed and why. When a missing fact could reverse the decision, ask for the most informative record first.

Distinguish a change in the estimate from a decision to accept a lower return. When new evidence challenges the estimate, preserve the original inputs and document any authorized revision. When the underwriter accepts the estimate and quotes below target, keep the estimate intact and record the commercial rationale separately. A file can contain both decisions.

### Measuring hired and non-owned auto exposure

An empty owned-vehicle schedule can coexist with substantial business driving. A single employee trip warrants investigation. Its vehicle, frequency and annual exposure remain unknown. Assess any reporting gap separately from the credibility of the insured.

| Activity | Records to reconcile | Evidence for pricing review |
| --- | --- | --- |
| Employee vehicles used for work (H085) | Trip logs, job duties, mileage reimbursements and the reimbursement policy | Business drivers, trips, miles and passenger use by location. Identify unreimbursed driving and gaps in the records. |
| Vehicles rented or hired by the hotel (H086) | Rental agreements, invoices, expense ledger and dispatch logs | Contracting entity, vehicle type, rental days, cost of hire, mileage and purpose. |
| Vendor-operated transport (H084) | Service agreement, trip register, invoices and exception records | Determine who supplies and controls the vehicle and driver. Review retained obligations and insurance separately before classifying any spend as vehicle hire. |

Compare reported activity with observed activity for the same period. Avoid counting the same trip twice. Keep estimates and unknowns visible. If the gap could change the technical indication, ask pricing to test a supported range and retain the applicable rating plan's exposure basis. Zero reimbursed miles alone cannot establish zero business mileage.

The [CNA supplemental application](https://www.cna.com/sites/default/files/assets/bbfd5854-c459-4ffb-bc35-2b9d2e7497d3/HealtAHFHiredAndNonOwnedAutoApp_CNA.pdf) illustrates how to check reimbursement coverage and rental duration. [General Star's questionnaire](https://www.generalstar.com/assets/pdf/Applications/Casualty%20Brokerage/Updated%20in%202019/052019ALL%20OTHER%20HNOA%20APP_rev.pdf) illustrates trip, cost and mileage measures. These are examples of data collection. The applicable carrier plan governs rating.

## 2. How much price is enough?

Keep these values distinct even when two happen to be equal. Compare annual premiums on the same coverage, exposure, carrier share, commission and fee basis.

| Value | Source and use |
| --- | --- |
| Technical target | Actuarial indication for these terms and the carrier's target return. State whether it includes expenses, reinsurance and capital. Record model version, material assumptions and uncertainty. |
| Economic floor, if defined | Carrier's lowest acceptable economics for this version. Distinguish it from any contractual or rating-plan minimum premium. Never derive it from a universal percentage of technical price. |
| Supported premium or options | Current rating plan for the issuing company, state, product, effective date and verified characteristics. Record the calculation and support for each adjustment. The result can be a single premium. |
| Achievable premium | Retail agent's estimate, source and confidence. Separate a negotiating target from an actual client ceiling or a comparable renewal proposal. |
| Quoted premium | Exact terms, premium and approval released to the agent. Track each revision. |
| Bound premium | Price and coverage actually accepted after all changes. Reconcile later endorsements and audits separately. |

**Price adequacy = comparable premium ÷ technical target for the same version.** Label it estimated, quoted or bound. If the target is absent or stale, leave adequacy unknown. Keep a below-target quote visible even after someone approves it.

## 3. Which coverage changes are worth testing?

Start with the requested contract. Ask the agent which single change the client would actually entertain. Check product availability, required protection and the insured's ability to retain loss. For each viable alternative, re-estimate covered loss, volatility, reinsurance, capital, price and authority. Show the insured's incremental exposure alongside the premium savings.

| Line | Evidence that could change the economics | What to compare |
| --- | --- | --- |
| Property | Leak history by location, repair closeouts and ground-up loss amounts | Covered loss under each deductible, catastrophe accumulation and lender requirements |
| General liability | Event operations and actual tenant responsibilities | Coverage for the changed operation, severity and any effect on umbrella coverage |
| Workers' compensation | Payroll by duty, employer changes and verified experience data | Correct classifications and exposure first. For eligible deductible programs, examine reimbursement and collateral. |
| Commercial auto | Dispatch records reveal passenger trips absent from the schedule | Actual use, mileage, garaging and required liability protection. Test a physical damage deductible separately. |
| Umbrella or excess | Changes in underlying limits, exclusions or defense treatment | Which losses reach the layer, what remains uncovered and whether the proposed underlying program qualifies |

For a package, display each line's result and the total, counting shared expenses once. Cross-line support requires an explicit carrier rule and a review of what happens if only one line binds. Check accumulation and capacity before offering a large share.

## 4. Who should act?

| Finding | Proposed action |
| --- | --- |
| Essential evidence is missing or disputed | Investigate the fact most likely to change the answer. Identify who can resolve it. |
| The risk or requested terms fail a binding eligibility, capacity or coverage requirement | Test an available alternative or pass on those terms. Refer genuine exceptions only to the owner authorized to resolve them. |
| A viable price is available and meets target | Pursue within authority. Negotiate from the supported options and confirm the client's priorities. |
| A supported price clears the floor but misses target | For a well-understood risk, the underwriter may quote within delegated authority with a documented economic rationale. Refer if authority is exceeded or another referral condition applies. |
| The only achievable premium is below the economic floor or unsupported by the rating plan | Test another permitted structure or ask whether the client can move. Pass if neither changes the outcome. A manager's economic approval cannot supply a missing rating basis. |
| The final terms change | Reconcile coverage and rerun affected calculations before binding. Retain the decision owner and conditions. |

For small business, use existing rating inputs and resolve decisive exceptions. For middle market, reconcile locations and compare credible alternatives. For large schedules and casualty programs, add portfolio concentration, program structure and required specialist review. Follow the actual carrier's authority for every segment.

## 5. How to learn from outcomes

At quote and bind, freeze the evidence, rating calculation, technical indication, expected losses, terms and rationale. Preserve both the original model result and any separately approved revision. Record the reason for a lost opportunity and distinguish verified feedback from the producer's estimate.

- **Commercial review.** For all opportunities, track quote, bind, decline, withdrawal and reason. Measure how accurately agents' estimates predicted a viable price on comparable terms. A competitor winning says little about expected loss.
- **Technical review.** For bound business, compare developed losses and claim expenses with the original expectations at comparable maturity and earned exposure. Separate frequency, severity, catastrophe effects and exposure changes. Use comparable cohorts by line, class, size and policy year.
- **Judgment review.** Track revisions to technical estimates separately from decisions to accept a lower return. For comparable bound risks, check whether actual costs tracked the frozen estimate and whether the achieved return justified the discretion used. Account for selection and small samples before changing guidance. One claim-free term cannot validate a credit. Unwritten accounts provide no observed claims outcome for the proposed policy.
- **Ownership.** Underwriting reviews the decision, actuarial reviews calibration, and product leadership decides whether to revise rating rules or authority. Keep the original decision reproducible.

## The first decision

A middle-market hotel operator requests property coverage through its retail agent. The current program has a $25,000 water damage deductible per occurrence. Assume appetite, capacity and the evidence checks are satisfactory. The agent believes $112,000 will win on current terms. The agent has not confirmed whether the client can take a larger deductible.

| Annual economics | A · Requested | B · Alternative |
| --- | ---: | ---: |
| Water damage deductible per occurrence | $25,000 | $50,000 |
| Projected costs before acquisition expenses and overhead | $84,000 | $70,000 |
| Technical target | $120,000 | $100,000 |
| Illustrative carrier economic floor | $108,000 | $92,000 |
| Premium supported by the example rating plan | $112,000 | $102,000 |
| Agent's estimated winning premium | $112,000 | Unknown |
| Supported premium as a share of target | 93.3% | 102.0% |
| Expected contribution toward fixed overhead | $11,200 | $16,700 |
| Budgeted overhead allocation at 7% | $7,840 | $7,140 |
| Expected underwriting result after budgeted allocation | $3,360 | $9,560 |
| Underwriting decision | Quote $112,000 within authority | Alternative only |
| Bound premium | Unknown | Unknown |

The example borrows the [hotel study's pricing assumptions](../research/01-hotel-underwriting.md#13-how-i-actually-price-the-insurance). Projected costs include covered losses, claims handling and net reinsurance cost. For this illustration, 15% of premium goes to acquisition costs. The 7% operating allowance allocates payroll and overhead already committed for the year. Verify that split with finance before applying it. The 8% target margin includes the return provision. Divide projected costs by 70% to obtain the technical target. Subtract them from 85% of premium for contribution, or from 78% for the result after budgeted allocation. The floors are independent assumptions. Real terms can change expenses and required return.

**A earns an expected 3% underwriting margin against an 8% target.** The premium is $8,000 short of target. At $112,000, the 8% target allows $78,400 of projected costs, a $5,600 gap from the estimate. A 5% increase in the $84,000 estimate would turn the $3,360 expected profit into an $840 loss. This is a sensitivity test.

**B saves the client $10,000 in premium and adds up to $25,000 of retained loss per affected occurrence.** Before relying on B, ask the agent about lender restrictions and the client's retention capacity. Ask pricing to demonstrate the assumed $14,000 annual cost reduction using loss amounts before deductibles. The alternative only has $1,400 of cost headroom at the target margin.

Separate expected claims transferred to the insured from changes in carrier expenses or reinsurance. If the entire $14,000 reduction were additional losses paid by the customer, the customer's expected premium plus retained losses would rise by $4,000. The client's first question should be how much extra risk they are buying back for the saving.

**First call to the agent.** “What tells you $112,000 will win on identical terms, and could the client accept a $50,000 water deductible for $10,000 of annual savings?”

### Decision record for A

**Quote $112,000 on the requested terms within delegated authority.** Keep the $120,000 technical target and $84,000 cost estimate unchanged. The agent's estimate is evidence about the opportunity. It establishes neither a firm buyer ceiling nor acceptance of a quote.

**Proposed internal file note.** “The documented facts support $112,000 with the requested $25,000 water deductible. This clears our floor by $4,000. Assuming no better use of that capacity, binding adds $11,200 toward committed overhead and leaves $3,360 after the budgeted allocation. I accept the lower return within authority. Reopen the decision if the loss estimate, coverage or servicing needs change.”

## Case 5 · A promised roof replacement

This fictional pricing exercise extends the [Seaport survey case](../examples/investigations/hotel-survey.json). The promise and dollar amounts are workshop assumptions. The survey establishes which roof section remains original. The cause of the water entries is still open.

At $950,000 premium, $720,000 expected losses and $250,000 fixed other costs, the expected underwriting result is a $20,000 loss. Breaking even requires $20,000 in avoided losses this term. A 10% target margin requires $115,000. The economic floor is unspecified.

For an optimistic sensitivity, assume a repair would eliminate the entire $120,000 annual increase in expected losses, takes effect exactly halfway through the year with certainty, and the preventable losses are spread evenly. That saves $60,000 this term and leaves $40,000 expected profit, a 4.2% margin. The evidence supports no such attribution or completion date. Carry the current-condition estimate for this file until better evidence arrives.

## Scope and sources

This reference covers the admitted retail portion of the [Phase 1B research plan](plans/2026-12-14-0017-phase-1b-placement-intelligence-plan.md). The [existing Workbench review](../intelligence/Workbench-review.md) keeps agent evidence gathering separate from controlled pricing calculations and human authority. This draft changes no system permissions or carrier rules.

- [ASOP 29, section 3.3](https://www.actuarialstandardsboard.org/asops/expense-provisions-for-prospective-property-casualty-risk-transfer-and-risk-retention/) addresses matching expense assumptions to how costs arise. The hotel figures are fictional.
- [Selective 2025 Form 10-K, Item 1](https://www.sec.gov/Archives/edgar/data/230557/000023055726000006/sigi-20251231.htm) describes actuarial collaboration on commercial pricing and individual pricing decisions within delegated authority. It is one carrier's practice.
- [ASOP 53, sections 3.8–3.15](https://www.actuarialstandardsboard.org/wp-content/uploads/2018/01/asop053_190.pdf#page=10) addresses experience, changed contracts, credibility, infrequent loss and reinsurance. [ASOP 30, sections 3.1–3.4](https://www.actuarialstandardsboard.org/asops/treatment-profit-contingency-provisions-cost-capital-propertycasualty-insurance-ratemaking/) discusses the cost of capital for the specific transfer.
- [Ohio Administrative Code 3901-1-22, paragraphs D–H](https://codes.ohio.gov/ohio-administrative-code/rule-3901-1-22) illustrates limits on duplicating factors and the need for evidence under covered modification plans. It has express exceptions. Verify the applicable jurisdiction, product, rule version and authority for an actual submission.
