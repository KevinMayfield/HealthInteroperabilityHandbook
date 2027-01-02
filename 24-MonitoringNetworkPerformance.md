# Monitoring Network Performance: Data Engineering with NDRS, FDP and OMOP

<div class="alert alert-danger" role="alert">
Draft chapter. This is for information and analysis purposes only and is not in active development.
</div>

Victorian railways ran telegraph wires beside the track, so signallers could
see what was coming. The telegraph didn't carry passengers or freight. It
carried information about the trains, so the railway could be run, and run
better.

A diagnostic network needs the same. Once orders and reports are moving, we
need to know how the network is performing: how long tests take, where
specimens wait, and whether results are reaching the people who need them.
Beyond that, the same data is used again, later and at scale, by disease
registries, planners and researchers.

This chapter covers both: the **telegraph** that watches the network, and the
**downstream data platforms** that use its data afterwards.

> **Railway analogy:** [Chapter 1: What's already on our network](01-DiagnosticRailNetwork.md#whats-already-on-our-network) (the telegraph)

## The telegraph: watching the network

We've already built one. A FHIR Messaging route to North East and Yorkshire
(NE&Y) Genomics sends **copies** of ctDNA orders and reports to NE&Y's own
management portal. NE&Y isn't ordering or testing; it uses the copies to
monitor the service.

![The Northern Genomic Rail Network: the monitoring route to Newcastle uses FHIR Messaging](images/genomic_rail_network_map.svg)

Three things make this work:

- **Timestamps.** Specimen taken, specimen received, result and report status
  times are what the portal uses to calculate **turnaround time**. Their
  accuracy matters more for monitoring than any other field.
- **Status.** A report marked final is what counts as a completed test.
  Anything else is still in progress.
- **Less clinical content.** The report copy has its PDF removed. Monitoring
  needs to know that a report was issued and when, not what it says. That is
  an information governance requirement, not just a technical convenience.

These are the same order and report messages that run on the network, so the
monitoring feed comes for free once the network is built. It's a copy of the
traffic, not a separate data collection.

## Where operational ends and analytics begins

This is an area of real confusion in the NHS, and the railway helps to untangle
it. There are two kinds of work on a railway. One is running it: the trains,
the signals, the stations and the depots where goods are delivered and kept.
The other is the Railway Clearing House's: clerks who never handled a train,
working from copies of the records (the waybills and the number takers'
returns) to settle accounts and produce statistics.

Diagnostic data has the same two kinds of work, and they are done by
different kinds of engineer:

| | Operational: running the railway | Analytics: the clearing house |
|---|---|---|
| **Discipline** | Software engineering | Data engineering |
| **Railway** | The running line, the signals and the depots | Clerks working from copies of the records |
| **Diagnostic data** | Messages between hospitals and labs, and the **clinical data repositories** that receive them: Trust EPRs, openEHR clinical repositories, the sidings of the Single Patient Record (NRL and PDM), regional shared care records | **Central registers** that take copies from the clinical repositories: NDRS, the Federated Data Platform, OMOP research databases |
| **When** | At the time of care | Afterwards |
| **Users** | Clinicians and the systems they use | Analysts, planners, researchers, registries |

When openEHR is discussed as a repository, it is a clinical data repository:
a depot, on the operational side, alongside the EPR. The depots of
[Chapter 14](14-SharedCareRecordsAndSPR.md) are all on this side of the line.

```mermaid
flowchart LR
    subgraph OPS["Operational: software engineering"]
        direction LR
        LINE["The running line<br/>HL7 v2, FHIR Messaging<br/>(IHE LTW)"]
        subgraph DEPOTS["Depots: clinical data repositories"]
            direction TB
            EPR["Trust EPRs"]
            CDR["openEHR clinical<br/>repositories"]
            SPR["Single Patient Record<br/>(NRL, PDM)"]
            SCR["Regional shared<br/>care records"]
        end
        LINE --> DEPOTS
    end
    subgraph AN["Analytics: data engineering"]
        direction TB
        NDRS["NDRS<br/>disease registries"]
        FDP["Federated Data Platform"]
        OMOP["OMOP<br/>research"]
    end
    DEPOTS -- "copies" --> NDRS
    DEPOTS -- "copies" --> FDP
    DEPOTS -- "copies" --> OMOP
```

### Two views: where is it now, and how did it go?

The two sides answer different questions, so they need different views.

![Two views of the same railway: the operational signal box shows where each order and specimen is now, fed by live events and clinical repositories; the analytics clearing house report shows turnaround and blockages, fed by central registers that lag by hours to days](images/operational_vs_analytics.svg)

*The signal box and the clearing house look at the same railway. One is live; the other works from copies, usually made overnight.*

- **"Where is this patient's order or specimen now?"** is a signal box
  question. A signal box has a track diagram showing every train on its
  section, updated as each one passes a signal. A live operational dashboard
  of the patient journey works the same way: it is fed by the
  [events](09-EventNotifications.md#signals-when-events-are-emitted) on the
  running line and by the clinical repositories, which are kept up to date as
  care happens. For that, we would use **regional shared care records** and
  the NHS England **Single Patient Record**, not the Federated Data Platform.
- **"Where are the blockages? How has the network performed?"** is a clearing
  house question. It needs history, across many organisations: turnaround by
  week, by lab, by test, and where specimens wait. For that, we would use the
  central registers: **FDP**, **OMOP**, **NDRS** and similar.
- **Machine learning in the health sciences** is a clearing house activity
  too. Training a model needs large volumes of history from many
  organisations, with consistent codes, and that is what the analytic data
  repositories provide; OMOP was built for exactly this kind of research.
  Once trained, a model that supports decisions about an individual patient,
  such as flagging a result for review, has to run on the operational side,
  against live data from the running line and the clinical repositories. It
  is trained in the clearing house, but it works in the signal box.

The difference is time. Clinical repositories are up to date. Analytic
databases lag behind the operational systems, because they are built by data
engineering from copies, often through many overnight ETL jobs
([Chapter 21: ETL](21-DataPipelines.md#1-etl-extract-transform-load)), so a report
usually shows yesterday or last week, not now.

They can be brought closer to real time by building in features of the
operational network: feeding the registers from the network's events rather
than from overnight extracts, using the agreed identifiers so copies can be
joined without rework, and taking a copy of the traffic as it passes, as the
[telegraph](#the-telegraph-watching-the-network) already does for NE&Y. These are the
[messaging](21-DataPipelines.md#3-messaging-command-event-and-document-messages) and
[event streaming](21-DataPipelines.md#4-event-streaming-cqrs-and-projections) pipeline patterns.

### Same railway, different words

Data engineering describes the same railway in its own terms. To a data
engineer, the train network is **upstream systems**, and the standards that
define the wagons are **data contracts**. Health calls those contracts **FHIR
profiles**, **HL7 v2 conformance profiles** or **openEHR archetypes and
templates**. They are the same thing: an agreement about what a wagon carries
and what each label means, like the specification a private owner wagon had to
be built to before it could run on every company's line
([Chapter 1](01-DiagnosticRailNetwork.md#private-owners-public-rules)).

| Railway | Software engineering (health) | Data engineering |
|---|---|---|
| The running line | Interfaces, messaging, APIs | Upstream systems |
| The wagon specification | FHIR profiles, HL7 v2 conformance profiles, openEHR archetypes and templates | Data contracts |
| Depots | Clinical data repositories: EPR, openEHR, shared care records, SPR | Source systems |
| Copies to the clearing house | Feeds and extracts | Ingestion, ETL / ELT pipelines ([Chapter 21: data pipeline patterns](21-DataPipelines.md#data-pipeline-patterns)) |
| The clearing house | Secondary uses | Data warehouse, data lake, analytical platform |

### Where the Federated Data Platform blurs the line

The architecture is clean: the railway runs, the depots keep, and the
clearing house works from copies. The Federated Data Platform makes the
boundary harder to see. It is a data platform, fed mainly from trust source
system extracts, with a flattened analytic model. But it also hosts
**operational** products used to run services day to day, such as Inpatient
Care Coordination, the Unified Pathway Manager and OPTICA, and its model is
written around them. Its own build
guidance says FDP "is not a database", and that applications should read from
the trust's source of truth.

So FDP sits on both sides: an analytics platform with operational applications
on top. In our view, that is the main source of the confusion: it isn't always
clear whether a requirement is for the running railway or for the clearing
house, and so it isn't clear which engineers, and which standards, should meet
it.

### Putting the contract in the wrong place

Although the architecture is clean, data contracts are often defined on the
wrong part of the network, and that causes real engineering problems:

- **A contract defined downstream, needed upstream.** The FDP Canonical Data
  Model defines clinical coding, such as SNOMED CT for findings, that is not
  in the operational standards. Source systems don't send it, so each trust's
  pipeline has to add it afterwards, if it can.
- **An analytic model used for exchange.** Flattened models such as the FDP
  model or OMOP are built for analysis. They drop the references and
  identifiers that exchange depends on: the FDP model has no hospital spell
  identifier and no order numbers. Used between organisations, they can't
  close the loops the running line needs.
- **A message treated as the record.** A message is built for the journey,
  not for keeping (see [Chapter 14](14-SharedCareRecordsAndSPR.md#messages-move-depots-keep)).
  A depot or register that stores messages as they arrive, rather than the
  documents or data they carry, inherits every quirk of the journey.

The rule of thumb is the railway's: define the wagon once, where it is loaded,
and let everyone downstream read the same label.

## Downstream: registries, data platforms and research

The orders, specimens and reports moving between hospitals and labs are
**operational** data: they are exchanged at the time care happens. Several
national platforms collect the same data **later**, often from many sources,
for analysis, audit, planning and research:

| Platform | What it's for | Its model |
|---|---|---|
| **NHS England National Disease Registration Service (NDRS)** | Disease registries, including cancer | National datasets such as COSD (Cancer Outcomes and Services Dataset) |
| **NHS Federated Data Platform (FDP)** | Operational analytics and applications in trusts and ICBs | The FDP Canonical Data Model, a flattened analytic model |
| **OMOP Common Data Model (OHDSI)** | Observational research | Standard tables with standard vocabularies |

In railway terms, these are not depots on the line. They are the clearing
house, reading copies of the railway's records afterwards.

## Fix it upstream

Downstream platforms are only as good as the data that reaches them. Because
the network is upstream of all of them, getting the network right helps every
one:

- **Coding requirements belong upstream.** Where a registry or data platform
  needs a code, such as SNOMED CT for a finding, the right place to add it is
  the operational standard, so it arrives coded from the source system rather
  than being added later. In our view, that route into the operational
  standards isn't yet in place.
- **Identifiers join the models.** The NHS Number, the qualified MRN, the
  hospital spell identifier and the order numbers are what join a record in a
  trust's system to its messages and to downstream data. Identifier problems
  upstream, such as a false merge, carry straight into every downstream copy
  (see [Chapter 8](08-CoreDataModel.md#the-patient-wagon)).
- **Genomics needs to be modelled.** The FDP Canonical Data Model has no
  objects for genomic orders, specimens, variants or genomic reports. Genomic
  results would appear only as a generic test result or a document. The HL7
  Genomics Reporting model used by NW Genomics is a candidate source.

## Different models for different jobs

The FDP Canonical Data Model and OMOP are **analytic** models: they take data
from operational systems, flatten it and standardise it for analysis. Neither
is used to send data between organisations. The operational models (HL7 v2,
FHIR, IHE) are built for exchange: each defines what one organisation sends to
another, and must be correct for any receiver.

| | Operational (upstream) | Analytic (downstream) |
|---|---|---|
| **Examples** | NW Genomics FHIR IG, HL7 v2, Interweave, GP Connect | FDP CDM, OMOP, NDRS datasets |
| **Used for** | Exchange between organisations, at the time of care | Analysis, planning and research, afterwards |
| **Shape** | Resources and references | Flattened tables and objects |
| **Codes** | Carried as sent | OMOP maps each source code to one standard concept; FDP keeps national and local codes side by side |

They describe largely the same NHS reality, but the same words don't always
mean the same thing. "Encounter" and "Episode", for example, mean different
things in FHIR, the FDP model and the NHS Data Dictionary, and are the terms
most likely to cause mapping errors.

### The wagons at the clearing house

The same wagons that travel on the running line
([Chapter 8](08-CoreDataModel.md)) arrive at the clearing house as copies,
usually through overnight ETL, and are flattened into analytic tables. Most of
them have somewhere to go, but not every label survives the journey:

![The wagons at the clearing house: copies of the Patient, Encounter, ServiceRequest, Specimen, DiagnosticReport and Observation wagons are flattened into OMOP CDM tables and NHS FDP Canonical Data Model objects. OMOP has no order table; the FDP model has no spell identifier, no order object or order numbers, keeps only the specimen's Laboratory Number on Test Result, and has no LOINC](images/clearing_house_wagons.svg)

*Where each wagon goes in OMOP and in the FDP Canonical Data Model. A red mark is a label that doesn't fully survive.*

| Wagon | OMOP CDM | NHS FDP Canonical Data Model |
|---|---|---|
| Patient (`PID`) | `person` | `Patient`, with identifier history |
| Encounter (`PV1`) | `visit_occurrence`, `visit_detail` | `Admission`, `Uec Attendance`, `Outpatient Activity`; **no spell identifier** |
| ServiceRequest (`ORC`, `OBR`) | **No order table** | **No order object**: an `Order Status` property on `Test Result`, and **no placer or filler order numbers** |
| Specimen (`SPM`) | `specimen` | Only the specimen's `Laboratory Number`, on `Test Result` |
| DiagnosticReport (`OBR`) | `measurement`; narrative in `note` | `Test Result`, or a document |
| Observation (`OBX`) | `measurement`, `observation` | `Test Result`, `Observation`; **no LOINC** |

The gaps are the labels that join the record back together: the spell number
joins results to a period of care, and the order numbers join a result to the
order that asked for it. If the analytic model can't hold them, they can't be
used downstream, however good the operational data is. That is the case for
[fixing it upstream](#fix-it-upstream): agree the contract where the wagon is
loaded, and carry the identifiers through to the clearing house.

The FDP mappings are from
[Annex B: the NHS FDP Canonical Data Model and the upstream operational models](AnnexB-FDPCanonicalDataModel.md).

## Open questions

1. Should regional exchanges such as the Regional Orchestration Exchange be a
   source for FDP, or should FDP continue to take data only from trust source
   systems?
2. How do the coding requirements of NDRS and FDP get into the operational
   standards (UK Core and the HL7 v2 guides), so that source systems send them?
3. Will the FDP model add genomic orders, specimens and results, and adopt the
   National Genomic Test Directory codes already used upstream?
4. Should turnaround-time monitoring, like the NE&Y feed, be agreed as a
   standard use of the network's traffic across regions?

5. Who owns the data contracts for diagnostics: the operational standards
   (FHIR profiles, HL7 v2, openEHR archetypes) or the analytic platforms? Can
   a requirement raised by a register be routed to the operational standard
   that should carry it?

## Further reading

- [Annex A: Identifiers and Codes, the Links Between the Models](AnnexA-IdentifiersAndCodes.md): the identifiers and codes that join the operational and analytic models
- [Annex B: the NHS FDP Canonical Data Model and the upstream operational models](AnnexB-FDPCanonicalDataModel.md): the full comparison, including OMOP
- [NE&Y Management Information (ctDNA)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/NEYManagementInformation.md): the monitoring feed to NE&Y
- [Data Security: upstream of registries and data lakes](https://nw-gmsa.github.io/en/DataSecurity.html#upstream-of-registries-and-data-lakes)
- [Chapter 6: making it work](06-Delivery.md#making-it-work) (secondary uses: NDRS mapping COSD, Cancer Waiting Times and SACT)
