# Data Pipeline Patterns: Loading the Wagons

<div class="alert alert-danger" role="alert">
Draft chapter. This is for information and analysis purposes only and is not in active development.
</div>

Not every wagon starts at a station. Some freight arrives at the goods yard on a cart, in
whatever crates the sender had to hand, and has to be loaded onto wagons before it can travel
on the railway. The yard doesn't change the rails or the timetable. It repacks the freight so
it fits the wagons the railway already runs.

A diagnostic network has the same yard. A lot of diagnostic data doesn't start life as an HL7
v2 message or a FHIR resource. It starts as a **file**: a CSV export from a spreadsheet, a VCF
from a sequencing pipeline, or the spreadsheets NHS England publishes for the National Genomic
Test Directory. Before any of it can travel on the network, someone has to load it onto the
wagons described in [Chapter 8: Core Data Model](08-CoreDataModel.md).

That job sits between the two sides described in the
[Introduction](00-Introduction.md#types-of-interoperability). Reading, cleaning and mapping
files is what **data engineering** does every day. The wagons the data has to fit, the
profiles, messages and APIs, are what **software engineering** builds. A data pipeline that
ends in a FHIR resource is where the two meet.

This chapter first sets out the [data pipeline patterns](#data-pipeline-patterns): six ways data
moves into a store, or is read where it lives. It then follows three worked examples of the
first pattern, loading files, each a notebook you can read with its outputs:

| Notebook | The file | What it becomes |
|---|---|---|
| [03: an order from a CSV](notebooks/03-laboratory-order-from-csv.ipynb) | One row of a CSV of test orders | A laboratory order message, then HL7 v2 `OML_O21`, then a FHIR transaction |
| [05: test results from a VCF](notebooks/05-test-results-from-vcf.ipynb) | A GA4GH VCF from a sequencing pipeline | Genomic `variant` Observations in a Test Results message |
| [14: Test Directory CodeSystems](notebooks/14-national-genomic-test-directory-codesystems.ipynb) | NHS England's Test Directory spreadsheets | The CodeSystems and ConceptMaps in the FHIR Implementation Guide |

## Data pipeline patterns

The notebooks in this chapter load files. That is one way to move data, not the only one.

**The exchange is not a pipeline; the copy is.** An order or a report sent to a receiver who must
act on it is operational exchange
([Chapter 9](09-EventNotifications.md#three-kinds-of-message-command-event-and-document)), not a
pipeline. A **data pipeline** is any route that copies data into a store, whether the store is a
warehouse, an operational data platform or a read model, and whichever plane it sits on
([Chapter 20: the great divide of data](20-DataEngineeringPatterns.md#the-great-divide-of-data)).
Chapter 14 says the same in railway terms:
[messages move, depots keep](14-SharedCareRecordsAndSPR.md#messages-move-depots-keep).
Five patterns copy; the sixth, Query, is the alternative to copying:

| Pattern | How data moves | Timing | Typical target | Indicative standards |
|---|---|---|---| --- |
| [1. ETL / Data Exchange](#1-etl-extract-transform-load) | Extract, transform and load, in batches; includes ELT and bulk files | Batch | Data warehouse | CSV, FHIR Bulk Data (`$export`), MESH files |
| [2. Change Data Capture](#2-change-data-capture) | Changes copied from the source database's log | Near real time | Data platform, warehouse | Database-specific; no health standard |
| [3. Messaging](#3-messaging-command-event-and-document-messages) | Command, event and document messages: the exchange to the receiving system, and a copy to a store | Real time | Receiving system (exchange); operational data platform (copy) | HL7 v2, FHIR Messaging |
| [4. Event Streaming](#4-event-streaming-cqrs-and-projections) | A stream of events, projected into a read model | Real time | Operational read model (CQRS) | HL7 v2 or FHIR messages as events |
| [5. Document assembly](#5-document-assembly) | A document assembled from one report message, or from two or three stores | On demand or on an event | Regional or national document repository | FHIR Document, HL7 CDA |
| [6. Query](#6-query-read-it-where-it-lives) | Read through an API, not copied: the alternative to a pipeline. Sources: a system's API, a document repository, or an operational data platform | On demand | None: the consumer, clinical or analytical | FHIR REST, HL7 IPA, IHE QEDm, IHE XDS and MHD, SQL on FHIR, openEHR AQL |
{:.grid}

![Data pipeline patterns: ETL (data exchange) from source systems and files to a data warehouse; Change Data Capture from a source database to a data platform; Messaging, from a sending system to a receiving system such as the EHR (the exchange) and an operational data platform, FHIR or openEHR (the copy); Event Streaming from a message stream to a read model; Document assembly from one report message, or two or three stores, to a document repository; and Query, the alternative to a pipeline, where a consumer reads a source API (FHIR REST, IPA, QEDm), a document repository or an operational data platform (FHIR, SQL on FHIR or openEHR AQL), the last also by analytical consumers, and nothing is copied](images/data-pipeline-patterns.svg)

### 1. ETL: extract, transform, load

The basic construct for populating a **data warehouse**, also called **data exchange**: extract
from the source, transform to the warehouse's model, load in a batch, usually overnight. The steps are the same four as the
notebooks below.

- **ELT** is the same pattern in a different order: load the raw data first, then transform it
  inside the platform. Cloud data platforms tend to work this way. How the FDP is fed is in
  [Chapter 24](24-MonitoringNetworkPerformance.md#where-the-federated-data-platform-blurs-the-line).
- **Bulk and file transfer** is how many ETL pipelines extract: CSV and VCF files, FHIR Bulk Data
  `$export` (in effect a standard data pipeline, see
  [Chapter 20](20-DataEngineeringPatterns.md#the-great-divide-of-data)), or files sent over MESH. The
  notebooks in this chapter are examples.

In health, ETL feeds the **analytical plane**: registries, commissioning returns and
monitoring ([Chapter 24](24-MonitoringNetworkPerformance.md)). It is rarely real time.

### 2. Change Data Capture

**Change Data Capture (CDC)** copies each change from the source system's database log as it
happens, without waiting for a batch and without the source sending a message. It sits between
ETL and messaging: near real time, but reading the source's own tables, in the source's own model.

In health it is the option when a system has no message feed, or to keep a data platform close to
a LIMS or EPR database. The cost is coupling: the pipeline depends on the source's internal schema,
which can change with any upgrade, rather than on a published contract (see
[Chapter 24: putting the contract in the wrong place](24-MonitoringNetworkPerformance.md#putting-the-contract-in-the-wrong-place)).

### 3. Messaging: command, event and document messages

**Command, event and document messages** are common in health interoperability
([Chapter 9: three kinds of message](09-EventNotifications.md#three-kinds-of-message-command-event-and-document)).
An order is a command, an admission is an event, a report is a document. HL7 v2 is built this way:
each message is raised by a **trigger event**, so technically an HL7 v2 message is a collection of
events, each carrying the state of its segments.

What matters for a pipeline is how much each message carries. Chapter 9 names three styles
([Chapter 9: three kinds of announcement](09-EventNotifications.md#three-kinds-of-announcement-anemic-event-event-message-and-full-payload));
Martin Fowler's names for the same split are in brackets:

- **Notification only, an anemic event** (Fowler: *Event Notification*): "something changed, come
  and get it". The message carries little more than a reference, as NHS England's MNS does. It
  can't populate a store on its own: the receiver has to call back for the data.
- **Event message and full payload** (Fowler: *Event-Carried State Transfer*): the message carries
  the data, as HL7 v2 ADT, `OML_O21` and `ORU_R01` do. These can populate a data store directly.

So messaging has two destinations: the **receiving system**, such as the EHR, which acts on the
message, and an **operational data platform**, which keeps a copy. The messages themselves are
exchange, not a pipeline. The pipeline is the **copy**: the key point
for data engineers is that a copy of the messages can populate an **operational data platform
with real-time data**. A copy of each message, taken as it passes through the integration engine,
keeps the platform as current as the systems that sent it, without changing the exchange
([Chapter 15: every train leaves a copy in the yard](15-GenomicClinicalRepository.md#every-train-leaves-a-copy-in-the-yard)).
This is how the operational data platform in
[Annex C](AnnexC-NWGenomicsDataProducts.md#the-operational-data-platform) is populated. At the scale
of a health information exchange, the same pattern is a
[Centralised Clinical Repository](18-DocumentAndDataSharingInfrastructure.md#centralised-a-centralised-clinical-repository),
kept current by feeds from each data producer.

Feed the platform **events**, and let it work out what to store. A pipeline that writes to it
resource by resource, with FHIR RESTful `PUT`, `POST` and `PATCH`, has to keep every resource
right itself, in the right order, and repair it when a write fails: a system's internal job, not
a pipeline's
([Chapter 18: prefer event feeds to RESTful writes](18-DocumentAndDataSharingInfrastructure.md#centralised-a-centralised-clinical-repository)).

The same thing goes by other names in this handbook. Chapter 20 calls the idea an
[operational data lake](20-DataEngineeringPatterns.md#the-great-divide-of-data): the pipeline
becomes the event stream itself. Chapter 15 calls its example, the Genomic Clinical Repository, an
[operational data repository](15-GenomicClinicalRepository.md#an-operational-yard-not-a-clearing-house).
This chapter uses **operational data platform** throughout. The platform can be a **FHIR
repository**, like the Genomic Clinical Repository, or an **openEHR clinical data repository**,
which stores the same data as archetypes and templates
([Chapter 27](27-HealthRecordModels.md)). Either way it is fed by the same copy of the messages.

### 4. Event Streaming: CQRS and projections

**Event Streaming** treats the messages as a continuous stream, and builds a **projection** from
it: a read model, shaped for the questions it has to answer. This is **CQRS** (Command Query
Responsibility Segregation): the systems that accept commands, such as the LIMS, are separate from
the read models that answer queries.

In health the projection is often an **aggregate**: a Genomic Test Request with its specimen,
status, results and report, assembled from many messages using the shared identifiers
([Chapter 25: assembling the aggregate from many messages](25-InformaticsModels.md#assembling-the-aggregate-from-many-messages)).
Chapter 15 describes the same assembly in railway terms: the wagons sorted by the labels they
already carry, so the genomic record is
[assembled during the pathway](15-GenomicClinicalRepository.md#every-train-leaves-a-copy-in-the-yard).
If the events themselves are also kept as the source of truth, and the read model can be rebuilt
from them, that is **Event Sourcing**. Where CQRS and Event Sourcing sit in the move from messaging
to APIs is in
[Chapter 25: from document messaging to domain events and resource APIs](25-InformaticsModels.md#5-from-document-messaging-to-domain-events-and-resource-apis).

### 5. Document assembly

**Document assembly** builds a document, a FHIR `Composition` or a CDA document. It starts from
one of two places:

- **One report message.** The integration engine assembles the document in flight, mapping each
  segment of an `ORU_R01` to the document's header and sections
  ([Chapter 14: assembling the document from the wagons](14-SharedCareRecordsAndSPR.md#assembling-the-document-from-the-wagons)).
- **Two or three stores.** Where no single message carries everything, the document is assembled
  from the stores that hold the report, its results, and the patient and order details, such as
  the UGR fed from the operational data platform in
  [Annex C](AnnexC-NWGenomicsDataProducts.md#the-ugr-and-the-single-patient-record).

One report often feeds two patterns at once. Chapter 14 splits it at the
[depot gate](14-SharedCareRecordsAndSPR.md#unloading-at-the-depot-gate): the coded results are
copied into a data store (pattern 3), and the report as a whole is assembled into a document
(this pattern). A PDF sent with metadata, as in `MDM_T02`, needs no assembly: it is only wrapped.

It is usually used with **document repositories**, regional or national, such as shared care
records, the UGR and the SPR, fed with `MDM_T02`, XDS ITI-41 or MHD ITI-65
([Chapter 18: enterprise document sharing](18-DocumentAndDataSharingInfrastructure.md#typical-flows)): the Report Composition in
[Chapter 25's messaging and document repository model](25-InformaticsModels.md#messaging-and-document-repository-model).

It is not used for most data pipelines or messaging, unless it is populating a data store. The
document is a read model of the data products, assembled for a reader, not the products
themselves
([Chapter 28: archetypes, not compositions](28-CancerRecordModels.md#one-operational-plane-per-bounded-context)).
Don't confuse it with **API Composition** (pattern 6), which combines API calls, not documents.

The same assembly can feed a **message** as well as a document. In **message enrichment**, the
integration engine reads the operational data platform and adds the structured results to a report
message as it passes
([Chapter 15: picking up wagons](15-GenomicClinicalRepository.md#picking-up-wagons-message-enrichment)).

### 6. Query: read it where it lives

Not every consumer needs a copy. **Query** is not a pipeline but the alternative to one: it reads
the data where it lives, through an API, when it is needed. The same API can also start a
pipeline: reading it to keep a copy in a warehouse is ETL (pattern 1), with the API as its extract.
What makes it Query is that nothing is kept. Chapter 19 sets out the advantages of sourcing from
these APIs, and their limits: most are built for one patient at a time, and access for direct care
doesn't automatically permit secondary use
([Chapter 19: the main link](19-DataEngineering.md#the-main-link-data-and-document-apis)).
Query has three common sources:

- **A system's own API:** FHIR REST, HL7 IPA and IHE QEDm
  ([Chapter 5: query for existing data](05-ProcessModels.md#query-for-existing-data)), or an API
  Gateway and API Composition that combine several sources into one answer
  ([Chapter 13: API Composition](13-APIImplementationPatterns.md#3-api-composition-one-call-many-systems-one-result)).
  Across organisations the same idea is the federated health information exchange, which scatters
  one request to each EHR's API and gathers the answers
  ([Chapter 18](18-DocumentAndDataSharingInfrastructure.md#federated-the-hie-version-of-xca)).
- **A document repository:** the documents that Document assembly (pattern 5) put there, found and
  retrieved through IHE XDS or MHD
  ([Chapter 18](18-DocumentAndDataSharingInfrastructure.md#modernising-xds-mhd-adds-a-fhir-api)).
- **An operational data platform:** read by clinicians and applications through FHIR REST, or the
  openEHR REST API for an openEHR repository, and by **analytical consumers**, analysts and data
  scientists, through FHIR search and SQL on FHIR, or openEHR's Archetype Query Language (AQL). This
  is the [operational data lake](20-DataEngineeringPatterns.md#the-great-divide-of-data): one store,
  populated by the messaging copy, serving both planes.

Chapter 15's [queries on the wagons](15-GenomicClinicalRepository.md#queries-on-the-wagons) shows
all three for the Genomic Clinical Repository: queried directly inside the network, through the
Regional Genomic Document API for clinical systems, and in future through the Regional Genomic Data
API. As chapter 15 puts it, sending and asking are separated.

Chapter 25's [API and event model](25-InformaticsModels.md#api-and-event-model) shows Query as the
end state: each system exposes its own FHIR Query API, with no central copy.

Nothing is stored, so there is nothing to keep in step, but every query depends on the source at
the moment it is asked. The pipeline question is always the same: **copy it, or ask for it?**
Chapter 18 compares the two in full:
[federated or centralised?](18-DocumentAndDataSharingInfrastructure.md#federated-or-centralised)

## The same four steps every time

Each pipeline does the same four things, in the same order:

1. **Extract.** Read the file and pick out the values: a CSV row, a VCF data line, a
   spreadsheet column.
2. **Map.** Put each value in its place on a wagon: a column becomes `Patient.identifier`,
   a VCF field becomes an Observation component with a LOINC code, a spreadsheet row becomes
   a CodeSystem concept.
3. **Validate.** Check the result against the profile it claims to follow, before it goes
   anywhere.
4. **Load.** Send it on: as a message to the integration engine, as a transaction to a FHIR
   repository, or as a file into the Implementation Guide's source.

Data engineers will recognise this as extract, transform and load. The difference is the
target. An analytics pipeline loads into a warehouse table that the same team designed. These
pipelines load into **profiles and messages that other people designed**, and that other
systems will read. The profile is the contract, and step 3 is where the contract is checked
(see [Chapter 8: The data contract](08-CoreDataModel.md#the-data-contract)).

## An order from a CSV

[Notebook 03](notebooks/03-laboratory-order-from-csv.ipynb) takes one row of a CSV of ctDNA
test orders and builds a laboratory order, following the NW Genomics laboratory order
MessageDefinition.

- **Extract and map.** The row becomes the three resources at the heart of any order: the
  `Patient` (who the test is for), the `ServiceRequest` (the test being ordered) and the
  `Specimen` (the sample). A `MessageHeader` wraps them into a message, with the sender, the
  receiver and the event.
- **Validate.** Each resource is validated on its own, then the whole Bundle, before anything
  is sent.
- **Load.** The message is posted to the integration engine's `$process-message`, then
  converted to HL7 v2 `OML_O21`, because most Trust EPRs and laboratory systems still take
  orders in HL7 v2 (`MSH` from the `MessageHeader`, `PID` from the `Patient`, `ORC` and `OBR`
  from the `ServiceRequest`, `SPM` from the `Specimen`).

The notebook then shows the same order a second way. NHS England's Genomic Order Management
Service expects a FHIR **transaction** Bundle: a batch of REST operations, with no
`MessageHeader`. NW Genomics chose the **message** form because it carries the event and the
routing that the HL7 v2 conversion and the integration engine need, and because it holds
everything a transaction needs. Turning one into the other is mechanical: drop the
`MessageHeader`, and turn each remaining entry into a `POST`.

The data is the same in both. What differs is the exchange pattern: a message to be routed, or
a set of resources to be stored (see
[Chapter 9: Three kinds of message](09-EventNotifications.md#three-kinds-of-message-command-event-and-document)
and [Chapter 13: API Implementation Patterns](13-APIImplementationPatterns.md)). A pipeline
should load into whichever pattern the receiver uses, not choose one for it.

## Test results from a VCF

[Notebook 05](notebooks/05-test-results-from-vcf.ipynb) starts from a GA4GH VCF, the file a
sequencing and bioinformatics pipeline produces, and builds genomic `variant` Observations
following the HL7 Genomics Reporting Implementation Guide.

- **Extract.** The VCF header says what each field means. The notebook reads the header first,
  then the data rows.
- **Map.** Header fields are mapped to LOINC codes, and each variant row becomes a `variant`
  Observation, using lookup tables for the coded values.
- **Add the order.** A VCF knows nothing about the patient or the order. The notebook takes
  the patient, encounter and `ServiceRequest` from the matching HL7 v2 `ORU_R01` and builds
  the Observations again against the real patient, under an NW Genomics `DiagnosticReport`.

What comes out is a **Test Results** message (IHE LTW `LAB-5`), not a Laboratory Report
(`LAB-3`). The difference matters. Test results are the discrete values a machine or pipeline
produces. A laboratory report is the authorised, signed report a clinical scientist issues.
The notebook builds the first, with no PDF and no conclusion, because the VCF only contains
the first. [Notebook 06](notebooks/06-eu-laboratory-report-fhir-document.ipynb) then combines
these results with the narrative report into an EU Laboratory Report, the document NHS
England's Unified Genomic Record expects (see
[Chapter 16](16-EUReportsAndSPR.md)).

A pipeline must not invent what the file doesn't hold. If the source has no conclusion, the
FHIR has no conclusion.

## Reference data from spreadsheets

[Notebook 14](notebooks/14-national-genomic-test-directory-codesystems.ipynb) is a different
kind of pipeline. It doesn't load patient data. It loads **reference data**: the codes that
every order and report depends on.

NHS England publishes the National Genomic Test Directories as spreadsheets, and republishes
them as they change. The NW Genomics FHIR Implementation Guide carries three CodeSystems built
from them:

- **GenomicTestCode**: the legacy `R` and `M` test codes;
- **GenomicClinicalIndication**: the legacy clinical indication codes;
- **DigitalGenomicTestServices**: the new digital Test Directory codes, Test Packages (`TP`)
  and Genomic Tests (`GT`), which are replacing the legacy codes one clinical area at a time.

The notebook downloads the current spreadsheets, checks the CodeSystems against them,
regenerates the FHIR Shorthand source files, and builds ConceptMaps from the legacy codes to
the digital ones. It is written to be **rerun** each time NHS England publishes a new version,
not run once.

The lessons are the ones a data engineer would apply to any slowly changing reference table:

- **Additive, never destructive.** A code missing from the latest spreadsheet isn't deleted.
  Legacy codes that predate a directory's move to digital are kept, and checked against that
  directory's own list of the legacy codes it replaces, rather than assumed. Two retired codes
  were nearly dropped by an early version of the pipeline, and were caught and kept.
- **Provenance on every concept.** Each code carries properties from its source columns: its
  category, its specialist test group, its test method, and for digital tests the Test Package
  it belongs to.
- **Repeatable output.** A rerun on the same spreadsheets produces the same files, byte for
  byte, so a change in the output always means a change in the source.

Reference data is easy to overlook, because it isn't patient data. But every order carries a
test code and every report is matched against one, so a pipeline that refreshes it is part of
the network (see [Chapter 10](10-DirectoryServicesAndRouting.md) and
[Chapter 23: Terminology Patterns](23-TerminologyPatterns.md)).

## Where software and data engineering meet

| | Software engineering asks | Data engineering asks |
|---|---|---|
| **The target** | Which profile, message or API? | Which columns, and which table? |
| **Correctness** | Does it validate against the profile? | Is every row accounted for? |
| **Change** | Is the interface backwards compatible? | Can the load be rerun safely? |
| **History** | Which version of the message was sent? | Which version of the source was loaded? |

A good pipeline needs both sets of questions answered. The notebooks validate every resource
against its profile (the software engineering question), and they also rerun safely, keep
every code and never invent values (the data engineering ones).

## Summary

- Six data pipeline patterns: ETL (with ELT and bulk files), Change Data Capture, Messaging
  (command, event and document; anemic events, or messages that carry the data), Event
  Streaming (CQRS projections), Document assembly and Query. Messaging and event streaming
  populate operational stores in real time; ETL populates warehouses in batches.
- A lot of diagnostic data starts as files: CSVs, VCFs and spreadsheets. Loading it onto the
  network's wagons is a data pipeline: extract, map, validate, load.
- The target is a profile or message designed by someone else, so validation against the
  profile is the step that matters most. The profile is the data contract.
- Load into the exchange pattern the receiver uses: a message for routing, or a transaction
  for a repository. The data is the same.
- Don't invent what the source doesn't hold: a VCF gives test results, not a report.
- Reference data, such as the Test Directory, needs a pipeline too: repeatable, additive, and
  with provenance on every code.

## Worked examples

- [Notebook 03: Building a FHIR order message from a CSV](notebooks/03-laboratory-order-from-csv.ipynb)
- [Notebook 05: GA4GH VCF to FHIR Genomics Reporting](notebooks/05-test-results-from-vcf.ipynb)
- [Notebook 14: Refreshing the National Genomic Test Directory CodeSystems](notebooks/14-national-genomic-test-directory-codesystems.ipynb)

## Further reading

- [Chapter 8: Core Data Model](08-CoreDataModel.md): the wagons the pipelines load
- [Chapter 22: From Free Text to Coded Data](22-StructuredData.md): when the source is free text
- [Chapter 24: Monitoring Network Performance](24-MonitoringNetworkPerformance.md): where the
  data goes after the network
- [NW Genomics FHIR Implementation Guide](https://nw-gmsa.github.io/en/): the profiles and
  messages the pipelines load into
- [HL7 Genomics Reporting Implementation Guide](https://build.fhir.org/ig/HL7/genomics-reporting/)
- [NHS England National Genomic Test Directories](https://www.england.nhs.uk/publication/national-genomic-test-directories/)
