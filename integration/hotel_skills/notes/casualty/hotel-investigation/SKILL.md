---
name: hotel-investigation
description: Open during hotel casualty investigation when placement history, guest transport, vendor duties or employee driving require reconciliation across the requested lines.
---

# Hotel casualty evidence

Use `get_standing` and the casualty lines assigned to this run. Identify the owner, manager, employer and service provider from `get_facts` and the pages available through `list_documents` and `read_page`. Match entity, site, dates and actual activity. The H codes identify investigation topics.

## Placement history · H009

Compare the retail agent's request by line or layer with expiring schedules and the incumbent's dated response. Separate the client's instructions from a reported reason for marketing. A smaller participation can leave a viable offer. A change of carrier or retention can change which claims appear. Compare loss periods and reporting scope before interpreting a break in `get_losses`. Leave the reason unknown when the file does not establish it.

## Follow one airport trip

An advertised shuttle and an empty owned vehicle schedule can both be accurate. Establish who handled scheduled trips and who covered overflow. Compare service agreements, dispatch entries and invoices for the same trip. A vendor agreement can describe the usual arrangement while leaving an exception unaddressed. If the signed supplement explicitly assigns every ride in the period to the vendor, a dispatch entry assigning one to hotel staff can support a difference after checking for a cancellation or substitution.

Use only the relevant branches below. Cross-reference a record from another line only to explain an assigned line.

- **Commercial auto · H074, H084.** Match the operator and vehicle to ownership, lease, rental or reimbursement records. Distinguish the contracted provider from the actual substitute. A staff driver alone does not establish vehicle ownership.
- **Workers’ compensation · H062.** Match driving duties, shift assignments and payroll entity. Distinguish employees driving guests from employees travelling together. An operator's name alone leaves employment unresolved.
- **General liability · H045.** Compare the executed agreement and insurance obligations to the named parties, services and dates in the available policy records. A certificate alone leaves the transfer of responsibility unresolved.
- **Excess · H128.** Match underlying policies, participating entities, retentions, attachment terms and transport restrictions to the actual operations for the period. Leave the coverage determination to a person.

## Decide what deserves another record

Screen the available submission across all assigned lines. Treat an outside reference as a lead until its identity, activity and dates are verified. If a material question survives the available checks, give the underwriter one proposed question for the relevant parties. Never send a request.

For a verified staff exception, compare driver authorization (H089), actual job duties (H051), employee mileage including unreimbursed use (H085), rental days and costs (H086), and any related valet procedures (H087) within the assigned lines. Ask for an explanation. Broaden review only when a recurring exception, inadequate explanation or common reporting weakness connects the records.

When dispatches support the vendor, close the operator question for those trips. Verify common practice before extending to other hotels. Prioritize peak loads, varying procedures and weak controls in any additional sample. Treat an unexplained exit by an established writer of this line as a reason for prompt verification. Keep line-specific exposure evidence separate.

## Recording

Read `recording-findings` before `record_finding`. Check `get_conflicts` before recording a disagreement. Cite a supported difference once, using exact words and page numbers from this run or the supplied fact references. A forwarded copy adds no independent support. Keep personal details out of the finding. A missing document alone cannot support a discrepancy. Leave unsupported inferences unresolved.
