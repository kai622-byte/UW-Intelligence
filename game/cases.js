// Each citation is weighed separately for Property and Casualty.
// Numbers inside refs are the numeric parts of the decision IDs in the training index.
const source = (title, text, p, c, reason) => ({ title, text, p, c, reason });
const call = (face, role, ask, reply, record, repeat = false) => ({ face, role, ask, reply, record, repeat });
const spot = (name, icon, x, y, art, refs, sources, call) => ({ name, icon, x, y, art, refs, sources, call });
const choice = (label, detail, credit, feedback, needs, unverified) => ({ label, detail, credit, feedback, needs, unverified });
const decision = (title, brief, spot, refs, options) => ({ title, brief, spot, refs, options });
const CASES = [
{
  name: 'The Harborlight Inn', image: 'harborlight', tier: 'small', band: 'Small business',
  address: 'Briarport, Maine', scale: '150 rooms', sales: '$7.4M', year: 2025,
  entity: 'Harborlight Realty LLC', operator: 'Pier Street Lodging LLC',
  business: 'One waterfront inn. Rooms, breakfast and airport transfers.',
  broker: '“Fully renovated last spring. No claims on the books and no vehicles on the schedule. Can we get credit for the upgrades?”',
  mission: 'Find out what changed behind the fresh paint.',
  story: 'A second leak closes the east corridor on a sold-out weekend. A guest asks for medical expenses. The agency also sends a worker incident report. Both refer to the same patch of wet carpet.',
  turn: 'A signed pipe replacement scope and a successful pressure test would support fresh credit. Continued leaks without verified repairs would move the file to referral. Northline is considering this inn for its regional group.',
  spots: [
    spot('Roof & renovations', 'roof', 32, 25, 0, [14,17,22], [
      source('Aerial image · Sep 2023', 'Slate shingles on both wings. The east ridge looks darker. The photo predates the advertised work.', 2,0,'A dated view establishes a baseline. It cannot rule out later work.'),
      source('Paid invoice 418 · Apr 2024', 'Lobby finishes, guest bath tile and east roof tear-off with new shingles on 30% of total roof area. No pipe work billed.', 6,0,'The paid scope supports partial roof credit. A tile job tells you little about the pipes.')
    ], call(1,'Facilities manager','Which roof sections passed inspection?', 'Only the east wing. We left the older west slope alone. The tile crew never opened the walls.',
      source('Final inspection · May 2024', 'Inspector signs off on the east section in invoice 418. No west roof or plumbing work in this permit.',6,0,'Confirms the same limited scope already documented on the paid invoice.'), true)),
    spot('Guest rooms', 'drop', 68, 43, 1, [22,23,24,109], [
      source('Guest review · Feb 2025', '“Moved rooms at midnight. Damp carpet again on the third floor.” The reviewer gives no room number.',0,0,'A useful lead only. It establishes neither a loss amount nor an insurance claim.'),
      source('Night log · Jan–Feb 2025', 'Three east-wing water outages. Rooms 312–315 blocked twice. Staff dried the hall and reopened rooms. No permanent fix recorded.',6,4,'A dated internal record shows repeat disruption and a potential hazard. It does not prove a claim.'),
      source('Carrier report · Mar 2025', 'No property claims reported for this address from Jan 2023 through Feb 2025. Liability and staff injuries are outside this report.',3,0,'Strong for reported property claims only. This misses the internal outages.')
    ], call(1,'Facilities manager','Which work orders closed, and what did the hotel pay below its deductible?', 'Three callouts on the same supply line. We paid them ourselves. The contractor is still pricing a permanent repair.',
      source('Repair ledger & declarations', 'Tickets 11, 18 and 26 cost $1,400, $2,100 and $2,800. Each separate incident fell below the $10,000 amount the owner bears per water loss. Temporary clamps only.',6,4,'The tickets explain the clean carrier report and leave a specific repair to verify.'))),
    spot('East corridor', 'people', 19, 62, 3, [35,45,46,47,48,49,56,64], [
      source('Incident book · Feb 12', '18:10 leak at 312. Guest reports a slip at 18:18. Agency housekeeper reports a fall at 18:23. Barrier logged at 18:31. No claim numbers assigned.',5,6,'One hazard led to two reports. Keep separate guest and worker files and check the response delay.'),
      source('Management agreement · 2025', 'Pier Street operates the premises, directs all shifts and pays core staff in Maine. Tide Staff supplies weekend cleaners. Owner performs no shifts.',1,6,'Premises control and direct payroll are documented. Agency coverage still needs its own check.')
    ], call(4,'Housekeeping lead','Who paid the cleaner and recorded the fall? Who controlled the shift?', 'I set the checkout list and called Tide. We put it in our incident book. Tide issued the paycheck and a first report. The shift was mostly heavy checkout cleans.',
      source('Shift sheet & Tide receipt', 'Feb 12 roster matches the agency invoice and first report. Tide policy dates and state listing remain outstanding. No liability decision recorded.',1,6,'This identifies supervision and notice without deciding compensation. Compare similar checkout workloads.'))),
    spot('Airport shuttle', 'van', 86, 75, 4, [45,74,84,85,97,99], [
      source('Booking page · Mar 2025', '“Airport shuttle included. Reserve at our front desk.” The application lists zero hotel-owned vehicles.',0,2,'Advertising shows an offered service. It cannot establish who drives, owns or insures the vehicle.'),
      source('Transport file · Mar 2025', 'Bay Link certificate on file. No signed service contract or hotel protection endorsement attached. A desk clerk claimed $64 mileage for supply pickups.',0,6,'The file identifies two different exposures. A certificate alone cannot establish protection for the hotel.')
    ], call(2,'Front desk lead','Who drove the last transfer, and whose car carried supplies?', 'Bay Link sent its driver. They sometimes use another company. Our clerk used a personal car for linens.',
      source('Dispatch & expense slips', 'March 8 transfer signed by Bay Link. Two staff-car errands reimbursed. No approval record for substitute operators.',0,6,'These records distinguish vendor dispatch from staff use. Both need separate insurance checks.'))),
    spot('Front office', 'ledger', 49, 72, 2, [25,28,29,30,31,32,33,99,128], [
      source('Building appraisal · Mar 2025', 'Current rebuild estimate $18M excluding land. Submitted building limit $14M. Contents sit on a separate schedule. Some pipe parts take six weeks.',6,0,'An itemized rebuild figure challenges the proposed limit. Do not add the land or count contents twice.'),
      source('Booking ledger · 2024', 'Room receipts $6.9M plus $0.5M other receipts. Normal month runs 70% full at $180 per sold night. A $245 holiday listing is for one date.',6,0,'Actual sold room data supports a normal month. Test holiday demand and other income separately.'),
      source('Draft excess form · §4', 'Extra $2M above $1M per covered accident, only after scheduled primary insurance pays $1M. Passenger transport excluded. Non-owned errands absent from schedule.',0,6,'The passenger exclusion and missing use matter even if a primary policy responds.')
    ], call(6,'Controller','How long until bookings recover after a water closure?', 'Six weeks for the parts, then drying and inspection. Groups may take another month to return if we miss the summer dates.',
      source('Group calendar & parts order', 'Six-week supplier lead time. Two July blocks have full cancellation rights if the east wing closes. Contractor completion date still open.',6,1,'The lead time and group terms justify testing a longer income interruption.')))
  ],
  terms: {
    scope: decision('Renovation credit','Set the building age assumptions that will go into the quote.',0,[14,17,22,23,24],[
      choice('Reset the whole building','Apply the new roof and plumbing year to both wings.',0,'The west slope and supply lines stayed in service. The invoice only covers one roof section and finishes.'),
      choice('Split the roof schedule','Credit the documented 30% only. Keep the original pipe dates and require a permanent repair check.',1,'The paid scope supports the split. The outages still warrant a repair ticket and a test.'),
      choice('Hold credit for inspection','Use existing dates until a survey checks both slopes and the recurring leak.',1,'Conservative and targeted. A survey could support partial credit without assuming the bathrooms were repiped.')
    ]),
    offer: decision('Building & downtime','The owner requests a $14M building limit and 30 days of lost income protection. Choose your authority and conditions.',4,[25,28,29,30,31,32,33,134],[
      choice('Offer with conditions','Use $18M subject to appraisal reconciliation. Before binding, require repair proof and an income worksheet testing a longer closure.',1,'The owner can close a specific gap. The six-week parts delay alone challenges 30 days. Check the demand recovery period too.'),
      choice('Accept the requested terms','Keep $14M and use a month of gross receipts as the income limit.',0,'The rebuild estimate is $4M higher. Gross sales ignore saved costs and the proposed period may expire during repairs.'),
      choice('Refer the open repair','Send the repeat leak and valuation gap to engineering. Revisit after a pressure test and a longer recovery estimate.',1,'Repeated outages without a final test justify a focused referral. Release it once the repair and replacement basis are verified.')
    ]),
    guest: decision('Guest liability','A guest reports a fall by room 312. Decide how to handle the premises exposure.',2,[35,45,64],[
      choice('Open a guest review','Check Pier Street’s barrier timing, preserve notice and verify corrective work before offering premises terms.',1,'Pier Street controls the hall. The incident book shows a delay. A report warrants investigation without deciding fault.'),
      choice('Close as claim-free','Rely on the carrier’s zero property count and give a clean-history credit.',0,'That report covers property only. It cannot clear a guest injury or explain the late barrier.'),
      choice('Refer both slips together','Send one event timeline to claims with separate guest and worker files. Hold terms for a response audit.',1,'The common leak links the reports. Distinct injured parties and insurance questions still need separate handling.')
    ]),
    worker: decision('Workers’ comp','This coverage concerns work injuries. Decide which staff and payroll records to check.',2,[46,47,48,49,56,64],[
      choice('Assign the loss to Pier Street','Count the cleaner on hotel payroll because the supervisor logged the fall.',0,'Supervision and incident logging alone do not decide payroll, coverage or responsibility.'),
      choice('Exclude all agency hours','Rely on the staffing invoice as proof that Tide insured every shift.',0,'An agency invoice identifies a service. It says nothing about a policy’s dates, covered employers or work states.'),
      choice('Reconcile the shift','Match timecard, payor, supervisor, agency terms, Maine coverage and both notices. Refer unresolved payroll before binding.',1,'This distinguishes control, payment and reporting. Check coverage dates and review checkout workload separately.')
    ]),
    auto: decision('Commercial auto','The broker schedules zero vehicles. Choose the driving exposure to put on file.',3,[74,84,85,97],[
      choice('Check two routes to risk','Verify vendor and substitute protection. Review authorized errands, personal insurance and hotel non-owned liability separately.',1,'Airport service and personal-car errands require different evidence. A liability form may leave the clerk’s own car damage uncovered.'),
      choice('Treat this as fleet-free','Remove auto from review because the hotel owns no vehicles.',0,'The desk still arranges transfers and reimburses mileage. Zero titles do not eliminate driving exposure.'),
      choice('List Bay Link as confirmed','Use the dispatch slip to identify the last driver’s firm. Require substitute approvals, endorsements and staff-car checks.',1,'The slip verifies that trip only. You kept future substitutions and employee vehicles in scope.',3,'You cited a dispatch slip you never obtained. The certificate cannot confirm who drove. Call the front desk or keep the operator conditional.')
    ]),
    excess: decision('Excess insurance','Test a $1.6M passenger liability loss. Assume a primary insurer pays $1M. Check the actual draft for the additional layer.',4,[97,99,128],[
      choice('Promise the $600,000 balance','Count primary payment as enough to activate the extra layer.',0,'Payment reaches the attachment amount, but §4 excludes passenger transport. The $600,000 stays outside this draft.'),
      choice('Refer the gap','Show $0 from this draft for the passenger event. Require aligned passenger and errand wording before including them.',1,'The exclusion survives primary payment. The missing non-owned schedule also needs correction.'),
      choice('Offer narrower excess','Disclose the passenger and errand gaps in writing. Keep them outside the offer pending separate approval.',1,'A limited proposal can be clear about the $600,000 gap. Confirm the buyer accepts it and seek separate terms if needed.')
    ])
  }
},
{
  name: 'Northline Hotels', image: 'northline', tier: 'middle', band: 'Middle market',
  address: 'Great Lakes & Northeast', scale: '20 hotels', sales: '$144M', year: 2026,
  entity: 'Northline Hotels Inc.', operator: 'Alder (16) & Birch (4)',
  business: 'Regional group with conference hotels, airport routes and the newly added Harborlight Inn.',
  broker: '“We took over Harborlight. Both managers finished their refresh. Alder has twice as many guest claims as Birch. Can we inspect Alder alone?”',
  mission: 'Find the pattern across managers and building ages.',
  story: 'A supply line lets go at an older Birch hotel during a convention. The displaced group cancels its block. At renewal the administrator adds minor Alder incidents to the retained-loss file.',
  turn: 'Verified pipe work and matched incident reporting could narrow the inspections. Another failed repair or an unresolved relief driver would justify extending the hold. Meridian has made an offer for all 20 hotels.',
  spots: [
    spot('Older annex', 'roof', 53, 35, 6, [17,22,23,24,108], [
      source('Water register · 2025', 'Alder had 6 leaks at 4 pre-1990 hotels and 1 at 12 newer hotels. Birch had 4 leaks at 2 pre-1990 hotels and none at 2 newer hotels. Full-year sites.',6,2,'Both managers show a cluster in the older buildings. Sampling by age can reveal a common cause.'),
      source('Capital ledger · Dec 2025', 'Six older hotels received paint, tile and vanities. The project line reads “bath remodel.” No drain or supply line quantities.',6,0,'The paid line items document finishes. They cannot substantiate new plumbing.')
    ], call(1,'Regional engineer','Did you replace the supply lines at the older hotels?', 'Only two test sections at the Birch annex. We have a quote for the other sites. Neither manager has completed the common risers.',
      source('Annex work order · Jan 2026', 'Two local repairs to vertical supply pipes. Engineer recommends sampling the same joints in all six older buildings.',6,2,'A shared failure mode justifies a targeted inspection program.'))),
    spot('Lake wing', 'ledger', 23, 40, 8, [25,28,31,32,33], [
      source('Valuation screen · Jan 2026', 'Two convention hotels each list $22M for the building. Current replacement screens suggest $29M each. Other sites are within 5% of the screen.',6,0,'The $7M gaps flag specific buildings for appraisal. A screening estimate is provisional.'),
      source('Convention contracts · 2026', 'Groups may cancel when 20 rooms close. Peak dates drive 40% of annual group receipts. Submitted recovery window is 45 days.',6,2,'Group cancellation can multiply the effect of a partial closure. Compare time limits to repair and rebooking.')
    ], call(6,'Controller','What could push a reopening past the convention?', 'Our custom valves have a 70-day delivery window. The supplier confirmed yesterday. We might lose the whole block.',
      source('Valve lead sheet · Feb 2026', 'Supplier quotes 70 days before installation. Major event starts day 52. No alternate stock on file.',6,0,'A documented bottleneck challenges the proposed income period.'))),
    spot('Claims counter', 'people', 44, 69, 2, [108,109,110,111,112], [
      source('Guest runs · Jan 31, 2026', '2025 incidents. Alder reports 24 guest claims over 600,000 occupied nights. Birch reports 12 over 150,000. One open $410,000 Alder claim includes its reserve.',2,6,'The counts need matched exposure. Preserve the open estimate and confirm each reporting threshold.'),
      source('Broker comparison · Feb 2026', '“Alder had twice the claims, so its controls must be worse.” Incident thresholds and group use left blank.',0,0,'Raw counts do not adjust for the fourfold difference in occupied nights or for reporting rules.')
    ], call(3,'Claims manager','Which incidents entered each report? How do the hotel operations differ?', 'Alder sends only files above $5,000. Birch reports from dollar one and runs more banquet events. We have separate records for the small Alder files.',
      source('Reporting instructions · 2025', 'Alder retains files up to $5,000 outside the carrier run. Birch reports all. Obtain the retained register before combining costs.',2,6,'Different thresholds distort comparisons. Rebuild the same basis without duplicating files.'))),
    spot('Shuttle stand', 'van', 13, 78, 4, [89,90,91,97,99], [
      source('Route log · Feb 4', 'Birch van B4. A night clerk drove the 05:30 airport trip after a full desk shift. Relief approval field blank.',0,6,'The time and missing approval are actionable even on a short trip.'),
      source('Excess draft · schedule B', 'Passenger trips in B4 included. $3M excess only after a scheduled primary pays its full $1M per accident. Current primary shows $750,000. No drop-down for a shortfall.',0,6,'The primary cannot satisfy the stated exhaustion condition. Passenger permission alone cannot close the gap.')
    ], call(5,'Dispatcher','Was the relief driver approved and rested?', 'We used the night clerk after a sick call. The regular driver list is current. I could not find a relief sign-off.',
      source('Clock & driver roster', 'Clerk on duty from 21:00 to 06:15. License review pending. Clerk absent from approved passenger roster.',0,6,'The actual hours and missing roster entry support stopping that assignment until corrected.'))),
    spot('Housekeeping', 'cart', 81, 61, 5, [46,49,52,56,64], [
      source('Birch payroll · Q4 2025', 'Direct housekeeping hours fell 18% as occupancy rose. Agency costs moved to purchased services. Two checkout-shift strains appear in the incident book.',0,6,'Moving expense categories can hide labor exposure. Match hours and tasks before drawing conclusions.'),
      source('Supplier brochure · 2025', '“Our insured cleaners keep your compensation costs low.” No employer or effective dates listed.',0,0,'Marketing cannot verify staffing coverage or determine the payroll base.')
    ], call(4,'Housekeeping lead','Can you confirm the agency expense category?', 'Yes. We moved the agency invoices to purchased services last quarter. Payroll already shows that change.',
      source('Expense summary · Q4 2025', 'Duplicate of the purchased services total. No time sheets or insurance terms included.',0,2,'Repeating the ledger does little to explain hours, oversight or state coverage.'),true))
  ],
  terms: {
    scope: decision('Inspection route','You have two initial site visits. Choose a route and the trigger for widening it.',0,[17,22,23,24,137],[
      choice('Send both visits to Alder','Pick the two hotels with the most guest incidents and credit the chain-wide refresh.',0,'Guest counts do not locate the pipe problem. Ten of eleven water incidents are at older buildings under both managers.'),
      choice('Pair two older sites','Inspect one older loss site per manager. Match work orders to pipe materials and expand if the failures match.',1,'The common vintage warrants testing the same components under both operators. Protect the remainder with a documented follow-up.'),
      choice('Test the age pattern','Visit the worst older Birch location and a newer comparison site. Review all six older repair files before granting credit.',1,'The highest older-site rate is a lead. The comparison and cross-manager file check help separate age from operating practice.')
    ]),
    offer: decision('Convention exposure','Set building and income terms for the two outliers before extending the group offer.',1,[25,28,31,32,33,134],[
      choice('Refer the two outliers','Hold the convention properties for appraisals and a peak-season cancellation test. Condition the remainder on pipe review.',1,'This isolates two material value gaps and protects the other sites while the sample develops.'),
      choice('Average across the chain','Accept $22M each and 45 days because most buildings passed the screen.',0,'Portfolio averages conceal a $7M gap per outlier and a single closure could displace an entire group.'),
      choice('Offer subject to revision','Use $29M each provisionally. Require valuation sign-off, repair dates and a longer income test before commitment.',1,'A provisional screen can guide negotiations. Require final support and model the group cancellations separately.')
    ]),
    guest: decision('Guest liability','Use the occupied-night comparison to decide where to investigate. Costs include an open Alder reserve.',2,[108,109,110,111,112],[
      choice('Load Alder alone','Raise its terms based on the additional twelve claims. Discard the open file until closed.',0,'Alder has four times the exposure. Removing an open large loss also understates its potential cost.'),
      choice('Compare on equal terms','Investigate Birch’s higher reported rate. Match thresholds, event use and retained losses. Keep the large open file.',1,'Birch reports twice the rate. Different uses, claim sizes and reporting rules could explain the difference. Review several years before pricing.'),
      choice('Rebuild the missing layer','Use the confirmed $5,000 threshold to obtain Alder’s retained files. Match years, large losses and banquet exposure.',1,'The instructions identify a missing layer. Check overlap with the carrier run and update reserve estimates before using costs.',2,'The run did not disclose the threshold. Verify it with claims before specifying the missing amount.')
    ]),
    worker: decision('Workers’ comp','Housekeeping hours fell as occupancy rose. Decide how to treat the apparent improvement.',4,[49,52,56,64],[
      choice('Credit the payroll decline','Drop the projected labor base by 18% using Birch’s direct hours.',0,'An expense transfer can imitate a safety improvement. Shift volume and exposure may have increased.'),
      choice('Bridge the labor records','Reconcile hours, agency payments, supervision and coverage by state. Compare checkout tasks behind the strains.',1,'The bridge separates real exposure changes from bookkeeping. Confirm the work and policy before setting payroll.'),
      choice('Hold Birch for audit','Send its agency contracts, seasonal time sheets and injury reporting split to audit before including those teams.',1,'A targeted audit can resolve a material uncertainty without penalizing both managers.')
    ]),
    auto: decision('Commercial auto','The route is four miles. The dispatcher needed last-minute relief on a 05:30 transfer.',3,[89,90,91],[
      choice('Allow short-route relief','Require a regular license on file but leave assignment to the night desk.',0,'Short mileage does not resolve passenger approval or the effect of a full prior shift.'),
      choice('Restrict relief drivers','Require approved, rested substitutes, checked licenses and timecards before the next assignment. Sample the other sites.',1,'The control follows the dual role. Sampling finds out whether the same exception occurs elsewhere.'),
      choice('Refer passenger operations','Hold B4 pending roster review and a tested relief plan. Keep other routes subject to the existing list.',1,'This targets the recorded exception. Confirm that the roster and actual dispatch match before lifting the hold.')
    ]),
    excess: decision('Excess insurance','Test one $1.8M B4 passenger accident under schedule B. Assume the current primary pays its $750,000 maximum.',3,[97,99,128],[
      choice('Offer the draft as seamless','Show $1.05M from excess after the primary pays.',0,'The draft requires $1M of primary payment and will not fill the gap. The present arrangement fails that condition.'),
      choice('Require a primary increase','Offer only after primary is raised to $1M and the schedule matches. Then test $800,000 excess.',1,'With $1M paid and all other terms met, the remaining $800,000 fits. Verify effective dates and passenger use.'),
      choice('Refer a lower attachment','Withhold the layer until the form is rewritten to accept $750,000. Retest passenger coverage across both policies.',1,'A written change could align payment at $750,000. Without it, do not promise any excess recovery.')
    ])
  }
},
{
  name: 'Meridian Lodging Partners', image: 'meridian', tier: 'large', band: 'Large schedule',
  address: 'U.S. portfolio', scale: '120 hotels', sales: '$1.6B', year: 2027,
  entity: 'Meridian Lodging Partners LP', operator: 'Meridian Ops & affiliates',
  business: 'Private equity (PE) platform. Northline is the latest purchase. Shared fleets and agency labor cross entity lines.',
  broker: '“We’re up to 120 hotels with Northline. Our sponsor stands behind us. Lower the wind deductible and roll every new hotel into the program.”',
  mission: 'Trace one storm and one crash across the portfolio.',
  story: 'One storm hits all eight coastal hotels. As the losses come in, the platform signs another purchase. A payment demand also arrives for the third passenger in crash M7.',
  turn: 'Verified liquidity, clean location data and layer approval could release a limited offer. Missing seller history, an excluded affiliate or unfunded obligations would keep the affected risks on hold.',
  spots: [
    spot('Storm corridor','storm',77,27,7,[113,114,115,116,117,118,119,127],[
      source('Location audit · Mar 2027','Eight coastal hotels at $30M each. Two records share headquarters coordinates. Ground-floor switchgear and flood elevations are unverified. Wind wording excludes inundation.',6,1,'Bad locations and mixed perils can distort a common storm. Verify the buildings and separate flood from wind.'),
      source('Wind endorsement · §8','Each affected site bears 5% of its declared value. One $25M limit applies to the entire storm after those deductions. No reinstatement in this example.',6,0,'This sets the calculation order. A percentage of value is different from a percentage of loss.')
    ],call(8,'Risk engineer','Which correlations are missing from the model?', 'We corrected the two coordinates. Wind now spans one corridor. Surge, business interruption and the insurer’s nearby hotels are still outside this run.',
      source('Model change log · v3','Eight distinct addresses confirmed. Carrier concentration and reinsurance review pending. Other regions await hail, freeze, quake and wildfire screens.',6,1,'The correction improves the map. Capacity still depends on the wider book, perils and protection.'))),
    spot('Owner’s office','ledger',30,34,8,[25,31,33,120,121,127,130,131],[
      source('Finance memo · Feb 2027','Meridian LP owes retained losses. Liquid funds $15M before debt service. No signed sponsor guarantee. Buyer wants a 2% wind deductible and the same $25M event cap.',6,4,'Compare the actual obligor’s resources with all retained amounts. Sponsorship alone supplies no contractual support.'),
      source('Rebuild audit · Mar 2027','Two $30M declarations may omit code work. Main electrical gear has a 20-week lead time. Submitted income limit assumes 90 days. Funding for upgrades requested.',6,0,'An omission could affect the deductible basis. Keep the exercise values fixed while you reconcile real quote inputs.')
    ],call(6,'Finance chief','Can the borrower fund concurrent repairs, deductibles and collateral after a sale?', 'The $15M is before a $4M collateral call. The sponsor has discussed support but the guarantee is unsigned.',
      source('Collateral schedule · Mar 2027','$4M due at renewal. At most $11M remains before debt service. Duties survive a sale. No alternate facility approved.',6,5,'The contractual cash call reduces available liquidity below the exercise’s retained amounts.'))),
    spot('Acquisitions desk','people',32,66,6,[54,55,108,122,123,124,129],[
      source('Closing register · Mar 2027','40 hotels three years ago. Then 35, 25 and finally Northline’s 20 joined. Seller guest nights and claims are missing for the last 20. Two pool audits are overdue.',4,6,'Past claims must follow actual control dates and guest nights. Recover seller histories for periods before transfer.'),
      source('Investor slide · Feb 2027','“Historic injuries per hotel have fallen.” Every prior year uses today’s 120 as the denominator. New purchases presumed automatically covered.',0,0,'The denominator triples the original count. A presentation cannot establish acquisition coverage.')
    ],call(7,'Acquisition lead','Which risks came with Northline and when did control transfer?', 'We took control on January 1. The seller retains some open losses. The coastal hotels need written acceptance and we have no signed handover yet.',
      source('Purchase appendix · Jan 2027','Seller retains scheduled open files. Prior policies still requested. Coastal acquisitions require specific written acceptance. Pool remediation sign-offs absent.',5,6,'The appendix checks continuity and defines the exception to automatic coverage.'))),
    spot('Shared fleet','van',20,84,4,[95,96,97,98,99,128],[
      source('Crash M7 · Mar 12 valuation','One shuttle crash. Three guest liability files at $1.2M, $900k and $600k. Driver injury $180k under workers’ comp. Van damage $70k. Affiliate lent the van.',0,6,'Frequency is one crash. Total tracked cost is $2.95M across distinct coverages, $2.7M of it passenger liability.'),
      source('Auto excess draft · §6','Passenger liability included for listed users only. $3M excess after $1M paid by scheduled auto per crash. Borrowing affiliate missing. No workers’ comp or vehicle repairs in this layer.',0,6,'Even sufficient limits cannot cure an omitted user. Confirm the schedule and exhaustion separately.')
    ],call(5,'Fleet manager','How many collisions were entered under M7?', 'Just the one shown on the register. The administrator split it across five files.',
      source('M7 count confirmation','One collision, three passengers, one worker and one vehicle file. No new user or policy information.',0,6,'The event count was already clear. A coverage schedule or mileage reconciliation would add more.'),true)),
    spot('Staff services','cart',52,48,5,[46,49,54,55,70,124],[
      source('Rating worksheet · 2027','Meridian’s 0.82 experience factor names only the original payroll companies. Treatment of purchases is pending. Agency housekeeping is billed to local subsidiaries.',0,6,'The official factor reflects specified employers and history. A change in ownership needs its own determination.'),
      source('Agency roster · Feb 2027','Local supervisors direct agency teams in three states. Seller payroll, injury files and endorsements are incomplete. Driver and room staff use different employers.',0,6,'The roster shows where to match payroll, state listings, reporting responsibilities and actual protection.')
    ],call(4,'Workforce director','Which employers and periods does the factor include?', 'Only the original companies. We submitted the transactions, but seller payroll and two agency policies are still missing.',
      source('Rating correspondence · Mar 2027','Receipt acknowledged. No revised determination. Match predecessor payroll and claims separately until reviewed.',0,6,'The acknowledgement establishes pending review. It does not apply the buyer’s factor to acquired entities.')))
  ],
  terms: {
    scope: decision('Catastrophe footprint','Set the scope of engineering work before using a common storm result for capacity.',0,[113,114,115,116,117,118,119,137],[
      choice('Use the supplied model','Treat shared map points as distinct sites and include surge in the wind recovery.',0,'Duplicate coordinates distort exposure. The draft excludes inundation and a wind-only run misses surge and downtime.'),
      choice('Reconcile all 120','Verify coordinates and value fields. Split surge from wind, stress other perils and select high-risk plus rotating inspections.',1,'All sites need core checks. Sample by exposure and rotation, including shared systems, regional hazards and missed attrition.'),
      choice('Use the corrected map','Adopt the engineer’s eight confirmed points. Refer capacity until flood, other sites and carrier accumulation are modeled.',1,'Version 3 corrects the two bad points. Keep the wider review open for the other perils and the carrier’s nearby risks.',0,'You relied on a corrected map without obtaining the engineer’s change log. Reconcile the coordinates or call the engineer.')
    ]),
    offer: decision('Storm terms & funding','Choose a proposal for the eight coastal locations. Provisional values stay fixed in the test. Check the actual obligor and recovery timeline.',1,[25,31,33,119,120,121,127,129,130,131,134],[
      choice('Approve the 2% request','Keep the $25M cap, assume the sponsor pays the rest and add acquisitions automatically.',0,'The payment still stops at $25M. The $23M owner share exceeds liquid funds, sponsor support is unsigned and acquisitions need review.'),
      choice('Refer a higher limit','Test 5% and $50M. Require carrier capacity, funding, revised rebuild and downtime evidence and approval of additions.',1,'Payment rises to $36M, leaving $12M. Test collateral and debt first. A larger line requires accumulation and reinsurance approval.'),
      choice('Hold the coastal line','Keep 5% and $25M provisional. Require funded retention, appraisal and recovery review, and written clearance for new sites.',1,'A $23M retained stress needs enforceable support. Check code costs, the 20-week delay and the carrier’s total capacity before release.')
    ]),
    guest: decision('Guest liability','The sponsor presents an improving injury rate and seeks automatic cover for the next acquisition.',2,[108,111,122,123,124,129],[
      choice('Follow ownership cohorts','Match guest nights to control dates and seller claims. Check runoff, pool sign-offs and approval for future additions.',1,'Historic counts belong to the hotels actually exposed. Resolve responsibility for old files and overdue controls before adding new sites.'),
      choice('Use today’s 120 throughout','Credit the falling rate and add sites on notice alone.',0,'Only 40 hotels were owned three years ago. Dividing by 120 dilutes frequency and a notice may fail the addition clause.'),
      choice('Separate the latest purchase','Refer Northline pending seller runs and pool audits. Rebuild prior groups on earned nights. Require pre-close clearance.',1,'A targeted hold preserves uncertainty around Northline. Verify prior coverage and who funds legacy claims.')
    ]),
    worker: decision('Workers’ comp','The experience factor adjusts for prior loss experience. Decide where to apply the buyer’s 0.82.',4,[46,49,54,55,70],[
      choice('Extend 0.82 to every entity','Use a single payroll basis and treat agency contracts as automatic protection.',0,'The worksheet omits new employers. Contracts alone cannot verify agency dates, states or actual employee coverage.'),
      choice('Keep rating units separate','Use 0.82 only as documented. Obtain ownership rulings, seller history, agency policies and supervision splits by state.',1,'A pending transaction may change treatment. Reconcile official rating separately from future work injury exposure.'),
      choice('Refer the acquired teams','Hold new units for rating and audit review. Trace agency payroll and employers liability limits before adding them.',1,'Targeting the unresolved entities protects the scope of the original worksheet. Check each state and excess schedule.')
    ]),
    auto: decision('Commercial auto','Set the event count and projected cost basis for the M7 shuttle incident.',3,[95,96,97,98],[
      choice('Count five crashes','Use the five coverage files as the frequency measure. Divide by today’s vehicle count.',0,'One collision created five files. Use one crash and earned exposure such as miles in the same period.'),
      choice('Count one $1.2M crash','Use only the largest guest estimate to avoid double counting. Accept the shared fleet as listed.',0,'This discards $1.75M across other guests, the driver and van. Borrower status is also unresolved.'),
      choice('Link all five files','One crash, $2.7M guest liability, $180k worker and $70k vehicle. Match mileage, title, users and physical damage terms.',1,'One event preserves $2.95M across lines. Develop the passenger losses separately and check the affiliate in each form.')
    ]),
    excess: decision('Excess insurance','Stress M7 against the proposed renewal wording. Assume no other erosion. Resolve who was driving before promising protection.',3,[70,97,99,128,130],[
      choice('Pay $1.95M above primary','Combine all five amounts and apply the layer now.',0,'Worker and vehicle amounts are outside this liability layer. The borrowing affiliate is also absent.'),
      choice('Hold for a listed user','Require aligned affiliate endorsements. If primary pays $1M for that crash, model $1.7M excess on passenger costs alone.',1,'After correction, $2.7M less one $1M primary payment leaves $1.7M. The present draft supplies no such assurance.'),
      choice('Decline the shared use as filed','Exclude it from this proposal. Reopen for matching users, passenger terms and proof of $1M primary exhaustion.',1,'An omitted borrower is a material gap. With the right user and terms, the single passenger balance could fit in the layer.')
    ])
  }
}
];
if (typeof module !== 'undefined') module.exports = CASES;
