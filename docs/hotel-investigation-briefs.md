# Alder Quay Hotels · Investigation replay

**Admitted retail · Fictional account · Version 0.1.0**

The five files below show how the same investigation changes with different evidence. A reviewer supplied the observation labels and comparison scope. The installed engine generated the results. These results describe questions for underwriting review. They do not determine a price or an underwriting disposition.

## Who drives the airport shuttle?

The vehicle schedule and advertisement are compatible. A single operational question serves all four casualty lines.

**Next question for the front desk and transport dispatcher**

> Who actually provides scheduled and overflow trips when the usual operator is unavailable?

### Shuttle · Open question

The vehicle schedule describes ownership. An advertised service can be outsourced.

- **D1 · p. 1** “The hotel owns no vehicles.”
- **D2 · p. 1** “Complimentary airport transfers are available on request.”

| Check | Line | Follow-up |
| --- | --- | --- |
| H074 | Commercial auto | Identify the actual operator and vehicle owner, including relief trips. |
| H062 | Workers’ compensation | Check whether employees drive or ride together in the course of work. |
| H045 | General liability | Check which party performs the service and what duties the hotel retains. |
| H128 | Excess | Trace the relevant operator and underlying coverage into the requested excess layer. |
| H084 | Commercial auto | Check the vendor agreement, substitutes and actual trip assignments. |

[Source snapshot](../examples/investigations/hotel-casualty.json) · 17 other starting checks remain untouched.

## A staff trip changes the investigation

The operator statements now conflict. The dispatch record also brings driver authorization and payroll duties into scope.

**Next question for the front desk and transport dispatcher**

> Who drove the exception trip, whose vehicle was used and which other trips involved staff?

### Shuttle · Discrepancy for review

A vendor-only account conflicts with a staff trip in the same scope. Vehicle ownership remains a separate question.

- **D1 · p. 1** “The hotel owns no vehicles.”
- **D2 · p. 1** “Complimentary airport transfers are available on request.”
- **D3 · p. 1** “Our vendor drove every airport trip in November.”
- **D4 · p. 1** “On November 18 a hotel employee drove overflow airport trip 181.”

| Check | Line | Follow-up |
| --- | --- | --- |
| H074 | Commercial auto | Identify the actual operator and vehicle owner, including relief trips. |
| H062 | Workers’ compensation | Check whether employees drive or ride together in the course of work. |
| H045 | General liability | Check which party performs the service and what duties the hotel retains. |
| H128 | Excess | Trace the relevant operator and underlying coverage into the requested excess layer. |
| H084 | Commercial auto | Check the vendor agreement, substitutes and actual trip assignments. |
| H051 | Workers’ compensation | Reconcile actual driving duties to the payroll records. |
| H089 | Commercial auto | Check driver authorization for the trip. |

[Source snapshot](../examples/investigations/hotel-overflow.json) · 17 other starting checks remain untouched.

## A different answer from the vendor records

This alternative file has a vendor contract and dispatch register in place of the disputed staff trip. Stop asking who drove the sampled trips. The linked coverage checks remain with their reviewers.

### Shuttle · Corroborated

The contract and trip register support vendor operation for the reviewed trips only. Employee errands, retained duties and insurance terms remain separate checks.

- **D1 · p. 1** “The hotel owns no vehicles.”
- **D2 · p. 1** “Complimentary airport transfers are available on request.”
- **D3 · p. 1** “Seaport Transfer provides scheduled and overflow airport trips.”
- **D4 · p. 1** “Every November dispatch, including overflow, lists Seaport Transfer as the driver provider.”

| Check | Line | Follow-up |
| --- | --- | --- |
| H074 | Commercial auto | Identify the actual operator and vehicle owner, including relief trips. |
| H062 | Workers’ compensation | Check whether employees drive or ride together in the course of work. |
| H045 | General liability | Check which party performs the service and what duties the hotel retains. |
| H128 | Excess | Trace the relevant operator and underlying coverage into the requested excess layer. |
| H084 | Commercial auto | Check the vendor agreement, substitutes and actual trip assignments. |

[Source snapshot](../examples/investigations/hotel-vendor.json) · 17 other starting checks remain untouched.

## Why is this property account moving?

The producer reports an exit. The invoice addresses one wing only. Neither record proves a deterioration in the building.

**Next question for the retail producer**

> What did the incumbent put in writing and what terms remain available?

### Placement · Open question

The producer reports an exit. The incumbent's actual position and reason remain unknown.

- **D1 · p. 1** “The incumbent is getting off the account.”

| Check | Line | Follow-up |
| --- | --- | --- |
| H009 | Account | Establish the incumbent position on the requested terms. |

### Roof · Open question

One wing's invoice cannot establish the condition of the other sections.

- **D2 · p. 1** “All roof sections were replaced this year.”
- **D3 · p. 1** “West wing membrane and flashing replaced in September.”

**Follow up with the chief engineer**

Which sections were replaced, and what dated survey or closeout supports the remainder?

| Check | Line | Follow-up |
| --- | --- | --- |
| H014 | Property | Match the stated roof age and work to each roof section. |

### Water · Open question

Repeated water events warrant a separate review of cause and repair effectiveness.

- **D4 · p. 1** “Three separate water entry reports in the east wing this month.”

**Follow up with the engineering and claims leads**

Which incidents share a cause, and what repair and follow-up records cover those locations?

| Check | Line | Follow-up |
| --- | --- | --- |
| H023 | Property | Reconcile incidents to claims and work orders. |
| H024 | Property | Check the response and recurrence after remediation. |

[Source snapshot](../examples/investigations/hotel-property.json) · 9 other starting checks remain untouched.

## The survey and withdrawal notice arrive

The territorial notice explains the placement. The survey independently challenges the roof schedule. The water question remains open.

**Next question for the chief engineer**

> Which sections remain original? Provide the dated roof plan and closeout by section.

### Roof · Discrepancy for review

Descriptions of the same roof differ. Verify which work was complete by the review date.

- **D2 · p. 1** “All roof sections were replaced this year.”
- **D3 · p. 1** “West wing membrane and flashing replaced in September.”
- **D5 · p. 1** “The east wing retains its original membrane. Only the west wing was replaced.”

| Check | Line | Follow-up |
| --- | --- | --- |
| H014 | Property | Match the stated roof age and work to each roof section. |

### Water · Open question

Repeated water events warrant a separate review of cause and repair effectiveness.

- **D4 · p. 1** “Three separate water entry reports in the east wing this month.”

**Follow up with the engineering and claims leads**

Which incidents share a cause, and what repair and follow-up records cover those locations?

| Check | Line | Follow-up |
| --- | --- | --- |
| H023 | Property | Reconcile incidents to claims and work orders. |
| H024 | Property | Check the response and recurrence after remediation. |

### Placement · Documented

A matching withdrawal notice establishes the replacement need. It establishes no change in the insured's operations.

- **D1 · p. 1** “The incumbent is getting off the account.”
- **D6 · p. 1** “This policy will not renew because the carrier is leaving this territory.”

| Check | Line | Follow-up |
| --- | --- | --- |
| H009 | Account | Establish the incumbent position on the requested terms. |

[Source snapshot](../examples/investigations/hotel-survey.json) · 9 other starting checks remain untouched.
