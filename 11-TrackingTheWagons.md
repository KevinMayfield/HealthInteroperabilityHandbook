# Specimen Tracking with GS1: Tracking the Wagons

<div class="alert alert-danger" role="alert">
Draft chapter. This is for information and analysis purposes only and is not in active development.
</div>

Messages aren't the only thing moving. Genomic and pathology testing depend on
physical specimens travelling between hospitals, hubs and labs, and knowing
where a specimen is matters as much as the order that goes with it.

The railways had the same problem. A wagon owned by one company could end up
on another company's line, and someone had to know where it was. The Railway
Clearing House employed **number takers** who stood at junctions across the
country, recording the number of every wagon that passed. That record went
back to London, so the companies could settle up.

For specimens, the number takers are barcode scans, and the record they keep
is a trail of tracking events.

> **Railway analogy:** [Chapter 1: Tracking the wagons](01-DiagnosticRailNetwork.md#tracking-the-wagons)

## Two different jobs

The order and the specimen travel separately. The order goes as a message,
in seconds. The specimen goes by courier, in a box, over hours or days. Both
have to arrive, and they have to be matched up at the other end.

| | The order (the timetable) | The specimen (the wagon) |
|---|---|---|
| **What moves** | A message: HL7 v2 or FHIR | A tube, a block, slides or a DNA extract, in a box |
| **How it's tracked** | Message acknowledgements and [event notifications](09-EventNotifications.md) | A barcode scan at each handover |
| **Standard** | HL7 v2, FHIR, IHE LTW | GS1 identifiers and EPCIS events |
| **What links them** | The specimen identifier, carried in the order | The same identifier, on the barcode |

Tracking doesn't replace the messages. It runs alongside them: the train
timetable and the wagon tracking are different jobs, joined by the number on
the wagon.

## Use what logistics already uses

We don't need to invent a tracking system, or even stay within health
standards. Logistics already has one: **GS1**, the organisation behind the
barcodes used across retail and supply chains.

The NHS already uses GS1 through its **Scan4Safety** programme, to identify
patients, products and places, including **Global Location Numbers (GLNs)**
for sites and departments. A Scan4Safety case study describes Leeds Teaching
Hospitals using barcode scanning to track tissue samples from collection to
laboratory analysis, so they stop getting lost.

The same approach can follow a specimen from hospital to hub to lab:

- **A barcode on each specimen and each shipment.** Each specimen carrier
  (tube, slide, block) carries its own identifier: GS1 UK's pathology guidance
  recommends a **GIAI**. The box it
  travels in has its own, a GS1 **SSCC**, so a whole box can be scanned in one
  go.
- **A standard identifier for each location.** A GLN for each hospital
  department, courier hand-off point, hub and laboratory, so every scan says
  *where* it happened in a way every organisation understands.
- **A scan at every handover.** Collected, packed, dispatched, received at the
  hub, received at the lab. Each scan is a number taker at a junction.

GS1 UK's guidance on
[the management of pathology using GS1 standards](https://www.gs1uk.org/sites/default/files/The_Management_of_Pathology_using_GS1_Standards.pdf)
follows a specimen through nine steps, from the sample being taken to the
clinician being alerted to the result. Redrawn as a line, with the GS1 key
scanned at each handover:

![From sample to result: the specimen journey with a GS1 scan at each handover: sample taken (GSRN), order raised, labelled (GIAI), picked up (SSCC), dropped off (SSCC and GLN), into the lab workflow (GIAI), results recorded (GIAI), posted to the record, clinician alerted](images/specimen_journey_gs1.svg)

*The journey follows GS1 UK, The Management of Pathology using GS1 Standards (page 12). The drawing, and the GS1 key at each step, are ours; the keys are described below.*

The first seven steps are the wagon's journey, and each scan is a tracking
event. The last two are the result travelling back: the barcode or
reference number is what lets the result be posted to the right patient's
record, and the clinician be told.

### Which GS1 identifier for which wagon

GS1 identifies people, places and things with a small set of standard keys,
each with its own Application Identifier (AI) inside the barcode. The
[NW Genomics Implementation Guide](https://nw-gmsa.github.io/en/SpecimenTransportationAndManagement.html#barcoding-gs1-uk-healthcare)
maps each of our key identifiers to a GS1 key, following GS1 UK's guidance on
[the management of pathology using GS1 standards](https://www.gs1uk.org/sites/default/files/The_Management_of_Pathology_using_GS1_Standards.pdf):

| Our identifier | GS1 key | In the IG |
|---|---|---|
| **Specimen number** | **GIAI**, Global Individual Asset Identifier, AI (8004): one per specimen carrier (tube, slide and so on); the IG adds that it is assigned when the specimen is taken or the carrier is made, and kept unchanged | Recommended; no identifier profile yet |
| **Shipment tracking number** | **SSCC**, Serial Shipping Container Code, AI (00): the shipping package | [GS1 SSCC](https://nw-gmsa.github.io/en/StructureDefinition-GS1SSCC.html) on `Specimen.identifier`, type `STN`; the courier's own number is [Shipment Tracking Number](https://nw-gmsa.github.io/en/StructureDefinition-ShipmentTrackingNumber.html) |
| **Patient** (NHS Number) | **GSRN Recipient**, Global Service Relation Number, AI (8018): printed on a Scan4Safety patient wristband and linked to the NHS Number; some wristband barcodes encode both | [GS1 GSRN](https://nw-gmsa.github.io/en/StructureDefinition-GS1GSRN.html), type `PN`; defined, not yet used on `Patient` |
| **Ordering organisation** | **GSRN Provider**, AI (8017) | Less common in current NHS deployments |
| **Account or visit** (hospital spell) | **SRIN**, Service Relation Instance Number, AI (8019): a specific instance, such as an encounter, within the service relation identified by a GSRN | [GS1 SRIN](https://nw-gmsa.github.io/en/StructureDefinition-GS1SRIN.html) on `Encounter.identifier`, type `SNO` |
| **Specimen accession number** | Reuses the GIAI, if the laboratory relabels at all | Usually assigned by the LIMS after receipt |
| **Location** (site, department, hub, laboratory) | **GLN**, Global Location Number | Not yet in the IG |
| **Order Placer Number** (`ORC-2`) | No GS1 key for a clinical order. The nearest options don't fit: AI (400) Customer's purchase order number is a supply-chain attribute for commercial purchase orders, not a unique key, and the [GDTI](https://ref.gs1.org/ai/253), AI (253), identifies a document, so it could identify the request form, but we found no GS1 healthcare guidance using it for laboratory orders | Identified as in [Chapter 8](08-CoreDataModel.md#closing-the-loop-identifiers): identifier type `PLAC`, qualified by the placer's ODS code; carried as text or a local barcode |
| MRN, episode number | No dedicated GS1 key | Carried as plain text or a local barcode alongside the GS1 keys |

The IG notes that only two of these have well-established, GS1
UK-documented healthcare mappings: the patient (GSRN Recipient) and the
specimen (GIAI). The rest are
local numbers that GS1 doesn't standardise; they travel alongside the GS1 keys,
on the request and in the messages, as they do today.

In short, GS1 identifies the physical things: the specimen carrier, the box,
the location and the patient's wristband. The order is identified by the
messages, and links to those things through the specimen identifier.

### Sharing the events

GS1 also publishes a standard for sharing those tracking events between
organisations: **EPCIS** (Electronic Product Code Information Services). An
EPCIS event records **what** was scanned, **when**, **where** and **why**;
EPCIS 2.0 (2022) added **how**, the condition of the objects, such as
temperature from a sensor.

```mermaid
flowchart LR
    C["Collected<br/>ward or clinic"] --> P["Packed and dispatched<br/>hospital lab reception"]
    P --> K["In transit<br/>courier"]
    K --> H["Received<br/>regional hub"]
    H --> L["Received<br/>genomics laboratory"]
    L --> D["DNA extracted<br/>new tube, new barcode"]
    C -. "scan" .-> E[("Tracking events<br/>what, when, where, why")]
    P -. "scan" .-> E
    H -. "scan" .-> E
    L -. "scan" .-> E
    D -. "scan" .-> E
```

## The specimen wagon

Picture the specimen as a wagon. It's labelled the same way wherever it goes:
its type and the body site it came from are coded in SNOMED CT, and it carries
a barcode. That barcode is the same identifier the messages use, whether the
wagon is pulled by FHIR or by HL7 v2.

![The specimen wagon](images/specimen_wagon.svg)

*The specimen wagon from chapter 1: the same identifier and codes in FHIR and HL7 v2, readable at every station. The codes and barcode number are examples.*

| On the wagon | HL7 v2 | FHIR |
|---|---|---|
| Specimen identifier (the barcode: GS1 GIAI) | `SPM-2` Specimen ID: placer-assigned and filler-assigned parts | `Specimen.identifier` |
| The box it travels in (GS1 SSCC) | Identifier type `STN` (shipment tracking number) | `Specimen.identifier`, type `STN` ([GS1 SSCC](https://nw-gmsa.github.io/en/StructureDefinition-GS1SSCC.html)) |
| Tube or container | Container identifier | `Specimen.container.identifier` |
| Specimen type | `SPM-4` (SNOMED CT) | `Specimen.type` |
| Body site | `SPM-8` (SNOMED CT) | `Specimen.collection.bodySite` |
| Where it is | The location in a tracking event (GLN) | `Location`, identified by its GLN |

## One specimen, many forms

A specimen rarely stays in one piece. A tissue sample becomes a block, the
block is cut into sections, and the sections are sent for genomic testing. A
blood sample becomes a DNA extract in a new tube, and the extract becomes
sequencing data. Each step is a new wagon, coupled to the one it came from.

- **Each new form gets its own identifier and barcode**, so it can be scanned
  in its own right.
- **Each records its parent.** In FHIR, a derived specimen points to the one
  it came from (`Specimen.parent`), so the chain can be followed back to the
  sample taken from the patient.
- **The order links them.** The pathology block or the sections sent are
  identified in the genomic order, so the lab can match what arrives to what
  was asked for (see [Pathology to Genomics Reflex](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md)).

## From scan to announcement

A scan is also an event. A specimen scanned in at the laboratory is the
moment the order can move from "requested" to "specimen received":

- In **HL7 v2**, the specimen received status in the order (`ORC-5`) and the
  `SPM` segment.
- In **FHIR Workflow**, the `Specimen` becomes available and the `Task`
  business status changes.

The specimen events themselves are standardised by **IHE Specimen Event
Tracking (SET)**, transaction LAB-40, using HL7 Table 0003 events such as
`S41` departed, `S42` arrived and `S43` accepted (see the
[events table](09-EventNotifications.md#existing-events-and-who-triggers-them)).
The IG describes SET as the natural specification for automating specimen
tracking, but doesn't adopt it yet; GS1 EPCIS is the logistics equivalent.

So the tracking events can feed the [station announcements](09-EventNotifications.md#the-same-words-at-every-station):
the hospital is told that its specimen has arrived, or that it hasn't, without
anyone picking up the phone. And because each scan carries a time, the same
events give the timestamps used to [monitor turnaround](24-MonitoringNetworkPerformance.md#the-telegraph-watching-the-network).

Who is told is a separate question from how the event is recorded.
[Chapter 10: Subscriptions](10-DirectoryServicesAndRouting.md#example-specimen-tracking)
proposes a Specimen Tracking topic: a hospital, a laboratory or a
dashboard subscribes once, and is sent each specimen event on the channel it
chose, such as an email, in the way an online shop sends delivery updates.

## Open questions

1. GS1 UK's guidance is a GIAI per specimen carrier, and the IG has it
   assigned at collection (or when the carrier is made) and never changed.
   That guidance is several years old, so should it be confirmed with GS1 UK
   for genomics? And will requesting hospitals
   label at collection, so the same identifier is used from the first
   handover, rather than laboratories relabelling on receipt as many do today?
2. Who issues the SSCC for a shipment: the sending hospital laboratory or the
   courier?
3. Should the IG add a **GIAI** identifier profile for specimens, and use the
   existing **GSRN** profile on `Patient`?
4. Where should tracking events be held: in each organisation, in the regional
   hub, or in a shared EPCIS repository? And should they be carried as IHE SET
   (HL7 v2), GS1 EPCIS, or both?
5. Should GLNs for laboratories and hub locations be held in the
   [directory](10-DirectoryServicesAndRouting.md), alongside the tests each
   laboratory accepts? GLN is not yet in the IG.

## Further reading

- NW Genomics Implementation Guide: [Specimen Transportation and Management](https://nw-gmsa.github.io/en/SpecimenTransportationAndManagement.html) (the process, IHE SET and GS1 barcoding), and the identifier profiles [GS1 SSCC](https://nw-gmsa.github.io/en/StructureDefinition-GS1SSCC.html), [GS1 SRIN](https://nw-gmsa.github.io/en/StructureDefinition-GS1SRIN.html), [GS1 GSRN](https://nw-gmsa.github.io/en/StructureDefinition-GS1GSRN.html) and [Shipment Tracking Number](https://nw-gmsa.github.io/en/StructureDefinition-ShipmentTrackingNumber.html)
- [GS1 UK: The Management of Pathology using GS1 Standards](https://www.gs1uk.org/sites/default/files/The_Management_of_Pathology_using_GS1_Standards.pdf)

- [Scan4Safety](https://scan4safety.nhs.uk/why-scan4safety/what-is-scan4safety/) and its [case studies](https://scan4safety.nhs.uk/resources/case-studies/), including Leeds Teaching Hospitals' tissue sample tracking
- [GS1 UK: healthcare](https://www.gs1uk.org/industries/healthcare)
- [GS1 EPCIS](https://www.gs1.org/standards/epcis) ([EPCIS 2.0 launch](https://GS1.org/docs/epcis/epcis_2-0_launch.pdf))
- GS1 Application Identifiers: [SSCC (00)](https://ref.gs1.org/ai/00), [GLN (414)](https://ref.gs1.org/ai/414), [GIAI (8004)](https://ref.gs1.org/ai/8004), [GSRN provider (8017)](https://ref.gs1.org/ai/8017), [GSRN recipient (8018)](https://ref.gs1.org/ai/8018), [SRIN (8019)](https://ref.gs1.org/ai/8019)
- GS1 UK: [patient and staff identification](https://www.gs1uk.org/industries/healthcare/people) (GSRN wristbands linked to the NHS Number)
- [Pathology to Genomics Reflex](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md): specimen identifiers for blocks and sections sent for genomic testing
- [Chapter 10: Subscriptions](10-DirectoryServicesAndRouting.md#subscriptions-the-receiver-decides): topic-based subscriptions, with specimen tracking as the example
