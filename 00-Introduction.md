# Introduction: Interoperability, the Hard Parts

Status: draft, December 2026

This handbook is about how diagnostic orders, specimens, reports and results move around the NHS. It starts with what
the NHS looks like to anyone integrating with it: distributed systems made of distributed systems, in layers, with
workflow and data and document sharing between them. It then turns to the hard parts.

## The NHS: distributed systems of distributed systems

A [system of systems](https://en.wikipedia.org/wiki/System_of_systems) is a set of systems that each work on their
own, joined so that together they deliver something none of them can deliver alone. Its parts have five
characteristics:

- **They work on their own.** A GP system, a hospital EPR and a laboratory LIMS each do a job without the others.
- **They are run on their own.** Each is owned, bought, funded and managed by a different organisation.
- **They change on their own.** Each is upgraded or replaced on its own timetable, so the whole is never finished.
- **They are spread out.** They sit in different places and organisations, and exchange messages, documents and
  data rather than share one database.
- **The whole does more than the parts.** A patient's care pathway, from a GP referral to a genomic report, exists
  only because the systems are joined.

Strictly, the NHS isn't a system of systems in the engineering sense: nobody designed the whole, and nobody owns it.
What we have is **distributed systems of distributed systems**. Each level is made up of organisations, each
organisation of its own systems, and each is joined to the others by a small number of recurring patterns, such as
messaging, shared records and APIs. Those patterns are what this handbook describes. The term system of systems is still
useful for the characteristics above, and the handbook uses it in that sense. The integration engines that join systems are described in [Chapter 10: System of
Systems](10-DirectoryServicesAndRouting.md#8-system-of-systems-systems-built-from-systems).

The numbers in the diagram are indicative, for England in 2026: one national level; 7 NHS England regions, matched in
genomics by 7 Genomic Laboratory Hubs; 36 ICSs, about five a region, since the April 2026 mergers (42 before); and at the
base about 200 NHS trusts and 6,200 GP practices ([King's Fund, key facts and figures](https://www.kingsfund.org.uk/insight-and-analysis/data-and-charts/key-facts-figures-nhs),
mid 2025), and 153 local authorities with social care responsibilities. The nearer the base, the more organisations
there are to join.

![Systems of systems: four levels, from care settings at the base to national services at the top](images/distribution_pyramid.svg)

### Organisations are distributed systems too

The five characteristics apply to organisations as well as to software. An NHS Trust is a system of systems: its
EPR, LIMS, RIS, PACS and EDMS each work on their own, come from different suppliers and are replaced on their own
timetables, and the Trust integration engine joins them. Each of the five types of care setting at level 1 is a
system of systems in the same way, and most of them run several of the same types of system.

**System types.** The systems found in level 1 organisations:

| System type | What it does |
| --- | --- |
| Integration engine | Joins the organisation's systems, and connects them to other organisations (in a Trust, the TIE) |
| Patient administration (PAS) | Patients, registrations, admissions and appointments |
| Electronic patient record (EPR) | The clinical record in hospitals: notes, orders and results |
| GP clinical system | The patient's record in general practice, including prescribing and results |
| Community care record | The clinical record for community health services |
| Social care case management | Records, assessments and care plans for people receiving social care |
| Order comms | Ordering tests and reviewing results; often part of the EPR |
| Laboratory (LIMS) | Laboratory testing: pathology and genomics |
| Radiology (RIS) | Imaging requests, scheduling and reports |
| Images (PACS) | Storing and viewing medical images |
| Specialist clinical systems | Systems for one specialty, such as oncology, maternity or cardiology |
| Electronic prescribing and medicines administration (EPMA) | Prescribing and recording medicines given in hospital and community settings; in general practice, prescribing is part of the GP clinical system |
| Pharmacy (dispensing) | Dispensing and medicines stock, in community and hospital pharmacies; receives prescriptions from EPS |
| Document management (EDMS) | Receiving, filing and viewing letters, reports and scanned documents |
| Appointments and online services | Booking, and the patient's own access, for example through the NHS App |
| Health Information Exchange (HIE) | Shared care records and operational data platforms: sharing records, documents and data across organisations. Used by every care setting, but usually provided at ICS, regional or national level (see [Level 2](02-DistributedIntegrationPatterns.md#level-2-integrated-care-system-ics)) |
{:.grid}

**Inside an NHS Trust.** A secondary or tertiary care Trust is itself a pyramid. A few systems are Trust-wide: the EPR
and PAS, the Trust integration engine, the EDMS and order comms. Below them are the clinical support services,
pathology, radiology and pharmacy, each with its own system. At the base are the clinical departments, each using the
Trust-wide systems and often a specialist system of its own. Each of these is a separate system, from its own supplier,
joined to the rest through the integration engine:

![Inside an NHS Trust: Trust-wide systems at the top, clinical support services, then clinical departments at the base, with the systems each uses](images/distribution_trust_pyramid.svg)

Inside the Trust, the workflows are solved. The Trust integration engine joins the systems, and the Trust's
integration team defines every exchange, mostly as HL7 v2 messages. The PAS sends patient and encounter events (`ADT`)
to every system. Order comms sends pathology orders (`OML_O21`, IHE LTW) to the LIMS and radiology orders (`OMG_O19`,
IHE RAD-2) to the RIS, and results come back as `ORU_R01`. The RIS tells the PACS what has been scheduled
(`OMI_O23`, IHE RAD-4); many Trusts still use the older HL7 v2.3 `ORM_O01` for both radiology messages.
Letters and reports are filed in the EDMS as documents (`MDM_T02`), and EPMA sends medicines orders to pharmacy (`RDE_O11`), which records what it dispenses (`RDS_O13`). Pharmacy messages are less common,
because EPMA and pharmacy are often from one supplier and don't exchange HL7 between them. What isn't defined is the line out of the
Trust:

![Inside an NHS Trust the workflows are defined: the Trust integration engine joins the systems with HL7 v2 messages; the exchange with other organisations is often not defined](images/distribution_trust_mesh.svg)

**Inside primary care.** A GP practice has no integration engine of its own. Its GP clinical system connects to NHS
England's national services, and they are the middleware that reaches every other organisation. Referrals go to NHS
Trusts through e-RS, and discharge letters come back through MESH (Transfer of Care). Prescriptions go to community
pharmacy through EPS. Pathology results arrive through MESH (Pathology Messaging, moving to the Pathology FHIR API).
GP2GP moves the record when a patient registers with another practice, GP Connect lets other care providers view the
GP record, the NHS App and NHS login give patients access, and PDS provides demographics throughout. What isn't
national is the pathology order, which goes through local order comms agreed with the laboratory:

![Inside primary care: the GP clinical system uses NHS England national APIs as its middleware to reach other organisations; pathology orders go through local order comms](images/distribution_primary_mesh.svg)

**Systems in each care setting.** Which system types each type of organisation runs:

![Level 1: the systems in each care setting, from primary care to community-based support](images/distribution_systems_matrix.svg)

> **Note:** LIMS, RIS and PACS may move organisationally to ICS level. Where pathology and imaging networks run
> them for several Trusts, they serve secondary and tertiary care but are no longer the Trust's own systems (see [Level 2](02-DistributedIntegrationPatterns.md#level-2-integrated-care-system-ics)).


But organisations are not nested inside each other. The pyramid shows the scope of each level, not a structure
that contains the one below: an ICS doesn't own its Trusts' systems, and a region doesn't own its ICSs'. Each
organisation is run, funded and changed on its own, so they are far more decoupled than the systems inside any
one of them.

Between organisations, the nearest thing to the Trust's integration engine is a **Health Information Exchange (HIE)**,
a shared care record run at ICS or regional level. It defines how documents and data are shared. Most are built on
**IHE XDS** (and XCA between communities), such as One London, Lancashire and South Cumbria, and Cheshire and
Merseyside. The next generation adds **IHE MHD and data APIs**, such as the Yorkshire and Humber Care Record (YHCR)
and SIDeR in Somerset. Nationally, the National Record Locator (NRL) and IHE XCA play the same role.

Much of this is **hidden infrastructure**. Managers and projects describe products, not infrastructure: a shared
care record is announced by its name and its supplier, and perhaps one standard it uses, while the registries,
repositories, exchanges, feeds and APIs underneath are rarely written down. Most regions also run several patterns
side by side, each added when it was needed, and descriptions usually name only one of them, so each new project
risks building again what already exists.
[Chapter 2](02-DistributedIntegrationPatterns.md#the-hidden-infrastructure) names these patterns and shows which
regions use which, and Chapters [11](12-EnterpriseIntegrationInfrastructure.md) and
[17](18-DocumentAndDataSharingInfrastructure.md), at the ends of Parts 2 and 3, describe each one.

![The hidden infrastructure as an iceberg: above the waterline, the infrastructure people name, the Trust Integration Engine, IHE XDS and the shared care record; below it, the infrastructure patterns (Trust Integration Engine, Enterprise Document Sharing, Cross-Community Document Sharing, Topics Broker (Pub/Sub), Health Information Exchange, Regional Orchestration Exchange and a mesh of ROXes) and what joins them: the Master Patient Index, FHIR APIs, feeds, orders and results, links between regions and data sharing agreements](images/hidden_infrastructure.svg)

Pathology and imaging networks belong at this level too. As LIMS, RIS and PACS move out of individual Trusts to a
network serving several, the network becomes another organisation on the HIE, and the orders and reports between it
and each Trust become exchanges between organisations.

What the HIE doesn't define is the workflow. **Orders and reports between organisations are often not defined**: no
one organisation owns the exchange, so each pair agrees its own, if it is agreed at all: which messages, documents or
APIs, which standards, which identifiers close the loop, and how each finds the other. Each new partner means another
bilateral agreement. Inside a Trust, the integration team defines these exchanges. Between organisations, they can be
defined in the same way: NW Genomics added IHE LTW and Inter-Laboratory Workflow (ILW), carried as HL7 v2 `OML_O21`
and `ORU_R01` through its Regional Orchestration Exchange, on top of the existing sharing:

![Between organisations: a Health Information Exchange defines document and data sharing, but orders and reports are often not defined, except where, as NW Genomics did, IHE LTW and ILW are added](images/distribution_decoupled.svg)

That gap is what this handbook is about. [Chapter 2](02-DistributedIntegrationPatterns.md) looks at what each level holds,
and at the [health standards](02-DistributedIntegrationPatterns.md#health-standards-at-each-level) that can define the communication between organisations.

### Types of interoperability

The system types above, and the exchanges between them, call for different kinds of interoperability. Within an NHS
Trust the split is clear. The **operational** side is the Trust's systems doing the work of care: the EPR, order comms,
LIMS, RIS, PACS and EDMS, joined by the integration engine so that each order is placed, accepted and reported. That is
largely **software engineering**. The **analytical** side takes copies of the same data afterwards, into the Trust's
data warehouse for reporting and into national datasets. That is **data engineering**.

The same split repeats at each level. An ICS runs shared care records and shared pathology and imaging networks on the
operational side, and population health management on the analytical side. A region runs the genomics ROX and
Genomic LIMS, alongside Secure Data Environments for research. Nationally, services such as e-RS, EPS, GOMS and the
Single Patient Record sit on one side, and registries such as NDRS on the other:

![Operational and analytical at every level: workflows and sharing supported by software engineering, analytics by data engineering, from NHS Trust to national](images/distribution_interop_split.svg)

The two sides are joined only by copies, taken after the event. The
[Federated Data Platform](24-MonitoringNetworkPerformance.md#where-the-federated-data-platform-blurs-the-line) can
appear to blur the line, because its tools help staff plan and coordinate care. But supporting operations isn't the same
as running them: it works largely from copies, so it sits on the analytical side. EHR standards sit apart from both,
inside each application. In summary:

| Type | What it is about | Examples | Timing |
| --- | --- | --- | --- |
| **Software engineering** | **Workflow** between systems and organisations, such as orders and reports, and **data and document sharing** for direct care | HL7 v2, FHIR Messaging and REST APIs, IHE LTW, IHE XDS and XCA | As care happens: operational |
| **Data engineering** | **Data analytics**: copies of data moved into platforms for population health, planning, registries and research | Data pipelines, OMOP, registries (NDRS), the Federated Data Platform (FDP) | After the event: analytical |
| **EHR standards** | How an **application** captures and stores data: the record inside a system | openEHR archetypes, templates and compositions | Within the application |
{:.grid}

- **Software engineering** is the interoperability this handbook is about: the communication between systems and
  organisations that, between organisations, is often not defined. Workflow closes the loop on each order;
  sharing makes each organisation's records, documents and data available to the others.
- **Data engineering** works on what has already happened. It reuses the same data, but copies it out of the
  operational systems for analysis, so it has different needs: completeness and consistency over time, rather than
  the next step in a patient's care. See [The great divide](#the-great-divide-operational-or-analytical)
  and [Chapter 24](24-MonitoringNetworkPerformance.md#where-operational-ends-and-analytics-begins).
- **EHR standards** sit more naturally with applications than with interoperability. Templates and compositions
  usually define data capture: the forms, the record structure and what is stored. They can inform what an exchange
  carries, but they don't define the exchange itself: who sends what to whom, when, and how the loop is closed. See
  [Chapter 25: Health informatics models](25-InformaticsModels.md#2-health-informatics-models-archetype-template-composition).

## Where to start, by role

Workflow, data and document sharing, data engineering and EHR standards tend to be aimed at different readers, so the
handbook's [contents](README.md#contents) are grouped into parts the same way. Everyone should read the foundations:
this introduction, [Chapter 1](01-DiagnosticRailNetwork.md) (the railway analogy used throughout) and
[Chapter 2](02-DistributedIntegrationPatterns.md) (inside each level) and
[Chapter 3](03-ClinicalProcess.md) (the clinical process: two up), [Chapter 4](04-ClinicalPathways.md)
(clinical pathways, with cancer worked through: one up) and [Chapter 5](05-ProcessModels.md)
(analysis patterns: our own task) and [Chapter 6](06-Delivery.md) (delivery: how the analysis
becomes the work of Parts 2 to 5). Then:

| If you are | You are mostly interested in | Start with |
| --- | --- | --- |
| An integration engineer, or a LIMS or EPR supplier | **Workflow**: orders, reports and closed loops | [Chapter 5: Analysis Patterns](05-ProcessModels.md), [Chapter 7: Health Enterprise Integration Patterns](07-ImplementationPatterns.md), [Chapter 8: Core Data Model](08-CoreDataModel.md) |
| A laboratory or service manager | **Workflow**: where each order and specimen is | [Chapter 5: Analysis Patterns](05-ProcessModels.md), [Chapter 9: Events and Message Patterns](09-EventNotifications.md), [Chapter 11: Specimen Tracking](11-TrackingTheWagons.md) |
| In a shared care record or HIE team, or an ICS or national architect | **Data and document sharing** | [Chapter 13: API Implementation Patterns](13-APIImplementationPatterns.md), [Chapter 14: Shared Care Records and the SPR](14-SharedCareRecordsAndSPR.md), [Chapter 15: A Genomic Clinical Repository](15-GenomicClinicalRepository.md), [Chapter 16: EU Reports and the SPR](16-EUReportsAndSPR.md), [Chapter 17: Security Considerations](17-SecurityConsiderations.md) |
| A data engineer, analyst, or in performance, commissioning or research | **Data engineering and analytics** | [Chapter 19: Data Engineering](19-DataEngineering.md), [Chapter 20: Data Engineering Patterns](20-DataEngineeringPatterns.md), [Chapter 23: Terminology Patterns](23-TerminologyPatterns.md), then [Chapter 24: Monitoring Network Performance](24-MonitoringNetworkPerformance.md) |
| A business analyst | **Clinical process and pathways**: from the practitioner's cycle and NICE and GIRFT pathways to the process each system supports | [Chapter 3: The Clinical Process (ADPIE)](03-ClinicalProcess.md), [Chapter 4: Clinical Pathways](04-ClinicalPathways.md), [Chapter 5: Analysis Patterns](05-ProcessModels.md), then [Chapter 25: Informatics Models](25-InformaticsModels.md) |
| A clinical informatician or application developer | **EHR standards**: data capture in applications | [Chapter 25: Informatics Models](25-InformaticsModels.md), [Chapter 26: Diagnostic Informatics Models](26-OrderEntryForm.md), [Chapter 27: Health Record Informatics Models](27-HealthRecordModels.md), [Chapter 28: Cancer Record Informatics Models](28-CancerRecordModels.md) |
| An architect, or at NHS England | **All four**, and how they fit together | [Chapter 7: Health Enterprise Integration Patterns](07-ImplementationPatterns.md), [Chapter 17: Security Considerations](17-SecurityConsiderations.md), [Chapter 29: Informatics Issues for NHS England](29-InformaticsIssues.md), [Chapter 23: Terminology Patterns](23-TerminologyPatterns.md) |
{:.grid}

## Interoperability, the hard parts

Hard interoperability, like the problem it solves, is hard. Two laws of software architecture, and a third rule of
our own, frame the rest of the handbook.

### First law: everything in software architecture is a trade-off

*Fundamentals of Software Architecture* (Mark Richards and Neal Ford, O'Reilly, 2020) sets out two laws of software
architecture. The first is that **everything in software architecture is a trade-off**. If an architect thinks they
have found something that isn't a trade-off, they probably haven't found the trade-off yet.

In health interoperability, messaging against REST APIs, HL7 v2 against FHIR, and documents against discrete data are
all trade-offs. None of them is right everywhere.

### Second law: why is more important than how

The second law is that **why is more important than how**. A design can be copied; the reasons for it, the context and
the trade-offs that were weighed, are what make it right or wrong somewhere else.

Its sister book, *Software Architecture: The Hard Parts* (Neal Ford, Mark Richards, Pramod Sadalage and Zhamak
Dehghani, O'Reilly, 2021), names what goes wrong when the why is lost: the **out-of-context trap**. A decision that was
right in one place, for its reasons, is applied in another where those reasons don't hold. A national API designed for
one service becomes the pattern for every service; a FHIR REST approach from the US, or an openEHR golden record from
another health system, is adopted without the context that made it work there.

The same thing happens over time. A decision that was right when it was made carries on after its reason has gone, and
because only the how was recorded, nobody knows it is safe to change. The bowel cancer screening result is an example:
the test changed in 2019, and the message that carries the result was specified for the test before it
([Chapter 4](04-ClinicalPathways.md#an-example-the-test-changed-the-message-didnt)). The remedy is to
[record the why](06-Delivery.md#record-the-why), and what would end it.

The same book goes on to **avoiding snake oil and evangelism**. A technique sold as the answer, whatever the problem,
is snake oil. An architect who champions one tool everywhere has stopped analysing the trade-offs and started
evangelising.

Unfortunately, both are fundamental problems in health interoperability. A basic problem can quickly turn into a debate
about whether FHIR profiles or openEHR is the answer, whether FHIR replaces HL7 v2, or whether IHE XDS is the solution.
All of these are probably good ideas, and they should all be part of the design. But none of them is the whole answer.

### A third rule: grow the trees, and manage the garden

The third is our own rule, from the NHS rather than the books. **Technology can't be pushed directly from the centre.**
The NHS is made of independent organisations, each with its own systems, suppliers, budgets and timetables, so a
standard spreads by being adopted, not by being announced. Large trees have to be grown from small acorns: a standard
that works in one region, for one pathway, and is then taken up by the next.

What is certain is that **letting a thousand flowers bloom will fail if the garden isn't then managed**. NHSX quoted both
sides of that argument. In June 2019 its chief executive, Matthew Gould, was reported as saying NHSX's approach was to
"let a thousand flowers bloom", but according to clear rules and standards
([Digital Health](https://www.digitalhealth.net/2019/06/nhsx-ceo-weighs-in-on-nhs-digitalisation-projects/), June 2019).
NHSX's Director of Standards and Interoperability, Irina Bolychevsky, later set out the other side: letting a "thousand
flowers bloom" can lead to "thousands of different systems that do not speak to each other", and the answer is "for
clear, open standards to be set, effectively incentivised and enforced where appropriate"
([An introduction to standards and interoperability at NHSX](https://web.archive.org/web/20210930/https://www.nhsx.nhs.uk/blogs/an-introduction-to-standards-and-interoperability-at-nhsx/),
NHSX, 30 September 2021).

**This handbook's position is that, for diagnostics, those clear, open standards mostly don't exist, or are too weak to
manage the garden.** There is no national standard for the diagnostic closed loop: no national service for pathology or
radiology orders, and each national service covers a different part of the loop in a different way
([Chapter 29, 2.2](29-InformaticsIssues.md#22-what-each-national-service-covers)). National services are designed
service by service, with no shared model across them
([2.5](29-InformaticsIssues.md#25-national-services-are-designed-service-by-service)). There is no national content
standard for imaging or cellular pathology reports, and no area yet has a national, clinically assured report
([4.2](29-InformaticsIssues.md#42-diagnostic-standards-along-the-pathway)). Even where a standard exists, such as HL7
v2, the version a Trust's suppliers support limits what it can exchange
([2.4](29-InformaticsIssues.md#24-hl7-v2-versions)).

So the flowers have bloomed, and the garden hasn't been managed. The patterns in this handbook are the acorns: the NW
Genomics canonical model, built on IHE LTW and HL7 v2 and now extending beyond the North West
([2.7](29-InformaticsIssues.md#27-case-study-nw-genomics-canonical-model)), is one, and the standards it needs are set
out as recommendations to NHS England in [Chapter 29](29-InformaticsIssues.md).

An earlier acorn shows both how this can work and how it can stall. The author worked for NHS England, and with
INTEROPen, on the [Care Connect API](https://nhsconnect.github.io/CareConnectAPI/), which was adopted by several
regional shared care record systems. Care Connect was intended to be the UK's version of US Core: one FHIR API for
reading a patient's data, whoever the supplier. In the author's view, the
[HL7 Europe / IHE EU Health Data API](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/index.html) is the
current version of the same idea, in two parts:

- **[Document Exchange](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/document-exchange.html)**, which is
  IHE Mobile access to Health Documents (MHD): a modern, JSON based version of the IHE XDS SOAP and XML APIs that
  regional shared care records already use; and
- **[Resource Access](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/resource-access.html)**, which reads
  and searches individual resources, following HL7 International Patient Access (IPA), the international successor to
  US Core, and IHE QEDm.

In software applications, these two are the primary ways HL7 FHIR is implemented: for
[software engineering](#types-of-interoperability), document exchange and resource access are **default FHIR**. Data
engineering may take another view of FHIR, as profiles that act as
[data contracts](25-InformaticsModels.md#data-contracts), but an application developer meets FHIR first as these APIs.

Here the acorn exists, in Care Connect and in the regional shared care records that adopted it, and an international
standard has grown from the same idea. What is missing is the gardening: a national decision to adopt it, so that it
spreads rather than being reinvented service by service.

This introduction sets out why, and the patterns the rest of the handbook is built from.

![Interoperability: the hard parts. The golden record, against pipes and filters, topics and APIs](images/interop_hard_parts.svg)

## openEHR versus FHIR: the golden record

Take openEHR versus FHIR. The conversation often centres on a central repository for a region or a nation, built on
either openEHR or FHIR. Alongside it, the Composition is promoted as the core standard for the electronic patient
record.

At regional or national level, this often ignores the complex architecture that needs to be in place. The basic version
of the idea is:

```
EHR -> openEHR / FHIR profiles, or openEHR / FHIR Compositions -> Single Source of Truth EHR
```

In practice, the arrows in that picture are often CSV extracts and ETL (extract, transform, load) jobs: batch feeds
that copy data out of each system, reshape it and load it into the central store. They are quick to build, and they
are often the solution chosen. But they work in batches, after the event, and they carry data, not workflow.

This quickly fails. The golden record gives no account of how an order reaches a laboratory, how the requester learns
that a specimen was rejected, which organisation should receive a report, or what happens when the report is corrected.
It also assumes that every system can be moved onto one model. Those are the hard parts, and they are what the rest of
this handbook is about.

There is a structural reason too. Each Trust and GP practice is responsible for its own records, and buys, runs and
replaces its own systems. A physical, central single source of truth would have to replace those systems, or hold a copy
of what they contain. Replacing them would be very hard, and a copy isn't the source of truth: the source is still the
system the data came from. For this reason the Single Patient Record is more likely to succeed at sharing records than at
becoming one database.

### What people asking for openEHR are often asking for

Behind many requests for openEHR is a request for better **semantic data**: data whose meaning is recorded consistently
enough for any system to use. That is highly desirable, and they are right to want it. But asking for it through a new
record structure puts the standard in the wrong place, because the NHS isn't likely to change the record structure of every
EHR.

The practical route is probably to improve the **clinical coding** as the data moves, which may mean where HL7 v2 is
converted to FHIR. A conversion can map a local code to a standard one, but it can't add detail that was never recorded,
and the maps need clinical assurance and an owner. See [Chapter 23: Terminology Patterns](23-TerminologyPatterns.md).

<a id="operational-or-analytical"></a>

## The great divide: operational or analytical?

There is a second confusion underneath the golden record: between **operational** and **analytical** data.

| | Operational | Analytical |
|---|---|---|
| **Discipline** | Software engineering | Data engineering |
| **Purpose** | Running the service: orders, specimens, reports, the patient in front of you | Understanding the service afterwards: performance, planning, research |
| **When** | At the time of care, kept up to date as it happens | Afterwards, from copies, often loaded overnight |
| **Built from** | Messages, events and APIs between the systems of record | CSV extracts, ETL and bulk loads from those systems |
| **Examples** | Trust EPRs, LIMS, openEHR clinical repositories, regional shared care records, the NHS England Single Patient Record | The Federated Data Platform (FDP), NDRS, OMOP research databases |

Software engineering leans towards the operational side, and data engineering towards the analytical side. Both are
needed, but they solve different problems, and the tools of one are often offered as the answer to the other.

The Single Patient Record is operational in purpose, but it is likely to be approached from data engineering.

The Single Source of Truth EHR tends not to be an EHR at all. Fed by CSV extracts and ETL, a day or more behind, and with no workflow,
it isn't an operational record that a clinician can act on: it is an **analytic data platform**. That is a useful thing
to have, but it is not the record that runs the service.

The **Federated Data Platform** should be read the same way: it is an analytical platform, not an operational one. It
is the right place to ask "how has the network performed?" and "where are the blockages?", but not "where is this
patient's specimen now?" or "has this report reached the requester?". Those questions belong to the operational side:
the messages, events and APIs of this handbook, and the clinical repositories they feed.
[Chapter 24: Where operational ends and analytics begins](24-MonitoringNetworkPerformance.md#where-operational-ends-and-analytics-begins)
covers the distinction in detail.

### Why the divide matters

![The great divide, and what it could mean for the Single Patient Record: operational on one side, the patient in front of you, with events and APIs; analytical on the other, patterns across thousands, with data pipelines; an unfinished bridge between them](images/great_divide.png)

Zhamak Dehghani calls this **the great divide of data**. Little has been done to bridge it in the NHS. If data
engineering leads the Single Patient Record without software engineering, four problems are likely:

- **War and Peace.** Everything is collected, when a GP often needs a clear summary.
- **Rebuilding what exists.** Events and APIs are already well established on the operational side, but may not be
  visible from the analytical side.
- **Push back on pipelines.** Suppliers that already offer APIs are asked for data pipelines as well.
- **Very small teams.** The work falls on Trust integration teams, which can be one or two people.

Data mesh is potentially a way to bridge the divide: those who create the data own it, and share it through an agreed
data contract. See [Chapter 20: The great divide of data](20-DataEngineeringPatterns.md#the-great-divide-of-data).

## Pipes and filters, plus queues

From the 1990s onwards, health architecture adopted a scalable answer to this, built on **event messages** and
**document messages**, usually HL7 v2. In software architecture terms this is **pipes and filters**: each message
passes along a pipe, often through a queue, and each filter on the way does one job, such as validating, translating,
routing or enriching it. Many organisations put a Trust integration engine at the centre of this.

```
EHR A -> messaging, pipes and filters (queues) -> EHR 1 / 2 / 3
```

IHE then published several profiles for closed-loop orders and referrals built on this style:

- **Laboratory Testing Workflow (LTW)** and **Inter-Laboratory Workflow (ILW)**: orders, results and work sent to
  another laboratory (see [Chapter 5](05-ProcessModels.md)).
- **Radiology Scheduled Workflow (RAD)**: imaging orders and reports.
- **360 Exchange Closed Loop Referral (360X)**: referrals and their status.

FHIR is often presented as replacing messaging with RESTful APIs. FHIR is strong on APIs, but it is less well defined
in this area. It has some improvements, such as FHIR Subscription, but it isn't yet strong at supporting pipes and
filters, so FHIR has no ready-made equivalent. The chapters on
[implementation patterns](07-ImplementationPatterns.md) and [event notifications](09-EventNotifications.md) show how the
NW Genomics integration engine fills that gap with the
[Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/).

Sending openEHR archetypes, FHIR profiles or Compositions between systems as the integration contract is, technically,
an anti-pattern. Archetypes and profiles define what the data means; messages and events carry it from one system to
the next. Pipes and filters is the more modern approach to the second job, not the older one.

## Topics and publish-subscribe

Topics and publish-subscribe focus on moving **events** around the system, not documents, and so not Compositions
either. A system announces that something has happened on a topic, and every system that has subscribed to that topic
hears it.

```
EHR B -> topics -> EHR 1 / 2 / 3
```

NHS England's Multicast Notification Service (MNS) and FHIR topic-based subscriptions are examples. See
[Chapter 9: Events and Message Patterns](09-EventNotifications.md) and
[Chapter 10: Subscriptions](10-DirectoryServicesAndRouting.md#subscriptions-the-receiver-decides).

## Sharing data and documents through APIs

IHE XDS was probably the first widely used API standard for sharing health records: a registry and repository from
which any organisation can find and retrieve another's documents. FHIR RESTful extended this from documents to data,
for example in US Core and the EU Health Data API. With an API, the data stays where it is held and is read when it is
needed. See [Chapter 14: Shared Care Records and the SPR](14-SharedCareRecordsAndSPR.md) and
[Chapter 15: A Genomic Clinical Repository](15-GenomicClinicalRepository.md).

## The Composition comes last

Each of the three patterns can feed a Composition:

- **Events** can be used to build Compositions.
- **Document messages** can form the basis of a Composition.
- **APIs** can be used to assemble Compositions.

Events can also tell people that data has been shared.

Saying that the answer is a Composition is putting the cart before the horse. The Composition is a valuable output,
as the EU Laboratory and Imaging Reports in [Chapter 16](16-EUReportsAndSPR.md) show, but it is built from the
workflow, the events and the APIs, not a substitute for them. [Chapter 25: Informatics
Models](25-InformaticsModels.md) shows where each kind of model belongs.

### The hidden plumbing of the Single Patient Record

Most of the attention goes to what clinicians and patients will see. Much of the work is in the plumbing behind it, and
there are two common routes to the same FHIR Document:

- **HL7 v2 messages.** Most Trust systems already send reports as `ORU_R01`. An integration engine maps the segments to
  FHIR, improves the coding and assembles the document
  (see [Chapter 14](14-SharedCareRecordsAndSPR.md#assembling-the-document-from-the-wagons)). HL7 v2 is likely to remain a
  major part of the infrastructure, especially in secondary care.
- **A FHIR API direct from the EPR**, such as the EU Health Data API. The data is read when it is needed, rather than sent,
  and is then assembled into the same kind of document.

![Two routes to the same document: HL7 v2 messages through an integration engine, or a FHIR API direct from the EPR, with events and shared data contracts](images/spr_two_routes.svg)

Either way, someone has to do the work. For HL7 v2 it has mostly fallen on NHS Trusts, not suppliers
([Chapter 29](29-InformaticsIssues.md#the-move-from-hl7-v2-to-fhir)). The API route would move more of it to EPR suppliers,
and the coding would have to be right in the EPR or its API. National plans need to say who does this work, and who pays
for it.

## Five layers, each with its own job

The types of interoperability and the three patterns fit together as layers. Each has its own job, and its own standards:

| Layer | Its job | Standards that fit | National examples |
| --- | --- | --- | --- |
| **Analytics** | Performance, planning and research, from copies, after the event | Data pipelines, OMOP | Federated Data Platform |
| **Sharing** (APIs) | Finding and reading documents and data when they are needed | IHE XDS, IHE MHD, FHIR REST | Single Patient Record |
| **Events** (topics) | Saying what has happened, to those who need to know | HL7 v2 `ADT`, FHIR Subscription | Multicast Notification Service (MNS) |
| **Workflow** (pipes and filters) | Moving the work: orders, acceptances, rejections and reports | HL7 v2, IHE LTW and ILW | e-RS, EPS |
| **Systems of record** | Capturing and holding the data | Each system's own model, such as openEHR | |
{:.grid}

![Five layers of interoperability: analytics, sharing, events, workflow and systems of record, with the job of each, the standards that fit and national examples](images/interop_layers.svg)

A good standard in the wrong layer will disappoint, however sound it is. The first question about any standard or platform
is which layer the problem is in.

## Bringing it together

None of the three patterns works alone, and openEHR and FHIR profiles aren't left out of the design either. They
take a different role: they become the **data contracts** for the exchanges.

![Bringing it together: pipes and filters, topics and APIs, with openEHR and FHIR profiles as the data contracts](images/interop_together.svg)

- **Systems of record keep their own models.** The EHR, the LIMS and the RIS each store data in whatever form suits
  them. Nobody has to move onto a central model first.
- **Messages carry the work.** Orders and reports pass through queues and an integration engine (pipes and filters),
  which route, translate and enrich them.
- **Events say what happened.** Systems announce events on topics, and whoever has subscribed hears them.
- **APIs share the data.** Data stays where it is held, and is read through an API when it is needed.
- **The data contracts are shared across all three.** openEHR archetypes and templates say what the data means. FHIR
  profiles, and HL7 v2 conformance where messages are still HL7 v2, say how each exchange carries it. Every message,
  event and resource conforms to a contract, whichever pattern carries it.
- **The Composition is assembled last.** A shared care record or the Single Patient Record hears the same messages
  and events as any other receiver, and queries the APIs, to build its Compositions.

The contract is shared; the exchanges differ. openEHR and FHIR profiles define what is exchanged, not where it is
stored. See [Chapter 25: Data Contracts](25-InformaticsModels.md#data-contracts) and
[Chapter 8: The data contract](08-CoreDataModel.md#the-data-contract).

## Summary: avoiding snake oil and evangelism

The NHS is large: about 200 NHS trusts and 6,200 GP practices, in 36 ICSs and 7 regions, each organisation made of its
own systems. We will struggle to automate across it unless we take that into account. No single system, standard or
repository will join it up. Interoperability has to be broken down into **components and modules**, each with its own
job, joined by defined interfaces.

**Two national categories, and neither covers clinical workflow.** At a high level, what is being built nationally
falls into two categories:

- the **Single Patient Record**, which aims to provide data and document sharing across the NHS, and is believed to
  include the National Record Locator (NRL), the Unified Genomic Record (UGR), the Patient Data Manager (PDM) and the
  National Imaging Registry (NIR). These are a **hybrid** of centralised and distributed: the PDM holds data centrally, the
  NRL holds pointers to documents, many of them kept elsewhere, and the NIR passes a query on to the imaging networks. The
  usual term for the distributed parts is federated, but that is easily confused with the Federated Data Platform; and
- **analytics stores**, such as the National Disease Registration Service (NDRS) and the Federated Data Platform (FDP).

Neither covers **clinical workflow**: the orders, acceptances, rejections and reports that move a patient's care from
one organisation to the next.

**Modularisation already exists.** Implementation, especially within NHS Trusts, is already modular: the EPR, LIMS, RIS,
PACS and EDMS are separate systems, joined by the Trust integration engine, and clinical workflow interactions using
HL7 v2 are well established. ICSs and regions are following the same modularisation, using international open
standards: IHE XDS and MHD for shared care records, and IHE LTW and ILW for genomic orders and reports. That is a
foundation to build on, not to replace.

There are, however, four high-level issues.

1. **Two canonical data models.** The NHS Canonical Data Model (CDM) is presented as a model for operational use as
   well: NHS England describes it as supporting uses "from supporting direct care and the Single Patient Record to
   simplified reporting" ([NHS England Digital](https://digital.nhs.uk/data-and-information/nhs-data-architecture/canonical-data-model-cdm)).
   Given its context, as part of the National Data Architecture and implemented first in the FDP, it actually sits in
   **data engineering**. For clinical workflow it is less developed than the de facto model that already sits inside
   NHS Trusts and their suppliers: HL7 v2 and the IHE profiles, and the implementation guides built on them, such as
   the NW Genomics canonical model. In effect we have two canonical data models, one for data engineering and one for
   software engineering. See
   [Chapter 24: putting the contract in the wrong place](24-MonitoringNetworkPerformance.md#putting-the-contract-in-the-wrong-place).
2. **An architecture gap.** There is a gap between NHS Trusts, ICSs and regions on one side, and NHS England and
   primary care on the other. The former have gone down the route of **international open standards**: IHE, HL7 v2,
   FHIR and DICOM, with profiles that define whole interactions and workflows. The latter tend to focus on
   **lower-level standards**, primarily HL7 FHIR resources and profiles. Their priorities differ too. NHS Trusts and
   regions support clinical workflow and data sharing for clinicians first; the data comes second. NHS England may ask
   for semantic data first, which works with the handful of GP system suppliers, but not with the hundreds of systems
   in Trusts and laboratories. They also look at the problem differently. NHS England tends to focus on **systems**:
   a national service, its API and its data. NHS Trusts and regions tend to focus on the **interactions between
   contexts**: who orders, who accepts and who reports, across organisational boundaries. In effect, they are
   following Domain Driven Design, where each organisation or service is a
   [bounded context](05-ProcessModels.md#bounded-context) with its own model, and what is standardised is the
   exchange between them.
3. **The right standard in the wrong context.** This is about context too. FHIR profiles or openEHR archetypes, and
   FHIR or openEHR Compositions, targeted at the wrong context will look like snake oil and evangelism, however sound
   they are. This isn't new: it happened with HL7 v3, and over the last two decades several national projects have
   effectively failed when it occurred. Two examples, in the author's view:

   - **Transfer of Care.** The theory behind it is sound, and very similar to the
     [HL7 Europe Hospital Discharge Report](https://build.fhir.org/ig/hl7-eu/hdr/en/) (see
     [Chapter 27](27-HealthRecordModels.md#the-eu-hospital-discharge-report)). The problem was where it was placed: in a
     messaging exchange, which most NHS Trusts would solve with HL7 v2 `MDM_T02` or `ORU_R01`, probably with the
     report as a PDF. A messaging exchange has limited reuse, and Kettering XML was used instead. Had it been placed in
     the NRL, or in the regional shared care records, as a document every care setting can read, it would have had
     many more users.
   - **BaRS (Booking and Referral Standard).** Earlier attempts placed the wrong standard, a Composition, in the wrong
     place. The result is that a pre-HL7 v2 form of messaging has been adopted using FHIR, which is not compatible
     with HL7 v2. It may still be trying to follow the Composition approach, but that isn't clear. The HL7 v2
     (`OMG_O19`) and FHIR (Clinical Order Workflows) form of the same order is simple: a `ServiceRequest` (`ORC`) plus
     Ask At Order Entry questions (`OBX`; in FHIR, a `QuestionnaireResponse` and `Observation`s). In health
     informatics terms, the Ask At Order Entry questions are a
     [template](25-InformaticsModels.md#2-health-informatics-models-archetype-template-composition), carried inside the
     order (see [Chapter 26: Diagnostic Informatics Models](26-OrderEntryForm.md)).

   This is the second law again: the archetype, template or Composition may be right, but where and why it is used
   decides whether it is adopted. A Composition belongs where documents are shared and read, such as the NRL and
   shared care records. An order belongs in the workflow, with a template defining the questions asked when it is
   placed.
4. **Evangelism around FHIR and REST.** Social care asked for discharge event notifications, using HL7 v2 `ADT`.
   In the author's experience, NHS England rejected this because it wasn't FHIR and it was messaging. Yet the
   architectural pattern, an [Event Message](09-EventNotifications.md#10-event-message-notify-dont-send-the-document),
   was probably correct. HL7 v2 `ADT` is well supported by NHS Trusts, and converting it to FHIR and REST is relatively
   easy. The question should have been which pattern, not which technology.

   There is a real issue underneath, though: the NHS has two views of what an event message is.

   - **Most of the NHS** sees an event message as **event metadata plus the resource it is about**: in HL7 v2, `MSH`
     plus `PID` and `PV1`; in FHIR, a `MessageHeader` plus an `Encounter`. The event carries what the receiver needs.
   - **NHS England** is more focused on **document event messages**: the event points to a document, which the
     receiver then retrieves.

   Both are valid, and they suit different jobs ([Chapter 9: three kinds of announcement](09-EventNotifications.md#three-kinds-of-announcement-anemic-event-event-message-and-full-payload)).
   But a discharge notification to social care is the first kind, and treating every event as a pointer to a document
   turns a simple, well-supported exchange into a new national project.

This is the problem with evangelism and snake oil: a project can be muddled before it has even started. If the first
decision is "openEHR or FHIR?" or "which repository?", the questions that decide whether the service works, such as who
orders, who accepts, who is told, and how each report finds its way back, go unasked.

This handbook starts from those questions instead. [Chapter 1](01-DiagnosticRailNetwork.md) introduces them with a
railway analogy, and the later chapters show how each of the standards above has its place in the answer.
