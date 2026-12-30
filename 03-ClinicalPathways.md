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
  largely from NICE guidelines and GIRFT, adapted locally.
- Business analysts turn it into actors, tasks and hand-offs, with the usual outputs: process
  narratives, BPMN, DMN, actor diagrams and user stories.
- Software engineering supports pathways. A data exchange with no pathway behind it is often an
  anti-pattern.
- Delivery follows the IHE methodology: pathway, then process model, then the technical
  patterns in Parts 2 and 3.

## Further reading

- [Chapter 5: Process Models](05-ProcessModels.md): the BPMN models a business analyst produces
- [Chapter 4: Cancer Pathways and a Standards Delivery Chain](04-CancerPathwaysAndStandards.md)

## References

1. [NICE guidance](https://www.nice.org.uk/guidance)
2. [NICE DG27 Molecular testing strategies for Lynch syndrome in people with colorectal cancer](https://www.nice.org.uk/guidance/dg27)
3. [Getting It Right First Time (GIRFT)](https://gettingitrightfirsttime.co.uk/)
4. [GIRFT Best Practice Timed Diagnostic Cancer Pathways](https://gettingitrightfirsttime.co.uk/wp-content/uploads/2024/03/BestPracticeTimedDiagnosticCancerPathwayssummary-guide-March-24-V3.pdf)
