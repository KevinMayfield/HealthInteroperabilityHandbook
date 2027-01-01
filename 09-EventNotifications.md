# Events and Message Patterns: Station Announcements

<div class="alert alert-danger" role="alert">
Draft chapter. This is for information and analysis purposes only and is not in active development.
</div>

"The train now arriving at platform 1 is the 10:15 from Leeds." A station
announcement doesn't carry any passengers. It tells the people waiting that
something has happened, so they can act on it.

The diagnostic network needs the same: the specimen has been dispatched, the
specimen has arrived, the order has been accepted, the report is final. And
the unwelcome ones that most need to reach people quickly: the order has been
**cancelled** because of a problem with the sample, or **diverted** to another
lab. Without announcements, people fill the gap by phone.

> **Railway analogy:** [Chapter 1: Station announcements](01-DiagnosticRailNetwork.md#station-announcements)

This chapter starts with the kinds of message the network carries, commands, events and documents, and why
events and APIs could replace much of today's document messaging. It then sets out the events themselves: the
agreed vocabulary, who triggers each one, the patterns that carry them, and the national public address system,
MNS. The engine that carries them is in [Chapter 7](07-ImplementationPatterns.md), and how each message finds
its destination is in [Chapter 10](10-DirectoryServicesAndRouting.md).

## Three kinds of message: command, event and document

Enterprise Integration Patterns names three kinds of message, by what the sender intends the receiver to do
with it. All three are in use in health today:

| Kind | The sender is saying | Today (HL7 v2 and IHE) |
|---|---|---|
| [**Command Message**](https://www.enterpriseintegrationpatterns.com/patterns/messaging/CommandMessage.html) | "Do this." The receiver is asked to carry out an action. | **Orders**: `OML_O21` (IHE LTW LAB-1), and for radiology `OMG_O19` (IHE RAD-2), including requests to cancel (`ORC-1` = `CA`). **Queries**: IHE Patient Demographics Query [ITI-21] and PIX Query [ITI-9]. |
| [**Event Message**](https://www.enterpriseintegrationpatterns.com/patterns/messaging/EventMessage.html) | "This has happened." The receiver decides whether and how to react. | **Patients and encounters**: HL7 v2 ADT, such as admit (`ADT^A01`), discharge (`ADT^A03`) and merge (`ADT^A40`), as profiled by IHE PAM, and in FHIR by IHE PEM. **Orders**: order status, such as accepted or rejected (`OSU_O51`). **Specimens**: IHE Specimen Event Tracking (SET) events (LAB-40), such as collected, departed, arrived and accepted (IHE Trial Implementation). **National**: NHS England Multicast Notification Service (MNS) events. |
| [**Document Message**](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DocumentMessage.html) | "Here is the data." The data structure itself is what is being transferred. | **Reports**: `ORU_R01` (IHE LTW LAB-3). **Documents**: `MDM_T02` with a PDF, IHE XDS Provide and Register [ITI-41] and Simplified Publish [ITI-105], and FHIR Documents, as sent to the [Single Patient Record (UGR)](07-ImplementationPatterns.md#single-patient-record-ugr). |

The diagram follows one laboratory order through the three kinds: the order is placed, accepted or rejected,
and the report is issued.

![Three kinds of message, with HL7 v2 examples in use today](images/rie-message-kinds.svg)

In practice one HL7 v2 message often does more than one job. The new order (`OML_O21`) is a command in intent,
"do this test", but it carries the whole order, so it travels as a document. The final report (`ORU_R01`) is a
document, and its arrival is also the event "the report has been issued". That is why HL7 v2 is described as
full payload messaging: [the message is the event](09-EventNotifications.md#three-kinds-of-announcement-anemic-event-event-message-and-full-payload).

### Refactoring: from document messages to events and FHIR REST APIs

Events already exist, and so do commands. What the refactoring changes is mostly the **document messages**.
Today the order and the report each travel in full, and every system along the way keeps its own copy. The
refactoring replaces each document message with two things:

- an **event message**, saying what has happened, such as the order has been placed or the report has been
  issued, with little or no clinical content; and
- a **FHIR RESTful query API**, where the receiver reads the order or the report when it needs it
  ([REST API](13-APIImplementationPatterns.md#1-rest-api-share-persisted-data-as-resources)).

**FHIR REST APIs are the prerequisite.** An event saying "the report has been issued" is only useful if the
receiver can then read the report. So the order has to be readable where the Order Placer holds it, and the
report where the Order Filler holds it, or in a shared care record or FHIR Repository that holds it for them.
Where a system has no FHIR API, one can be provided for it: the NW Genomics FHIR Repository provides the API for
the NW LIMS ([Chapter 15](15-GenomicClinicalRepository.md)). Without the APIs, there is nothing for an event to
point to, and the document messages have to stay.

[HL7 FHIR Clinical Order Workflows (CoW)](https://build.fhir.org/ig/HL7/fhir-cow-ig/en/index.html) describes
where this refactoring leads for orders. CoW is a framework for request and fulfilment workflows, drawn from the
[FHIR Workflow](https://hl7.org/fhir/workflow.html) module. It supports both RESTful exchange (Tasks, optionally
with Subscriptions) and messaging, with the same data model in either. The same three kinds of message remain,
but each changes:

| Kind | What changes with CoW | In a laboratory order with CoW |
|---|---|---|
| **Command** | A command becomes a `Task`, delivered as an event. The order is held once, as a `ServiceRequest` on the Order Placer's FHIR server, and only the party that created a request may change it. A shared **Coordination Task**, on the Order Placer's or the Order Filler's FHIR server as the two agree, asks for the work to be done. | **Order placed.** The Order Placer creates the `ServiceRequest` and a Coordination Task with status `requested`. The Order Filler is told of the new Task as an event, then reads the order, the `ServiceRequest`, with a RESTful `GET`. |
| **Event** | An event is a change to the Coordination Task, and the other party is told of it. | **Order accepted, rejected or completed.** The Order Filler sets the Coordination Task to `accepted` or `rejected`, and to `completed` when the report has been issued. The Order Placer is told by a FHIR Subscription notification, or by a FHIR Event Message with the `Task` in `MessageHeader.focus`.<br/>**Specimen arrived.** The Order Filler updates the Coordination Task's `Task.businessStatus`, for example to `sample-received`, the value GOMS uses. `Task.status` doesn't change. The Order Placer is told in the same way. The HL7 v2 equivalent is `S42` (IHE SET LAB-40), which is at Trial Implementation. See [Chapter 9](09-EventNotifications.md). |
| **Document** | The report isn't sent. The Order Filler makes it available on its own FHIR server, and the Order Placer is told it is there: a document notification, with no clinical content. | **Report issued.** The Order Filler publishes the `DiagnosticReport`, or a FHIR Document, with a `DocumentReference`, and references it from the Coordination Task's `Task.output`. The Order Placer is notified that a report is available, the FHIR form of `MDM_T01`, as profiled by [IHE Document Subscription for Mobile (DSUBm)](https://profiles.ihe.net/ITI/DSUBm/). It then reads the report with a RESTful `GET` (IHE MHD [ITI-68] for a document), and may keep its own copy. The regional shared care records subscribe in the same way, and read the report when they are told it is available. |

![The three kinds of message with HL7 FHIR Clinical Order Workflows](images/rie-message-kinds-cow.svg)

So each step is an event message followed by a RESTful read: the order and the report stay where they are held,
and the Order Placer and the Order Filler only tell each other what has happened. This is pattern 10,
[Event Message](#10-event-message-notify-dont-send-the-document). CoW is at ballot (1.0.0-ballot, trial use), so
this is a direction rather than something to build on today. See
[Chapter 9: FHIR Workflow alongside IHE LTW](09-EventNotifications.md#future-fhir-workflow-alongside-ihe-ltw).

### Messaging, REST and FHIR: what replaces what

Three points are often confused.

**Pipes and topics are both messaging.** A message can be sent on a
[point-to-point channel](07-ImplementationPatterns.md#1-message-channel-the-pipe-between-two-systems), where the sender addresses one
receiver, as with an MLLP connection or a MESH mailbox. Or it can be published to a topic, where whoever has
subscribed receives it, as with MNS or FHIR Subscriptions
([Publish-Subscribe Channel](#11-publish-subscribe-channel-every-subscriber-gets-the-event), and
[Chapter 10: Subscriptions](10-DirectoryServicesAndRouting.md#subscriptions-the-receiver-decides)). The kind of message, command, event or document, does not
depend on the kind of channel.

**REST doesn't replace messaging.** A REST API shares what a system has persisted: a consumer reads or searches
it when it needs it ([Chapter 13: API Implementation Patterns](13-APIImplementationPatterns.md)). It does not
move work from one organisation to another, or tell anyone that something has happened. The two work together:
an event message says what has changed, and the REST API is where the receiver reads it. MNS and the NHS
England Patient Data Manager (PDM) already work this way.

**FHIR doesn't replace HL7 v2, in the sense usually meant.** This is the same point. FHIR is a data model
that can be exchanged in several ways: REST, FHIR Messaging, FHIR Documents and Subscriptions. Swapping an
`OML_O21` for a FHIR Message, as GOMS does, changes the format, not the architecture: it is still a document
message on a pipe, and every system along the way still keeps its own copy of the order. That is why the
[Pathology to Genomics Reflex](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md) plan keeps HL7 v2 for now, rather than
replacing it like for like.

### What NHS England is doing

Nationally, the approach is mostly to replace existing messaging with FHIR **command and document messaging**,
in several styles:

| Style | National services |
|---|---|
| **FHIR Documents** | NHS Pathology, Transfer of Care (hospital to GP discharge summaries and outpatient letters), GP Connect Send Document |
| **FHIR transaction Bundles** | Genomic Order Management Service (GOMS) |
| **FHIR Messaging** | Booking and Referral Standard (BaRS), Electronic Prescription Service (EPS) |

Several of these travel over MESH, the national mailbox service. **MESH is the pipe, not the message**: it is
a point-to-point channel, and what travels on it is mostly documents. Some of these styles are also expected to
be the routes by which data reaches the
[Single Patient Record](14-SharedCareRecordsAndSPR.md).

Each of these changes the format, not the architecture: the whole order or report is still sent, and each
system still keeps its own copy. For events, NHS England is building the
[Multicast Notification Service (MNS)](09-EventNotifications.md#the-national-public-address-system-mns):
systems subscribe to events such as a change of demographics or a death, then read the detail from an API such
as the Personal Demographics Service (PDS).

The new [NHS England Pathology API](07-ImplementationPatterns.md#nhs-england-pathology-api) combines the two. Results arrive as a FHIR
Document and are stored nationally; MNS then tells the GP system, which retrieves them. **Document messaging
in, event and API out.**

### Could regions go first?

Regional and ICS-level organisations, and their suppliers, could start with events and APIs now: pathology
networks, genomic services, imaging networks and shared care records. They could:

- **provide the APIs** on behalf of the organisations they serve, as the NW Genomics FHIR Repository does for
  the NW LIMS ([Chapter 15](15-GenomicClinicalRepository.md));
- **exchange events** with each other, such as "the report has been issued";
- **keep HL7 v2** for the Trusts and laboratories that aren't ready to change;
- **keep document messaging at the boundary** with national services.

In places this would put regions ahead of the national architecture, but not in conflict with it. If national
services move towards events, only the boundary changes.

### So does event messaging replace HL7 v2?

**Not outright.** HL7 v2 `ADT` is already event messaging, and HL7 v2 and events can work side by side. What
events and APIs can replace is **document messaging**, and the same argument applies to the FHIR command and
document messaging being introduced nationally. So rather than replacing local HL7 v2 pipes like for like with
FHIR, keep them, and start with events and APIs regionally.

*Also published on LinkedIn as
[Is event messaging the real replacement for HL7 v2?](https://www.linkedin.com/pulse/event-messaging-real-replacement-hl7-v2-kevin-mayfield-xsine/),
December 2026.*

## The same words at every station

Announcements only work if "arrived" means the same thing at every station.
IHE Laboratory Testing Workflow (LTW), HL7 v2 and FHIR Workflow already name
the **business events** in a diagnostic workflow:

| Workflow event | HL7 v2 (IHE LTW) | FHIR Workflow |
|---|---|---|
| Order placed | `OML_O21`, `ORC-1` = `NW` | `ServiceRequest` active, `Task` requested |
| Order accepted | `OSU_O51`, `ORC-1` = `OK`, `ORC-5` = `IP` | `Task` accepted |
| Order rejected | `OSU_O51`, `ORC-1` = `UA`, `ORC-5` = `CA` | `Task` rejected |
| Order cancelled | Placer: `OML_O21`, `ORC-1` = `CA`. Filler confirms: `OSU_O51`, `ORC-1` = `CR`, `ORC-5` = `CA` | `ServiceRequest` revoked, `Task` cancelled |
| Specimen received | `ORC-5` status change, `SPM` | `Specimen` available, `Task` business status |
| Preliminary report | `ORU_R01`, `OBR-25` = `P` | `DiagnosticReport` preliminary |
| Final report | `ORU_R01`, `OBR-25` = `F` | `DiagnosticReport` final (the `Task` is not completed) |
| Corrected report | `ORU_R01`, `OBR-25` = `C` | `DiagnosticReport` amended |
| Order complete | `OSU_O51`, `ORC-1` = `SC`, `ORC-5` = `CM` | `Task` completed |

The order status rows are the mapping the North West ROX uses. The point is to
agree the event set once, as part of the canonical model, rather than each
receiver working it out for itself.

A report and the order's completion are separate events. One order can have
several reports, such as an early targetable-variant report and the full
panel, so even a final report doesn't complete its order. The Order Filler
announces completion on its own, after the last report.

## Signals: when events are emitted

On a railway, a signal marks the point where something changes: a train has
passed, the line ahead is clear, the train has arrived. The signal box knows
because the train passed the signal, and it tells the next box down the line.

Events work the same way. An event is emitted when a message or a specimen
**passes a signal**: the point where something changes state. There are two
lines to watch:

- **The message line.** A signal is passed when an order or report message is
  sent or accepted: a patient registered, an order placed, accepted or
  updated, a report issued, a document published.
- **The specimen line.** A signal is passed when the specimen is scanned at a
  handover: collected, dispatched, arrived, accepted, or processed into a new
  specimen such as a DNA extract.

![Where events are emitted: signals on the message line and the specimen line, each sending an announcement](images/event_signals.svg)

*Each signal emits an event, and the announcement goes to whoever needs to know. The codes are HL7 Table 0003 event types, listed in full below.*

Between the signals, nothing is announced: the order is simply in progress, or
the specimen is in transit. That is why the signals matter. They are the
only points where anyone outside the system doing the work can learn that
something has happened.

## Existing events, and who triggers them

Most of the announcements a diagnostic network needs already exist as
standard events. The table lists them by area, the system that generates
each one, and the nearest NHS England Multicast Notification Service (MNS)
equivalent.

| Area | Event (HL7 Table 0003 code) | HL7 v2 / IHE | FHIR | Generated by | MNS equivalent |
|---|---|---|---|---|---|
| **Patient** | `A28` Add person information | `ADT^A28` | `Patient` created | Trust PAS or EPR; laboratory LIMS on registration | None for local registrations |
| | `A31` Update person information | `ADT^A31` | `Patient` updated | Trust PAS or EPR; laboratory LIMS | PDS events, published by PDS for the national record: PDS change, change of GP, death notification |
| **Order** | `O21` Laboratory order: new | `OML^O21`, `ORC-1` = `NW` (IHE LTW LAB-1) | `ServiceRequest` active, `Task` requested | Order Placer: Trust EPR or order comms | `genomic-order-event-1`, `resourceType='ServiceRequest'`, `serviceRequestStatus='active'` |
| | `O21` Laboratory order: cancelled | `OML^O21`, `ORC-1` = `CA` | `ServiceRequest` revoked, `Task` cancelled | Order Placer | `resourceType='ServiceRequest'`, `serviceRequestStatus='revoked'` |
| | `O51` Order status update: accepted, rejected, cancelled, status changed or complete | `OSU^O51`: `ORC-1` = `OK` (accepted), `UA` (rejected), `CR` (cancelled), or `SC` (status changed) with `ORC-5` = `A` (some results), `HD` (on hold), `IP` (in progress) or `CM` (complete) | `Task.status` accepted, rejected, cancelled, in-progress, on-hold or completed; `Task.businessStatus` | Order Filler: laboratory LIMS. For iGene the ROX, from an `ORU_R01` with no results (see below) | `resourceType='Task'`, `taskStatus='accepted'` / `'rejected'`, with `taskCode` for the workflow step and `taskBusinessStatus` |
| **Specimen** | `S38` Containers prepared for specimen collection; `S39` Specimen collection successful; `S40` Specimen collection unsuccessful | IHE SET LAB-40 | `Specimen` created | Specimen Event Informer at the point of collection: ward, clinic or phlebotomy labelling system | `resourceType='Specimen'`, `specimenStatus` (approximate; no equivalent for an unsuccessful collection) |
| | `S41` Specimen departed; `S42` Specimen arrived | IHE SET LAB-40 | `Task.businessStatus` (no `Specimen` status for location) | Specimen Event Informer at each handover: hospital dispatch, courier, hub and laboratory reception | Arrival only: `resourceType='Task'`, `taskBusinessStatus='sample-received'`. None for departure: `specimenStatus` doesn't record where a specimen is |
| | `S43` Specimen accepted; `S44` Specimen rejected | IHE SET LAB-40 | `Specimen` available or unsatisfactory | Laboratory reception (LIMS) | `specimenStatus='available'` / `'unsatisfactory'` |
| | `S45` Specimen re-identified; `S46` Specimen de-identified | IHE SET LAB-40 | `Specimen.identifier` updated | Laboratory, on relabelling, accessioning or de-identification | None |
| | `S47` Specimen sent to archive; `S48` Specimen retrieved from archive; `S49` Specimen disposed of | IHE SET LAB-40 | `Specimen` updated | Laboratory storage or biobank | Archiving only: `resourceType='Task'`, `taskBusinessStatus='sample-stored'` |
| | `S50` Procedure step successful, with derived specimen(s); `S51` Procedure step successful, no derived specimen(s); `S52` Procedure step unsuccessful | IHE SET LAB-40 | New `Specimen` with `Specimen.parent` (for `S50`) | Laboratory processing: extraction, sectioning, instruments | `resourceType='Specimen'` for the new derived specimen |
| **Report** | `R01` Unsolicited transmission of an observation: preliminary, final or corrected | `ORU^R01`, `OBR-25` = `P` / `F` / `C` (IHE LTW LAB-3) | `DiagnosticReport` preliminary, final or amended | Order Filler | `resourceType='DiagnosticReport'`, `diagnosticReportStatus='preliminary'` / `'final'` / `'amended'` |
| **Document** | `T01` Original document notification; `T02` Original document notification and content | `MDM^T01`, `MDM^T02`; IHE MHD ITI-65; IHE DSUBm notification | `DocumentReference` created or updated | Document Source: laboratory, Trust EPR; DSUBm notifications from the document registry, such as a shared care record | None found |

Event codes and names are from [HL7 Table 0003 Event Type](https://terminology.hl7.org/CodeSystem-v2-0003.html) (HL7 Terminology, code system version 3.0.0). `O51` and `S38` to `S52` have status `N` in the table; the others are active.

Points to note:

- **Order acceptance uses `O51`, not `O22`.** IHE LTW defines the order
  response `ORL^O22` for accepting or rejecting an order. The North West
  network doesn't use it at present: the laboratory sends `OSU^O51` with
  `ORC-1` = `OK` (accepted) or `UA` (rejected), and the same message carries
  later status changes in `ORC-5`. One message type covers every order status
  event. The ROX stores each one on the order's `Task` (one per order, found by
  the Placer Order Number, `ORC-2`), and sends the `OSU^O51` on only to the
  ordering facility (`ORC-21`), and only if that facility is set up to receive
  it.
- **iGene's order complete is an `ORU_R01` without results.** iGene doesn't
  populate `ORC-1` or `ORC-5`. After the report it sends a further `ORU_R01`
  with no `OBX` segments, and the ROX converts it to the `O51` order complete
  (`ORC-1` = `SC`, `ORC-5` = `CM`).

- **MNS has one event type for all genomic order changes.** `genomic-order-event-1`
  is published by GOMS. The business event has to be inferred from the
  resource type and status filters, so the equivalents above are the nearest
  filter, not a one-to-one match. Subscribers can also filter on `requester`,
  `performer` and, for tasks, `owner` (each an ODS code).
- **MNS covers some events the table doesn't.** It also publishes `Consent`
  changes (`consentStatus`), for example consent to research for the National
  Genomic Research Library, and `RequestGroup` changes (`requestGroupStatus`)
  for orders placed together, the nearest equivalent of the Order Group Number
  (`ORC-4`).
- **`taskCode` names the workflow step.** GOMS tasks are coded by step:
  `process-genomic-test-request`, `request-sample-alignment`,
  `sample-preparation`, `sample-processing`, `genetic-genomic-data-processing`,
  `interpretation`, `produce-interim-report`, `genomic-mdt`,
  `produce-final-report` and `distribute-report`. `taskBusinessStatus` is an
  open list and may be empty.
- **Specimen tracking is the biggest gap.** IHE Specimen Event Tracking (SET)
  defines specimen events for collection, movement, identification,
  storage and processing, sent on transaction LAB-40 from a
  **Specimen Event Informer** to a **Specimen Event Tracker**. FHIR `Specimen`
  status only distinguishes available, unavailable, unsatisfactory and
  entered-in-error, so most movements have no MNS equivalent. Only arrival
  and storage can be approximated, through the GOMS task business status
  (`sample-received`, `sample-stored`). The profile is at Trial
  Implementation.
- **Check the specimen event numbering.** The codes above are from HL7 Table
  0003, which runs from `S38` to `S52`. The IHE SET supplement (Rev. 1.1, 2021)
  was written before they were published: it has no "de-identified" event, so
  from archiving onwards its numbering is one lower (archived `S46` to
  procedure step failed `S51`). Use the HL7 table codes. See
  [Chapter 11](11-TrackingTheWagons.md) for tracking with GS1.
- **Patient events are split between local and national.** `ADT^A28` and
  `ADT^A31` come from each Trust's PAS and each laboratory's LIMS. MNS
  publishes changes to the national PDS record, which is a different event
  with a different publisher.
- **Document events are not on MNS.** `MDM^T01` and IHE DSUBm cover the
  document trains of [Chapter 14](14-SharedCareRecordsAndSPR.md), but we found no
  MNS event for documents.

## Three kinds of announcement: anemic event, event message and full payload

An announcement can be delivered in three styles. What changes is how much it carries. The first two are both
[Event Messages](#three-kinds-of-message-command-event-and-document), "this has happened"; the third is not
really an event at all, but a [Command or Document Message](#three-kinds-of-message-command-event-and-document)
whose arrival is treated as the event.

| | 1. Notification only (anemic event) | 2. Event notification (event message) | 3. Full payload (command or document message) |
|---|---|---|---|
| **Railway** | "Something has happened on platform 1" | "The 10:15 from Leeds has arrived" | The train itself pulls in |
| **Kind of message** | Event Message | Event Message | Mainly Document Message; also Command Message |
| **Carries** | A reference, no clinical data | Event metadata plus the resource it is about, mainly a `Task`, an `Encounter` or a `DocumentReference` | A complete FHIR Message or FHIR Document |
| **Receiver then** | Calls back to read what it needs | Acts on the resource; reads more only if it needs to | Acts directly; no call back |
| **Prerequisite** | A REST API to read the data from | None; a REST API if the receiver needs more | None |
| **HL7 v2 equivalent** | `MDM_T01` | `ADT^A01`, `ADT^A03`, status updates such as `OSU_O51` | `OML_O21`, `ORU_R01`, `MDM_T02` |
{:.grid}

- **Notification only** is also known as an **anemic event**: it does not carry enough data for the receiver
  to decide anything. The receiver must call back, so a REST API holding the data is a prerequisite, and every
  event costs a further read.
- **Event notification** is the **Event Message** proper: event metadata plus the resource the event is about,
  such as `MSH` with `PID` and `PV1` in HL7 v2, or a `MessageHeader` with an `Encounter` in FHIR. The receiver
  has enough to act. This is the event message network found across the NHS today, in HL7 v2 ADT.
- **Full payload** is what HL7 v2 has always done for orders and reports: the message is the event. These are
  Command and Document Messages, particularly Document Messages. It's also what chapter 14 calls a
  [message train](14-SharedCareRecordsAndSPR.md#messages-move-depots-keep).

The [Multicast Notification Service (MNS)](#the-national-public-address-system-mns) publishes anemic events.

## Example: the request is complete

[Chapter 5](05-ProcessModels.md#tests-ordered-together-the-placer-group-number)
follows a request for three blood tests: a full blood count, urea and
electrolytes, and liver function. Each test is its own order with its own
Order Placer Number (`ORD-0001` to `ORD-0003`), and all three share the
Placer Group Number `GRP-01`. The reports come back separately, at 10:15,
11:40 and 14:05.

Each report closes its own order. But the clinician asked for the three
together, and wants to know when **the whole request** is done, not just one
test. Without an announcement, the hospital has to work it out by counting
reports against the group, and it can't tell whether a fourth test was added
by the laboratory, or one was cancelled.

So when the last test in the group is reported, the Order Filler announces it:
a single `Task` event for the group, with status `completed`.

```mermaid
sequenceDiagram
    participant EPR as Hospital EPR<br/>(Order Placer)
    participant LAB as Laboratory LIMS<br/>(Order Filler)

    EPR ->> LAB: Order, group GRP-01<br/>ORD-0001 FBC, ORD-0002 U&E, ORD-0003 LFT
    LAB -->> EPR: Task GRP-01: accepted
    LAB ->> EPR: 10:15 report ORD-0001 (GRP-01)
    LAB ->> EPR: 11:40 report ORD-0002 (GRP-01)
    LAB ->> EPR: 14:05 report ORD-0003 (GRP-01)
    LAB -->> EPR: Task GRP-01: completed<br/>3 of 3 tests reported
    Note over EPR: Request complete:<br/>results shown together,<br/>clinician notified once
```

This is announcement style 2, an **event notification**: it carries one
resource, the `Task`, and no clinical data. The results themselves have
already arrived on the report trains. The receiver doesn't need to call back.

**FHIR.** The `Task` is tied to the group by `groupIdentifier`, the Placer
Group Number, and lists the orders it covers in `basedOn`, by their Order
Placer Numbers:

```json
{
  "resourceType": "Task",
  "groupIdentifier": {
    "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "PGN" } ] },
    "value": "GRP-01",
    "assigner": { "identifier": { "system": "https://fhir.nhs.uk/Id/ods-organization-code", "value": "REM" } }
  },
  "basedOn": [
    { "type": "ServiceRequest", "identifier": { "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "PLAC" } ] }, "value": "ORD-0001" } },
    { "type": "ServiceRequest", "identifier": { "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "PLAC" } ] }, "value": "ORD-0002" } },
    { "type": "ServiceRequest", "identifier": { "type": { "coding": [ { "system": "http://terminology.hl7.org/CodeSystem/v2-0203", "code": "PLAC" } ] }, "value": "ORD-0003" } }
  ],
  "status": "completed",
  "intent": "order",
  "for": { "reference": "Patient/example" },
  "lastModified": "2026-12-07T14:05:00+00:00",
  "owner": { "identifier": { "system": "https://fhir.nhs.uk/Id/ods-organization-code", "value": "699C0" } }
}
```

**HL7 v2.** The same announcement is an `OSU^O51` order status update for the
group: `ORC-4` carries the Placer Group Number and `ORC-5` the order status,
`CM` (completed).

```text
MSH|^~\&|LIMS|699C0|EPR|REM|20261207140500||OSU^O51^OSU_O51|...
PID|1||9000000009^^^NHS^NH~M123456^^^REM^MR||...
ORC|SC|||GRP-01^REM|CM|...
```

**MNS.** The national equivalent for genomic orders is a `RequestGroup`
event: `resourceType='RequestGroup'`, `requestGroupStatus='completed'`. See
[the existing events table](#existing-events-and-who-triggers-them).

Who emits it? The Order Filler knows best, because it knows whether every test
in the group has been reported, cancelled or added. Where the laboratory
doesn't, the regional integration engine can, because it sees every report in
the group pass through.

This group-level announcement is a proposal. Today the North West ROX tracks
completion for each order, by its Placer Order Number (`ORC-2`), not for the
group (`ORC-4`).

## Event patterns

Two integration patterns carry events in the Regional Orchestration Exchange. They are numbered as in the
[pattern list in Chapter 7](07-ImplementationPatterns.md#how-it-works-fifteen-proven-patterns).

### 10. Event Message: notify, don't send the document

An [Event Message](https://www.enterpriseintegrationpatterns.com/patterns/messaging/EventMessage.html) gives "reliable, asynchronous event notification
between applications". A [Document Message](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DocumentMessage.html) is different: it
transfers a data structure. For an event, what matters is when it happens, not what it carries. Many
events carry almost nothing, and their arrival alone tells the receiver to act.

In microservices terms this is a [Domain Event](https://microservices.io/patterns/data/domain-event.html):
something that has happened in the business domain, such as a patient being admitted or an order being
created, published for other systems to react to.

**What an event looks like here.** A Domain Event is the **event resource**: the `Encounter`,
`Patient` or `Task` the event is about. At rest in an API it is just that resource. When it is sent from
one system to another it gains **event metadata**, the HL7 v2 `MSH` segment or the FHIR
`MessageHeader`, which names the event, its sender and its time. For example:

- `MessageHeader` + `Encounter`, for patient encounter events (IHE PEM);
- `MessageHeader` + `Patient`, for patient identity events (IHE PAM and PIX).

Between a system's own internal components the metadata may be dropped, and the event is simply
written with `PUT`, `POST` or `PATCH`.

HL7 v2 ADT messaging is already event messaging, in its sent form. An `ADT^A01` (admit a patient) is `MSH`,
naming the trigger event, plus the `PID` and `PV1` segments: the patient and the encounter. Events like
these carry their own resource, so they don't need a shared record.

**Replacing document messages with events.** Patterns 1 to 9 move documents. The order (`OML_O21`) and
the report (`ORU_R01`) travel across the network, and each system along the way keeps its own copy.
Replacing these document messages with events is the next step. Once orders and reports are held where
every system can read them, the Order Placer and the Order Filler only need to tell each other what has
happened.

![Event Message: the Order Placer and Order Filler notify each other of events](images/rie-event-message.svg)

> **Note: replacing document messages needs a shared record.** This prerequisite is for replacing
> document messages, such as orders and reports, with events, not for events in general. Orders and
> reports are held once, where both parties can read them: in the regional shared care records, in the
> NHS England Single Patient Record (UGR and PDM) or in the regional FHIR Repository. See
> [Chapter 14](14-SharedCareRecordsAndSPR.md#diagnostic-reports-for-single-patient-record).

- **Events, not documents.** The Order Placer writes the order to the shared record and sends **Order
  Created**. The Order Filler reads the order and replies **Order Accepted** or **Order Rejected**. When
  it has written the report to the shared record, it sends **Order Completed**, and the Order Placer
  reads the report from there. Each event is the `Task`, sent with a `MessageHeader`, naming the order
  and its new state, not its contents. The states are the `Task.status` values `requested`, `accepted`,
  `rejected` and `completed`.
- **A conversation.** The events about one order form a
  [conversation](https://www.enterpriseintegrationpatterns.com/patterns/conversation/index.html), "an exchange of related messages". The Order Placer
  subscribes to its order and is told of each change
  ([Subscribe-Notify](https://www.enterpriseintegrationpatterns.com/patterns/conversation/SubscribeNotify.html)). It doesn't have to keep asking
  ([Polling](https://www.enterpriseintegrationpatterns.com/patterns/conversation/Polling.html)), which is what NHS England GOMS needs today (Task polling,
  see the [Messaging Gateway](07-ImplementationPatterns.md#4-messaging-gateway-one-way-to-reach-every-external-api)).
- **The ROX's part.** The ROX routes events with the same
  [Content-Based Router](10-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations), and a
  [Message Dispatcher](10-DirectoryServicesAndRouting.md#7-message-dispatcher-one-message-many-systems) can tell several parties at once.
  Once parties subscribe to the events they want (FHIR Subscription), the routing becomes a Dynamic
  Router: each subscription is a routing rule set by the receiver.
  Events are small, so a [Messaging Bridge](10-DirectoryServicesAndRouting.md#9-messaging-bridge-joining-two-integration-engines) carries
  them just as easily. The network already sends one event: the order status update (`O51`) across the
  bridge.

Because the order and the report are held in one place, there are no copies to drift out of step when a
report is amended. A new party, such as another shared care record, reads the record instead of needing a
feed of its own, and the network carries only what has changed.

### 11. Publish-Subscribe Channel: every subscriber gets the event

A [Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html) delivers each event to every receiver that has asked for it. The
publisher sends the event once and doesn't need to know who the subscribers are.

![Publish-Subscribe Channel: one event, every subscriber](images/rie-publish-subscribe.svg)

[FHIR Subscription](https://hl7.org/fhir/uv/subscriptions-backport/) is an example. A subscriber
registers its interest with a FHIR server, as a topic or as search criteria, and is notified when a
matching resource changes. It can enhance the
[Message Dispatcher](10-DirectoryServicesAndRouting.md#7-message-dispatcher-one-message-many-systems): instead of the ROX holding a fixed
list of recipients, each system subscribes to the events it needs, and adding a recipient is a new
subscription, not a change to the dispatcher.

Adding FHIR Subscription changes the ROX's routing as well as its delivery. Each subscription is a rule
set by the receiver, which makes the [Content-Based Router](10-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations) a
[Dynamic Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DynamicRouter.html).
Strictly, a subscription with filter criteria (for example only orders for its own ODS code) is a
Recipient List worked out from the subscriptions; a pure Publish-Subscribe Channel sends every event on
the topic to every subscriber, and each subscriber ignores what it doesn't need.

NHS England's Multicast Notification Service is a national Publish-Subscribe Channel. The
[MNS use case](#mns-push-the-notification-pull-the-data) describes how to adopt it with NHS England's
FHIR APIs, such as PDS, to form Domain Events.

## The national public address system: MNS

NHS England runs a national public address system for some of this: the
**Multicast Notification Service (MNS)**, which publishes **Genomic Order
Events** from the Genomic Order Management Service (GOMS). A publisher sends
one event, and MNS delivers a copy to every subscriber whose filter matches,
through an AWS SQS queue or a MESH mailbox.
The genomic order event is in private beta: only onboarded partners can
subscribe.

MNS events are [anemic events](#three-kinds-of-announcement-anemic-event-event-message-and-full-payload):
notification only. In content an MNS event is quite similar to an HL7 v2 `MDM_T01` (a document has been
created, and where to find it), and it is aimed at replacing **Document Messages**: rather than receive the
report, the receiver is told it exists and fetches it. It probably does not replace the **Event Message**
networks found at other levels of the NHS, such as HL7 v2 ADT, where the event carries the patient and
encounter the receiver needs. MNS is believed to prefer anemic events for information governance reasons:
a notification with no clinical data can go to every subscriber, and each read is then made, and controlled,
by the API.

It solves a real problem: today the Regional Orchestration Exchange has to poll
GOMS for changes, and MNS would replace that polling. But it isn't enough on
its own:

- **Not every event goes through a national hub.** Most of our events are
  closed loops between known parties: hospitals and labs, labs and their
  sub-contracted labs, labs and their analysis pipelines. These need an
  announcement addressed to a partner, not a broadcast.
- **Notification only means a call back for every event.** An MNS event carries
  no clinical data, only a reference, so every event triggers a further read
  from the GOMS FHIR API.
- **Resource changes are not business events.** There is one event type for
  every change, so "order accepted" or "report final" has to be inferred.

### MNS: push the notification, pull the data

The NHS England Multicast Notification Service (MNS) builds on
[Event Message](#10-event-message-notify-dont-send-the-document). GOMS and the Single Patient Record (UGR), the two use cases
above, share orders and reports as data and documents, through FHIR RESTful APIs. They provide the
shared record that Event Messages need. MNS adds the notification. Used together, MNS **pushes** a
notification and the receiver **pulls** the event and the data from GOMS or the Single Patient Record (UGR). Nothing large crosses the network until someone
needs it.

![MNS use case](images/rie-uc-mns.svg)

An event reaches the receiver in two interactions. MNS is a lightweight notification service: its
notification says only that something has changed, and where. The event itself is a FHIR `Task`, such
as Order Completed or Order Created, which the receiver retrieves from GOMS. The `Task` holds the links
to the data the event is about: the report in the Single Patient Record (UGR), or the order in GOMS.

The [integration adaptor](10-DirectoryServicesAndRouting.md#integration-adaptor-a-micro-rox) can work this way for
reports:

1. It receives a notification from MNS that an order is completed.
2. It retrieves the event, the FHIR `Task` (Order Completed).
3. It follows the `Task`'s link and pulls the report from the Single Patient Record (UGR).
4. It converts the report to HL7 v2 and sends it to the EPR (and the local EDMS, and so on).

NW Genomics will follow a similar pattern for orders:

1. The ROX receives a notification from MNS that an order has been created.
2. It retrieves the event, the FHIR `Task` (Order Created).
3. It follows the `Task`'s link and pulls the order from GOMS.
4. It converts the order to HL7 v2 and sends it to the LIMS.

This replaces polling: today the ROX has to keep asking GOMS for new `Task`s (see
[GOMS](07-ImplementationPatterns.md#goms-national-order-entry)). MNS's Genomic Order Event, in private beta, is published by GOMS
and carries only a reference to the changed resource, so every notification is followed by a pull. See
[MNS Genomic Order Event](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/MNSGenomicOrderEvent.md) for a review, and for why the ROX is likely to need
more general event notification as well.

The same approach works with NHS England's other FHIR APIs. MNS also publishes patient events from the
Personal Demographics Service (PDS), for example a change of GP or a death. The receiver retrieves the
`Patient` from the PDS FHIR API: the Domain Event is the `Patient`. Sent on to another system with the
event metadata, it is `MessageHeader` + `Patient`, the same shape as an IHE PAM patient event (see
[Event Message](#10-event-message-notify-dont-send-the-document)).

### Use case: from an MNS anemic event to an HL7 v2 ADT Event Message

Most systems in a Trust or a laboratory will never call the PDS FHIR API. They already receive patient changes
as HL7 v2 ADT from the Trust's TIE. The ROX can join the two: it takes the
[anemic event](#three-kinds-of-announcement-anemic-event-event-message-and-full-payload) from MNS, reads the
patient from PDS, and sends on an **Event Message** that the receiver can act on without calling back.

Take a death notification for a patient with an open genomic order:

1. **MNS notifies.** The ROX subscribes to PDS death notifications and changes of GP. The notification carries
   the event type and the patient's NHS Number, and no clinical or demographic data.
2. **The ROX filters.** A [Message Filter](10-DirectoryServicesAndRouting.md#13-message-filter-only-what-each-recipient-should-receive)
   drops notifications for patients the region has no open order or recent report for. Only patients the region
   already has a relationship with go further.
3. **The ROX reads PDS.** It retrieves the `Patient` from the PDS FHIR API by NHS Number: the date of death, the
   registered GP practice and the current demographics.
4. **The ROX builds the Event Message.** This is a
   [Content Enricher](07-ImplementationPatterns.md#5-message-enrichment-narrative-and-structured-results-in-one-report):
   the anemic event plus the `Patient` becomes event metadata plus the resource. In FHIR that is a
   `MessageHeader` + `Patient`, the shape of an IHE PAM patient event. The
   [Message Translator](07-ImplementationPatterns.md#2-message-translator-any-format-in-the-regional-standard-out)
   turns it into `ADT^A31` (update person information): `MSH`, `EVN`, then `PID` with the date of death
   (`PID-29`) and death indicator (`PID-30`), and `PD1` with the registered GP practice.
5. **The ROX routes the Event Message.** The LIMS that holds the patient's open order receives the `ADT^A31`,
   as it does from a Trust's PAS today. Pending work can be reviewed, and reports are not sent to a GP practice
   the patient has left.

```mermaid
sequenceDiagram
    participant PDS as PDS
    participant MNS as MNS
    participant ROX as ROX
    participant LIMS as Laboratory LIMS
    PDS->>MNS: death notification (NHS Number)
    MNS->>ROX: anemic event: event type, NHS Number
    ROX->>ROX: Message Filter: does the region know this patient?
    ROX->>PDS: GET Patient (NHS Number)
    PDS-->>ROX: Patient: date of death, GP practice
    ROX->>ROX: Content Enricher, then Message Translator
    ROX->>LIMS: ADT^A31 (MSH, EVN, PID, PD1)
```

**The anemic event stops at the ROX.** One read from PDS serves every receiver, and none of them needs access to
the PDS FHIR API or to MNS. The receivers keep the Event Message network they already have, HL7 v2 ADT, and the
national record joins it. The same flow sends a FHIR Event Message (`MessageHeader` + `Patient`) to a receiver
that takes FHIR. Change of GP works the same way, with `PD1` carrying the new practice.

HL7 v2 ADT used this way is also the IHE PIX **Patient Identity Feed [ITI-8]**, the same transaction a Trust's PAS
uses to keep the region's patient identities up to date. One difference in trigger events: ITI-8 sends an update
as `ADT^A08`, where IHE PAM [ITI-30] uses `ADT^A31`. Send the one the receiver supports.

## One event model, several carriers

The Regional Orchestration Exchange should treat events the way it treats orders
and reports: **one canonical set of workflow events, carried in whatever form
each partner supports**. MNS CloudEvents, FHIR Subscription notifications,
FHIR event messages and HL7 v2 are all carriers for the same announcement.

```mermaid
flowchart LR
    IN["Inbound<br/>MNS, FHIR Subscription,<br/>HL7 v2, FHIR Messaging"] --> EV["Canonical workflow event<br/>order placed, accepted,<br/>specimen received, report final"]
    EV --> OUT["Outbound<br/>HL7 v2, FHIR Subscription,<br/>FHIR Messaging, CloudEvents"]
```

In practice:

1. **Consume MNS for GOMS**, replacing polling.
2. **Keep full-payload messaging where it works**: HL7 v2 with trusts and lab
   systems, and FHIR Messaging where a partner prefers FHIR.
3. **Offer FHIR Subscription** so hospitals can follow the progress of their
   orders through `Task` updates (see
   [Chapter 10: Subscriptions](10-DirectoryServicesAndRouting.md#subscriptions-the-receiver-decides)).
4. **Use CloudEvents attributes as a common envelope** where it helps, without
   replacing the carriers.

Events also come from the physical journey. A GS1 scan at a handover can
announce that a specimen has been dispatched or has arrived (see
[Chapter 11: Tracking the wagons](11-TrackingTheWagons.md#from-scan-to-announcement)),
and a directory change can announce that orders for a test are being diverted
(see [Chapter 10](10-DirectoryServicesAndRouting.md#when-the-route-changes)).

## Future: FHIR Workflow alongside IHE LTW

*Moved from [Chapter 5](05-ProcessModels.md), which now focuses on process models.*

Once the data is exposed through a FHIR repository, FHIR Workflow becomes
possible too. GOMS points the same way. In the near term we do not see FHIR
Workflow replacing IHE LTW and HL7 v2.5.1. We see them **working alongside**
each other, over the same canonical model, the same identifiers and the same
aggregate in the FHIR repository. Over time it gives a path to replacing
HL7 v2 (see [Future: a delivery path](25-InformaticsModels.md#a-delivery-path)).

Today every Trust works with us by **messaging**: the order and the report
travel as `OML_O21` and `ORU_R01` following IHE LTW, or their direct
equivalents in **FHIR Messaging**, using the `MessageDefinition`s that mirror
the v2 structures.

Two of the patterns in
[FHIR Workflow Management](https://hl7.org/fhir/workflow-management.html)
look likely for us. In both, the order sits in a FHIR repository as a
`ServiceRequest`, and the fulfilment is tracked by a FHIR `Task` that tells
the other party what has happened and what to do next. They differ in who
holds the `ServiceRequest` and who creates the `Task`.

[HL7 FHIR Clinical Order Workflows (CoW)](https://build.fhir.org/ig/HL7/fhir-cow-ig/en/) is probably the
preferred implementation of FHIR Workflow for orders. It turns the workflow patterns into an agreed profile:
the `ServiceRequest` held once by the Order Placer, a shared Coordination Task for the fulfilment, and the same
data model whether it is exchanged RESTfully or by messaging (see
[Refactoring](#refactoring-from-document-messages-to-events-and-fhir-rest-apis) above). It is closest to
[Option 2](#option-2-the-request-stays-with-the-order-placer), and it is related to
[HL7 Australia's AU eRequesting](https://build.fhir.org/ig/hl7au/au-fhir-erequesting/). CoW is at ballot, so it
sets the direction rather than something to build on today.


### Forward porting the process into FHIR

The same applies to the process model in
[IHE LTW](05-ProcessModels.md#a-process-model-mapped-to-ihe-ltw). IHE LTW defines the
actors, the transactions between them and the life of an order. FHIR has the
building blocks, but not the agreed workflow. We forward ported the IHE LTW
model into them:

| IHE LTW / HL7 v2 | FHIR |
| --- | --- |
| Actors: Order Placer, Order Filler, Automation Manager, Order Result Tracker | Actor definitions in the Implementation Guide, used to describe each interaction |
| Transactions LAB-1 and LAB-3 (`OML_O21`, `ORU_R01`) | `MessageDefinition`s that mirror the v2 message structures |
| Order types: placer order (LAB-1), sub-contracted order (ILW LAB-35), work order (LAB-4), reflex order | `ServiceRequest.intent`: `order`, `filler-order`, `instance-order`, `reflex-order` |
| Parent and child orders, through the Filler Order Number | `ServiceRequest.basedOn`, by identifier (type `FILL`) |
| Orders placed together, through the Placer Group Number (`ORC-4`) | `ServiceRequest.requisition` |
| Order control and status (`ORC-1`, `ORC-5`) | `Task.status` and `Task.businessStatus` |

This is what lets FHIR Workflow work **alongside** IHE LTW rather than
replacing it (see [Future: FHIR Workflow alongside IHE LTW](#future-fhir-workflow-alongside-ihe-ltw)):
the same actors, the same closed loops and the same identifiers, carried as
`ServiceRequest`, `Task` and `DiagnosticReport` instead of `OML_O21` and
`ORU_R01`. It is also why we think it could become an **IHE LTW profile using
FHIR Workflow**.

**The lesson:** take each part of the model from the standard that has done
it best. FHIR and the EU models for clinical content, HL7 v2 and IHE for
identifiers and workflow, and publish them once, so both standards share
them.

### Option 1: a central workflow broker

[Option H](https://hl7.org/fhir/workflow-management.html#optionh). For the
Trust this is **no change from messaging**: it sends its `O21`, as HL7 v2 or
as a FHIR Message, to the central service, and receives the report back as
`ORU_R01`. The central service, our Regional Orchestration Exchange and FHIR
repository, acts as the **workflow broker**. It records the order as a
`ServiceRequest`, creates the `Task` for the laboratory that should fulfil
it, and if that laboratory rejects it, creates a new `Task` for another. It
updates the `Task` from the messages it sees, so the Trust never has to.

This takes the job of finding a filler away from the Order Placer, which
suits a regional hub: we already sit between 30 Trusts and several
laboratories, and already know their capabilities and routing rules. In
effect it is what our [general pattern](07-ImplementationPatterns.md#the-general-pattern) already does. GOMS could
play the same broker role nationally. The cost is that the broker has to know
every filler and the business rules for changes and cancellations.

```mermaid
flowchart LR
    OP["Order Placer<br/>(Trust EPR)"]
    subgraph LAB["NW Genomics (regional hub)"]
        direction TB
        ROX["Regional Orchestration Exchange<br/>(workflow broker)"]
        FR[("FHIR repository<br/>ServiceRequest, Task,<br/>DiagnosticReport")]
        F1["Order Filler<br/>(LIMS)"]
    end
    F2["Order Filler<br/>(sub-contracted laboratory)"]

    OP -- "LAB-1 O21<br/>(HL7 v2 or FHIR Message)" --> ROX
    ROX -- "LAB-3 ORU_R01" --> OP
    ROX -. "creates ServiceRequest,<br/>creates and updates Task" .-> FR
    ROX -- "Task" --> F1
    ROX -- "Task (if rejected<br/>or sub-contracted)" --> F2
```

### Option 2: the request stays with the Order Placer

[Option G](https://hl7.org/fhir/workflow-management.html#optiong). The Trust
keeps the `ServiceRequest` in its own system and posts a `Task` to the
laboratory. This will often not be a separate FHIR repository, just the FHIR
API of the Trust's EPR or pathology LIMS. The laboratory retrieves the
request from the Trust, accepts the `Task`, updates it as work progresses,
adds each `DiagnosticReport` to its output, and completes it when the whole
order is done. The Trust follows
progress by **FHIR Subscription** (using the
[Subscriptions R5 Backport](https://hl7.org/fhir/uv/subscriptions-backport/)
for R4) or by polling.

Several Order Placer systems in our region now provide FHIR RESTful APIs,
both Trust EPRs (Epic, Oracle Health (Cerner)) and pathology LIMS
(Magentus), so this is becoming realistic. It is close to the approach in
[HL7 Australia's AU eRequesting Implementation Guide](https://build.fhir.org/ig/hl7au/au-fhir-erequesting/),
where requests are held on a FHIR server as `ServiceRequest`s, and `Task`s
track their fulfilment from placement to completion. It needs direct
communication between the two systems, and write access for the Order Placer
on the Order Filler's server.

This is the pattern [HL7 FHIR Clinical Order Workflows (CoW)](https://build.fhir.org/ig/HL7/fhir-cow-ig/en/)
profiles, and CoW is probably how Option 2 should be implemented: the Order Placer creates the `ServiceRequest`
and a Coordination Task with status `requested`; the Order Filler is told of the Task, reads the
`ServiceRequest`, and sets the Task to `accepted` or `rejected`, then `completed` with the reports in its
output. The Coordination Task can sit on either party's FHIR server, as the two agree, which removes the
need for write access on the Order Filler's server when it sits with the Order Placer. Following CoW, rather
than a regional variant of Option G, keeps the region aligned with HL7 and with AU eRequesting.

```mermaid
flowchart LR
    subgraph OP["Order Placer (Trust)"]
        SYS["Trust EPR or<br/>pathology LIMS<br/>(Epic, Oracle Health,<br/>Magentus)"]
        PFR["FHIR API<br/>ServiceRequest"]
    end
    subgraph LAB["NW Genomics (regional hub)"]
        ROX["Regional Orchestration Exchange"]
        FR[("FHIR repository<br/>Task, DiagnosticReport")]
        LIMS["Order Filler<br/>(LIMS)"]
    end

    SYS --- PFR
    SYS -- "POST Task" --> FR
    SYS -. "follow Task,<br/>read DiagnosticReport" .-> FR
    FR -- "new Task" --> ROX
    ROX -- "GET ServiceRequest" --> PFR
    ROX -- "accept, update,<br/>complete Task" --> FR
    ROX <--> LIMS
```

Option 2 is the direction of travel, but it must remain **compatible with
HL7 v2**. A Trust's FHIR API rarely connects its EPR or LIMS straight to the
outside world: the Trust Integration Engine usually sits in between, and for
some years yet it is likely to convert FHIR Workflow back into HL7 v2
(`OML_O21`, `ORU_R01`) for the systems behind it, as it does today for
`ORM_O01`. The same applies to our own LIMS behind the Regional Orchestration
Exchange. FHIR Workflow therefore cannot add information or states that the NW
HL7 v2 standard cannot carry. `ServiceRequest`, `Task` and `DiagnosticReport`
must round-trip to and from `OML_O21` and `ORU_R01` without loss, using the
same identifiers and order status codes. The IHE LTW mapping below is what
guarantees that.

### Both options map onto IHE LTW

| IHE LTW | Option 1: Trust sends messages | Option 2: request stays with the Order Placer |
| --- | --- | --- |
| LAB-1 order | `OML_O21` (HL7 v2 or FHIR Message); the broker creates the `ServiceRequest` and `Task` | `ServiceRequest` on the Trust's FHIR API; a `Task` asks the Order Filler to fulfil it |
| Order status (accepted, in progress, cancelled) | `ORC-1` order control and `ORC-5` order status; the broker updates the `Task` to match | `Task.status` and `Task.businessStatus`, updated by the laboratory |
| LAB-3 report | `ORU_R01` (or FHIR Message) carrying the report | `DiagnosticReport` shared via the API, and added to the `Task`'s output |
| Order complete | `OSU_O51`, `ORC-5` = `CM`, after the last report | `Task` completed, after the last report |
| Linking order and report | Placer and Filler Order Numbers | The same identifiers, plus `Task.basedOn` and `Task.focus` |

Inside the service nothing changes. In both options there is a `Task` for
each order; the only differences are where the `ServiceRequest` lives and who
creates and maintains the `Task`. The Regional Orchestration Exchange translates
between the styles, the LIMS keeps its own interface, and the FHIR repository
is populated in the same way. Each Order Placer can choose the option that
suits it, and change later, without the rest of the ecosystem having to
change with it. The same choice applies internally: LAB-4 and LAB-5 can use
FHIR Workflow where it fits, alongside HL7 v2 where an interface already
exists.

Because the mapping keeps the IHE LTW actors, transactions and identifiers,
and changes only how the transaction is carried, it could be the basis for
an **IHE LTW profile using FHIR Workflow**: the same closed loops, with
`ServiceRequest`, `Task` and `DiagnosticReport` in place of `OML_O21` and
`ORU_R01`. We would welcome discussion with IHE and HL7 Europe on whether
that is worth developing.

## Further reading

- [MNS Genomic Order Event review](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/MNSGenomicOrderEvent.md): the full analysis, the three payload styles, carrying events on AWS, and questions for NHS England
- [Genomic Order Management Service](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/GenomicOrderManagementService.md)
- [Order hierarchy: ServiceRequest and Task](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/OrderHierarchyServiceRequestAndTask.md)
- [IHE PaLM Specimen Event Tracking (SET) supplement](https://www.ihe.net/uploadedFiles/Documents/PaLM/IHE_PaLM_Suppl_SET.pdf), Rev. 1.1, Trial Implementation, 2021-11-23: transaction LAB-40 and its specimen events (numbered before HL7 Table 0003 was published; see above)
- [HL7 Table 0003 Event Type](https://terminology.hl7.org/CodeSystem-v2-0003.html): the event codes in the table above
- [HL7 v2.9: OSU^O51 Order Status Update](https://www.hl7.eu/HL7v2x/v29/hl7v29eventO51.htm)
- [NHS England: Genomic Order Management event](https://digital.nhs.uk/services/multicast-notification-service/genomic-order-event): the event type, filters and payload
- [NHS England MNS events catalogue](https://digital.nhs.uk/developer/api-catalogue/multicast-notification-service/multicast-notification-service-events-catalogue)
- [IHE Document Subscription for Mobile (DSUBm)](https://profiles.ihe.net/ITI/DSUBm/)
