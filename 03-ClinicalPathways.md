# Clinical Pathways: Where Processes Come From

<div class="alert alert-danger" role="alert">
Draft chapter. This is currently being elaborated and subject to change.
</div>

*This chapter is written for business analysts, and for anyone who turns clinical guidance
into requirements for systems.*

Before a railway writes its working timetable, someone decides which journeys passengers need
to make: from where, to where, how often, and how quickly. The timetable, the signalling and the
rolling stock all follow from that. Nobody builds a line and then waits to see who wants to
travel on it.

In healthcare, the journeys are **clinical pathways**: the agreed route a patient takes through
care, with its steps, decisions and target timings. A pathway is the source material for
everything that follows in this handbook. A business analyst reads it and produces the usual
analysis outputs, including the BPMN process models in
[Chapter 5: Process Models](05-ProcessModels.md). The technical patterns in Parts 2 and 3 then
implement those models.

## Where pathways come from

In England, pathways come largely from two places:

- **[NICE guidelines](https://www.nice.org.uk/guidance)**: what should be done, for whom and
  when. For example, [NICE DG27](https://www.nice.org.uk/guidance/dg27) recommends molecular
  testing for Lynch syndrome in people with colorectal cancer.
- **[Getting It Right First Time (GIRFT)](https://gettingitrightfirsttime.co.uk/)**: how services
  should be organised. For example, the
  [Best Practice Timed Diagnostic Cancer Pathways](https://gettingitrightfirsttime.co.uk/wp-content/uploads/2024/03/BestPracticeTimedDiagnosticCancerPathwayssummary-guide-March-24-V3.pdf)
  set out the steps from referral to diagnosis, and when each should happen.

- **National screening programmes**: who is invited, how often, and what happens after the
  test. The [UK National Screening Committee](https://www.gov.uk/government/organisations/uk-national-screening-committee)
  recommends programmes, and NHS England runs them to published pathway requirements. For
  example, the NHS offers bowel cancer screening every 2 years to people aged 50 to 74
  ([bowel cancer screening pathway requirements](https://www.gov.uk/government/publications/bowel-cancer-screening-pathway-requirements-specification/bowel-cancer-screening-pathway-requirements-specification)).

Regions, networks and Trusts then adapt these into local pathways, naming the services and
organisations that carry out each step.

## Reading a pathway as a business analyst

A pathway is written in clinical language: steps, decisions, timings. A process model turns it
into **actors, tasks and hand-offs**: who places the order, who accepts it, who does the work,
who receives the report, and who acts on it. That translation is the work of clinicians and
business analysts. In our experience it is a weak point of digital implementations: the pathway
sits in a guideline, the systems are procured and integrated, and the step between them is
rarely modelled.

Each part of a pathway points to a typical analysis output:

| In the pathway | Ask | Typical output | Covered in |
|---|---|---|---|
| Steps, in order | What happens, and what triggers each step? | Current and future process narrative; **BPMN** process diagrams | [Chapter 5](05-ProcessModels.md) |
| Roles and services | Who does each step, and in which organisation? | Swimlanes per organisation or role; actor and transaction diagrams | [Chapter 5](05-ProcessModels.md#a-process-model-mapped-to-ihe-ltw) |
| Hand-offs between organisations | Where does work or information pass to someone else? | The exchanges between systems: orders, reports, notifications | [Chapter 6](06-ImplementationPatterns.md) |
| Decisions and rules | Which criteria choose the next step? | **DMN** decision tables, such as reflex testing rules | [Chapter 5: reflex orders](05-ProcessModels.md#orders-the-laboratory-raises-reflex-orders) |
| Target timings | How quickly must each step happen, and who is told when it doesn't? | Task and state models; event notifications and alerts | [Chapter 8](08-EventNotifications.md), [Chapter 9](09-DirectoryServicesAndRouting.md#subscriptions-the-receiver-decides) |
| Information needed at each step | What must the next person know to act? | Information requirements, then a data model | [Chapter 7](07-CoreDataModel.md) |
| Outcomes | How do we know the pathway worked? | Use case narratives and user stories, with testable statements | [Chapter 4](04-CancerPathwaysAndStandards.md#process-modelling-in-parallel-with-the-information-path) |
{:.grid}

[Chapter 4](04-CancerPathwaysAndStandards.md#process-modelling-in-parallel-with-the-information-path)
lists these business analysis products in full, with cancer care examples.

### An example: from NICE DG27 to a reflex order

NICE DG27 says that people with colorectal cancer should be tested for Lynch syndrome. Read as a
business analyst:

- **The step:** a test on the tumour, after the pathology result.
- **The decision:** if the tumour test suggests Lynch syndrome, refer onwards for genomic
  testing.
- **The hand-off:** from pathology to the genomic laboratory, and to clinical genetics.
- **The process pattern:** the pathology laboratory raises a new order itself, a **reflex
  order**, which [Chapter 5](05-ProcessModels.md#orders-the-laboratory-raises-reflex-orders)
  models. The rule that triggers it is a DMN decision.

[Chapter 4](04-CancerPathwaysAndStandards.md#part-1-where-diagnostic-testing-fits-in-a-cancer-pathway)
follows the colorectal cancer pathway in more detail, using the GIRFT timed pathway.
It also puts the rest of the handbook in context: the wider pathway that each
test order and report is part of.

### A second example: FIT, one test in two pathways

The faecal immunochemical test (FIT) measures blood in a stool sample. The same test sits in
**two different pathways**, and each pathway gives a different
process and different data. It shows why a business analyst starts from the pathway, not from
the test.

```mermaid
flowchart LR
    subgraph SCR["Screening pathway<br/>UK NSC and NHS bowel cancer screening programme"]
        direction TB
        I["Programme invites<br/>people aged 50 to 74"] --> K["Home FIT kit<br/>tested by the<br/>programme hub"]
        K --> O["Programme outcome<br/>threshold set by<br/>the programme"]
        O -. "for information" .-> G1["GP"]
        O -- "further tests needed" --> C["Screening centre<br/>SSP clinic and<br/>colonoscopy"]
    end
    subgraph SYM["Symptomatic pathway<br/>NICE NG12 and GIRFT timed colorectal pathway"]
        direction TB
        P["Patient with symptoms<br/>sees the GP"] --> R["GP orders FIT<br/>through order comms"]
        R --> V["Laboratory result<br/>µg Hb/g"]
        V -- "at least 10 µg Hb/g" --> U["Urgent suspected<br/>cancer referral,<br/>FIT on the referral"]
        V -- "below 10" --> N["Safety netting<br/>in primary care"]
    end
    C --> H["Histopathology<br/>Cancer Pathology Report"]
    U --> H
```

Read as a business analyst:

| | Screening FIT | Symptomatic FIT |
|---|---|---|
| **Pathway source** | UK NSC; NHS bowel cancer screening programme pathway requirements | [NICE NG12](https://www.nice.org.uk/guidance/ng12/chapter/Recommendations-organised-by-site-of-cancer#colorectal-cancer) 1.3.1 to 1.3.4, adapted from NICE HealthTech guidance HTG690 (formerly DG56); GIRFT and NHS England timed colorectal pathway |
| **Who orders** | The programme, by invitation. No clinician places an order. | The GP, as a normal pathology order |
| **The decision** | The programme's threshold turns the value into a category: "no further tests needed" or "further tests needed". The threshold is changing, from 120 to 80 µg Hb/g. | NICE NG12: refer on a suspected cancer pathway if the result is at least 10 µg Hb/g; safety net if below 10 or the sample is not returned |
| **Who receives the result** | The GP, for information only. The programme, not the GP, acts on it. | The GP, who acts on it |
| **The hand-off** | Programme hub refers to a screening centre (SSP clinic, then colonoscopy) | GP refers to the lower GI urgent cancer pathway, with the FIT and full blood count results on the referral form |
| **The data** | A coded programme outcome | A quantitative laboratory result with units |
| **Target timings** | Programme standards | 28-day Faster Diagnosis Standard: FIT on day 0, triage, straight to test |
{:.grid}

Each difference becomes a requirement:

- **Who orders** decides the process pattern. A screening FIT has no order comms and no
  requester in the Trust: the programme's own system (BCSS) manages it. A symptomatic FIT is an
  ordinary order and report, as in [Chapter 5](05-ProcessModels.md).
- **The decision** decides the data. A screening result that says only "abnormal" means "at or
  above this programme's threshold at the time". Once the threshold changes, older results can
  no longer be compared. A value with units and a reference range can be reinterpreted later.
- **Who receives the result** decides what the receiver must do. A GP told "for information" has
  no task to close; a GP receiving a symptomatic result has a decision to make and a referral to
  send.
- **The hand-off** decides the content. The timed pathway asks for a minimum dataset on the
  urgent referral, including the FIT result, so that triage can send the patient straight to
  test. The screening centre's request to histopathology must say that the specimen comes from
  screening endoscopy, so that an accredited pathologist reports it.
- NICE says FIT should be offered to a symptomatic patient even after a negative screening FIT.
  The two results must not be confused.

Both pathways meet at histopathology, and from there follow the colorectal cancer pathway in
[Chapter 4](04-CancerPathwaysAndStandards.md#part-1-where-diagnostic-testing-fits-in-a-cancer-pathway),
including the Lynch syndrome reflex order from the DG27 example above.

**Where this ends up.** The [Screening](https://kevinmayfield.github.io/CancerPathway/en/Screening.html) page of the Cancer Pathway Interoperability proof of
concept follows the screening pathway through to its exchanges:

| Pathway point | On the Screening page |
|---|---|
| The programme orders, the GP is told | The result to the GP as EDIFACT NHS004 over MESH |
| The decision is a programme category | [FIT Result](https://kevinmayfield.github.io/CancerPathway/en/Screening.html#fit-result): programme outcome codes, and the measurement lost on the way |
| Screening and symptomatic FIT | [Screening FIT and symptomatic FIT](https://kevinmayfield.github.io/CancerPathway/en/Screening.html#screening-fit-and-symptomatic-fit) |
| The hand-off to the screening centre and histopathology | [Who Orders the Histopathology?](https://kevinmayfield.github.io/CancerPathway/en/Screening.html#who-orders-the-histopathology) |
| Where the pathways meet | [Where Screening Meets the Cancer Pathology Report](https://kevinmayfield.github.io/CancerPathway/en/Screening.html#where-screening-meets-the-cancer-pathology-report) |
{:.grid}

None of these exchanges makes sense on its own. Each exists because a step in one of the two
pathways hands work or information to someone else.

## Pathways first, data exchanges second

A rule of thumb: **software engineering supports pathways.** Each exchange between systems
exists because a step in a pathway hands work or information to someone else. An exchange
designed without a pathway behind it, "send the data and someone will use it", is often an
anti-pattern: the data arrives with no process to act on it, no one responsible for it, and no
loop to close (see [Chapter 5: The closed loop](05-ProcessModels.md#the-closed-loop)).

## From pathway to technical patterns

The delivery approach this handbook follows is, in effect, the **IHE methodology**: analysis
first (use cases, actors and process flows, as in IHE Volume 1), then the transactions and
content that implement them (Volumes 2 and 3). That is closer to waterfall than to agile. In our
view, agile delivery across the whole NHS would be difficult: a pathway crosses many
organisations, each with its own suppliers, procurement and timelines, and the agreement between
them has to come before the build.

```mermaid
flowchart LR
    P["Clinical pathway<br/>NICE, GIRFT<br/>Chapter 3<br/><i>why</i>"] --> M["Process model<br/>BPMN, DMN<br/>Chapter 5<br/><i>what</i>"]
    M --> T["Technical patterns<br/>Parts 2 and 3<br/><i>how</i>"]
```

[Chapter 4: A standards delivery chain](04-CancerPathwaysAndStandards.md#part-2-a-standards-delivery-chain-for-cancer-care)
shows the whole chain for cancer care, with who leads each link.

## Summary

- A clinical pathway is the source material: the steps, decisions and target timings of care,
  largely from NICE guidelines, GIRFT and the national screening programmes, adapted locally.
- The same test can sit in different pathways. FIT in screening and FIT for symptoms differ in
  who orders, who decides, who receives the result and what data is sent.
- Business analysts turn it into actors, tasks and hand-offs, with the usual outputs: process
  narratives, BPMN, DMN, actor diagrams and user stories.
- Software engineering supports pathways. A data exchange with no pathway behind it is often an
  anti-pattern.
- Delivery follows the IHE methodology: pathway, then process model, then the technical
  patterns in Parts 2 and 3.

## Further reading

- [Chapter 5: Process Models](05-ProcessModels.md): the BPMN models a business analyst produces
- [Chapter 4: Cancer Pathways and a Standards Delivery Chain](04-CancerPathwaysAndStandards.md)
- [Screening](https://kevinmayfield.github.io/CancerPathway/en/Screening.html): the bowel cancer screening exchanges, in the Cancer Pathway
  Interoperability proof of concept

## References

1. [NICE guidance](https://www.nice.org.uk/guidance)
2. [NICE DG27 Molecular testing strategies for Lynch syndrome in people with colorectal cancer](https://www.nice.org.uk/guidance/dg27)
3. [Getting It Right First Time (GIRFT)](https://gettingitrightfirsttime.co.uk/)
4. [GIRFT Best Practice Timed Diagnostic Cancer Pathways](https://gettingitrightfirsttime.co.uk/wp-content/uploads/2024/03/BestPracticeTimedDiagnosticCancerPathwayssummary-guide-March-24-V3.pdf)
5. [NICE NG12 Suspected cancer: recognition and referral, recommendations 1.3.1 to 1.3.4](https://www.nice.org.uk/guidance/ng12/chapter/Recommendations-organised-by-site-of-cancer#colorectal-cancer)
6. [NICE HTG690 (formerly DG56) Quantitative faecal immunochemical testing to guide colorectal cancer pathway referral in primary care](https://www.nice.org.uk/guidance/htg690), published 24 August 2023
7. [NHS England: Implementing a timed colorectal cancer diagnostic pathway](https://www.england.nhs.uk/wp-content/uploads/2018/04/B2119-implementing-timed-colorectal-cancer-diagnostic-pathway-2.pdf), version 3.2, April 2023
8. [UK National Screening Committee](https://www.gov.uk/government/organisations/uk-national-screening-committee)
9. [Bowel cancer screening: pathway requirements specification](https://www.gov.uk/government/publications/bowel-cancer-screening-pathway-requirements-specification/bowel-cancer-screening-pathway-requirements-specification), GOV.UK
10. [More sensitive bowel cancer screening test implemented in line with UK NSC recommendation](https://nationalscreening.blog.gov.uk/2026/01/26/more-sensitive-bowel-cancer-screening-test-implemented-in-line-with-uk-nsc-recommendation), UK NSC blog, January 2026
