# Specialty underwriting intelligence · Phase 1

[Open the offline field guide](Specialty-Guide.html) · [Filter the Excel workbook](outputs/phase1/Specialty-Underwriting.xlsx) · [Read the structured catalog](knowledge.json)

This U.S. research edition expands six specialties and preserves the original [hotel workbook](../../research/Hotel-Underwriting-Guide-WC-and-Auto.xlsx) in its own format. Open the HTML file locally in a browser. The guide runs offline. Only the external references require a connection.

## Try a file review

Select **Restaurants & catering**, **Small business**, **Interview cases** and **Commercial auto**. The shift manager says an outside platform handles deliveries. Under **RS-A01**, trace one replacement order. If it appears in the platform log, record the match and the period tested. A mileage reimbursement to a manager for that same order would call for verification of the driver, vehicle owner and actual use. Check **RS-W03** for the related payroll and duty questions.

Now change the revenue band. Middle market asks about shifts and employee trips. Large account asks how fulfillment models and contract exclusions vary across markets. The same question leads to different work.

| Operation | Example to look up | What could change the assessment |
| --- | --- | --- |
| Restaurants & catering | RS-A01 · Staff delivery | An employee handles overflow outside the platform. |
| Habitational | HA-P02 · Water spread | Pipe replacement invoices cover risers only. |
| Construction | CN-W04 · Workers’ compensation | Timecards show work before project insurance enrollment. |
| Manufacturing | MF-P03 · Business interruption | The backup plant depends on the same tool. |
| Commercial real estate | RE-G01 · Landlord duties | Lease responsibilities and actual maintenance practice differ. |
| Transportation & logistics | TR-A02 · Commercial auto | A change in reported miles includes subcontractor operations. |

## Choose the scope

1. Identify which entities own, operate, employ and contract. Select a principal operation and add other activities when relevant. Review shared evidence once, preserving differences by entity and location.
2. Choose a revenue band for the same entities and annual period. Small means below $10 million, middle means $10 million through $1 billion inclusive, and large means above $1 billion. If revenue is unconfirmed, keep it unclassified.
3. Apply portfolio review above 100 locations at any revenue. That applies the large review across lines. Large casualty review can be selected independently at any revenue for general liability, workers’ compensation, commercial auto and excess. It leaves property at its existing depth. These are project conventions. The revenue designation stays visible.
4. Start with the requested line. **Start here** is a suggested order for the first review. **All checks** adds conditional questions. Select the ones relevant to actual exposures. Use **Interview cases** to compare a finding that narrows the investigation with one that expands it.
5. Record what each document establishes, who supplied it, the date and scope, any contradiction, and the owner of the next action. Print a check or export the selected view for the file. The guide does not store account data or determine a disposition.

## What the counts mean

Each new specialty has 85 common checks and 52 specific to the operation. The resulting 137 cover 10 account questions, 36 property, 21 general liability, 27 workers’ compensation, 27 commercial auto and 16 excess. The initial view offers 29 across all lines before any large-program additions. These are candidates for investigation. They do not represent 137 document requests.

Across the six specialties the library has **411 unique checks**. That counts shared checks once, six sets of 52 and 14 complex-program checks. Of those 14, 11 apply to casualty and three to property. Each specialty has five hypothetical interview cases. The source directory has 67 entries, including 65 web links and two instructions for handling file-only evidence and online reviews.

The hotel reference adds the original 137 decisions, 27 interviews and 65 reference entries separately in the guide. The hotel and specialty directories can point to the same sources. Use **Shared** plus an industry tab in Excel. For larger or more complex risks, add the applicable **Large programs** rows.

## Evidence and limits

Begin with the submission and identify an independent check. Match the correct entity, address, period and activity. For example, compare the insured’s records with [OSHA inspection history](https://www.osha.gov/ords/imis/establishment.html) or the applicable [FMCSA carrier snapshot](https://safer.fmcsa.dot.gov/Companysnapshot.aspx). A blank search leaves the question open. An image or online complaint is a lead to verify. Avoid counting the same public record twice when a vendor republishes it.

The source directory includes optional commercial sources such as [Cotality commercial valuation](https://www.cotality.com/products/underwriting-commercial-valuation). Product descriptions identify possible research options. No subscription, live data feed or access to a specific insured’s records is implied. Use authorized data only and check current state requirements, policy forms and carrier guidance.

The interview examples are fictional. A carrier reviewer should test the suggested priorities against representative files and record any missing exposure, unnecessary request or inappropriate escalation before deployment. Pricing, coverage interpretation, appetite, referrals and binding remain with authorized reviewers. This edition leaves [the earlier Workbench assessment](../Workbench-review.md), draft skills and live agent unchanged.

## Maintain the edition

The [compiler](compile.py) reads the original [catalog](../catalog.json) and [hotel index](../../curriculum/underwriting.json) alongside [shared questions](core.psv), [expanded earlier checks](extensions.psv), [industry questions](industries.psv), [interview cases](cases.psv), [source entries](sources.psv) and [guide template](guide.template.html). Run `python3 -B compile.py` from this directory to check structure and rebuild the JSON and HTML. The workbook is a separate snapshot of this edition.

The JSON keeps the hotel records under `hotel_reference`. The six other specialties share `criteria`, `patterns` and `sources`. Stable IDs join the industry tabs, interviews and guide. Complex-only checks carry a large review action. Review scope and source availability are separate from the evidence an underwriter has actually verified.
