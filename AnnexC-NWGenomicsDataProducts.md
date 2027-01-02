# Annex C: NW Genomics Interoperability, an Illustrative Example

*This annex is an illustrative example for [Chapter 20: Data Engineering Patterns](20-DataEngineeringPatterns.md)
and [Chapter 28: Cancer Record Informatics Models](28-CancerRecordModels.md).*

<div class="alert alert-warning" role="alert">
<b>Illustrative example, early draft.</b> This example shows how one regional genomic laboratory
service has followed the patterns in <a href="20-DataEngineeringPatterns.html">Chapter 20</a> and
<a href="28-CancerRecordModels.html">Chapter 28</a>, and how it reaches the Trusts, the shared care records and NHS England's Genomics Order
Management Service (GOMS), Unified Genomic Record (UGR) and Single Patient Record (SPR). It starts
with the basic data flows, which most readers will recognise, then moves into engineering.
</div>

## The organisations

Two organisations are involved, and they are easily confused, because one is part of the other:

| Organisation | What it is | Its data |
|---|---|---|
| **NW Genomics** (the NW Genomic Medicine Service Alliance, NW GMSA) | Formed in April 2026. Like the other six GMSAs, it is not an independent entity: it is part of its host NHS Trust, Manchester University NHS Foundation Trust (MFT), but acts as a separate entity, a logical separation of concerns. Referrals go to NW Genomics, not to MFT, and its data is not stored in MFT's Epic EHR. It runs the genomic laboratory service, and funds clinical leadership (such as regional medical directors, chief pharmacists and lead nurses), project management, education, and local transformation projects that embed genomics in everyday hospital and primary care pathways | The genomic orders, results and reports for the region |
| **MFT** | The NHS Trust that hosts NW Genomics, with its own EHR (Epic), laboratories and other clinical systems | Its own patient record. For genomic testing it is one of the Trusts that order tests and receive reports |
{:.grid}

**In DDD terms, NW Genomics is a bounded context inside MFT, not a department of its EHR.** MFT is
one organisation that spans several [subdomains](05-ProcessModels.md#subdomain), such as care
coordination (its Epic EHR), its own laboratories and imaging. Genomic testing is another
subdomain, and NW Genomics is its [bounded context](05-ProcessModels.md#bounded-context): it has
its own model, its own language (test directory codes, variants, genomic reports), its own systems
and its own data. The "separate entity" is that boundary:

- **Referrals cross the boundary.** They go to NW Genomics, not to MFT. MFT's clinicians order
  genomic tests across the same boundary as clinicians in any other Trust.
- **The data stays on its own side.** Genomic data is not stored in MFT's Epic EHR. What MFT's
  record receives is the report, as any ordering Trust does.
- **What crosses is agreed in a [Published Language](05-ProcessModels.md#bounded-context):** the
  NW Genomics Implementation Guide, based on IHE LTW, the same for MFT as for every other Trust.

So the boundary follows the domain, not the organisation: MFT and NW Genomics are one organisation
but two bounded contexts, and NW Genomics and the other Trusts' laboratories belong to the same
kind of context, whichever organisation hosts them.

**NW Genomics has no EHR.** Its systems are laboratory systems: several LIMS, with iGene as the
master LIMS, analysers and data processing, a message broker, an operational data platform and a
data warehouse. *To write: the full list of
systems.*

## The basic data flows

NW Genomics has three basic data flows today, two operational and one analytical, either side of the
[great divide](20-DataEngineeringPatterns.md#the-great-divide-of-data):

- **Orders in (operational plane).** Requesters, the NHS Trusts, send Genomic Test Requests to the
  LIMS.
- **Reports out (operational plane).** The LIMS sends reports back to the Requesters.
- **Statistics (analytical plane).** Data from the LIMS is extracted to a data warehouse, and
  statistical reports are sent to NHS England, in the format set by NHS England's
  [Genomics testing reporting specification](https://www.england.nhs.uk/publication/genomics-testing-reporting-specification/)
  (version 8, May 2025).

These are the same basic flows as an NHS Trust's: orders and reports on the operational plane, and
extracts on the analytical plane. NHS England's flows today are primarily **analytical**, to
systems such as the National Disease Registration Service (NDRS) or the Federated Data Platform
(FDP) ([Chapter 24](24-MonitoringNetworkPerformance.md)). The UGR, the SPR and GOMS are different:
they bring NHS England onto the **operational** plane, as a consumer of reports and a broker of
orders.

> **Two kinds of "report".** The same word is used on both planes, and they are different things:
>
> | | Genomic test report | Genomics testing reporting |
> |---|---|---|
> | **Plane** | Operational | Analytical |
> | **What it is** | The clinical result for one patient, authorised by the laboratory | Genomic testing data, in a uniform format, for commissioners |
> | **Who reads it** | The Requester's clinicians; later, through the UGR and SPR, any clinician caring for the patient | NHS England commissioners and analysts |
> | **Defined by** | The report layout and FHIR profiles (GOMS, the UGR, the NW Genomics IG) | The [Genomics testing reporting specification](https://www.england.nhs.uk/publication/genomics-testing-reporting-specification/) |
> | **Comes from** | The LIMS, through the message broker | The data warehouse |
>
> In this example, "report" means the genomic test report unless it says otherwise. The same
> words meaning different things on each plane is a theme of
> [Chapter 24: same railway, different words](24-MonitoringNetworkPerformance.md#same-railway-different-words).

Electronic orders and reports pass between the Requesters and the LIMS through a **message
broker**, more commonly known as the **Regional Integration Engine** (RIE; the
[ROX](07-ImplementationPatterns.md) in this handbook): a
separate instance of MFT's Trust integration engine. This is the bounded context again, this time
in the infrastructure. NW Genomics uses the same integration product as MFT, but its own instance,
so its messages, mappings and data stay on its own side of the boundary.

**The message broker hides NW Genomics' internal structure from the NHS Trusts.** The Trusts are
NW Genomics' primary data consumers. They see one standardised interface, HL7 v2 messaging or FHIR,
whichever LIMS, laboratory or site does the work behind it. In DDD terms the message broker is an
[Open Host Service](25-InformaticsModels.md#data-contracts) speaking a
[Published Language](05-ProcessModels.md#bounded-context).

![NW Genomics basic data flows: orders from NHS Trusts to the LIMS and reports back, through the message broker, a separate instance of MFT's integration engine; data extracted from the LIMS to a data warehouse, and statistical reports sent to NHS England](images/nw-genomics-data-flows.svg)

The terms used here (Requester, Genomic Test Request, EPR and LIMS) follow NHS England's
[Requirements Specification for NHS Genomics Order Management](https://digital.nhs.uk/binaries/content/assets/website-assets/corporate-information/directions-and-data-provision-notices/secretary-of-state-directions/nhs-genomic-medicine-services-directions-2026/genomics-order-management-requirements-specification-v1.0.pdf)
(GOMS).

## Status

<div class="alert alert-info" role="alert">
<b>Status, January 2027.</b>
<ul>
<li><b>Requesters:</b> Alder Hey, Liverpool Women's and MFT are using electronic workflows.</li>
<li><b>LIMS:</b> the iGene electronic workflow (from the Manchester GLH) is live. The StarLIMS
electronic workflow (from the Liverpool GLH) is in progress.</li>
<li><b>Services:</b> being reconfigured from location to test type. For example, Liverpool will
mostly handle pharmacogenomics.</li>
</ul>
</div>

The reconfiguration is the same idea as the bounded context: services organised by what they do,
the test type, rather than where they are. Because services can be reconfigured, electronic orders
may be diverted to the appropriate LIMS by the message broker, so the Requester doesn't need to
know which site does the test, and doesn't need to change when a service moves.

## From here: software engineering, data engineering and architecture

The sections above describe flows that most readers in the NHS will recognise. The rest of this
annex goes into software engineering, data engineering and architecture: what NW Genomics
publishes, where it is held, and how it reaches the Trusts, the shared care records and NHS
England.

## Our data products: following the cancer record model

Cancer is a significant part of NW Genomics' testing, so a cancer record is a good place to explain
its data products. The principles apply to the other high-level models too, such as the patient
summary ([Chapter 27](27-HealthRecordModels.md)).

[Chapter 28](28-CancerRecordModels.md#re-cutting-by-who-owns-the-data) takes the contents of a
cancer record, grouped as mCODE groups them, and colours each item by the bounded context that owns
it. NW Genomics has been following this model, in four ways:

![mCODE's six groups, with each item coloured by the bounded context that owns it: pathology, imaging, genomics, the clinical team and MDT, the treating teams, or patient administration. Only genomics has an operational model today](images/cancer-record-groups.svg)

**1. Separated by domain.** It owns one bounded context, the genomic laboratory (green):
the genomic report, the variants, their diagnostic and therapeutic implications, and tumour mutation
burden and microsatellite instability. These are its data products. The rest of the record belongs
to other contexts: pathology, imaging, the clinical team and MDT, the treating teams and patient
administration. It is also the only context with an operational plane model today, the NW Genomics
Implementation Guide, the operational plane model that
[Chapter 28](28-CancerRecordModels.md#one-operational-plane-per-bounded-context) recommends for each
context.

**2. Archetypes, aligned across three standards.** This is a major difference from a health
informatics perspective. NW Genomics' data products, its archetypes, are aligned at entity and
semantic level in openEHR, FHIR and HL7 v2. A reportable variant, for example, is the same concept,
with the same elements and codes, in each:

| Standard | The variant | Message or document |
|---|---|---|
| **openEHR** | [Genomic variant result](https://ckm.openehr.org/ckm/archetypes/1013.1.3759) archetype | Composition |
| **FHIR** | [HL7 Genomics Reporting](https://hl7.org/fhir/uv/genomics-reporting/) Variant profile | Genomic report (`DiagnosticReport`, FHIR Document) |
| **HL7 v2** | HL7 v2.5.1 Lab Results Interface (LRI), discrete genetic variant panel | `ORU_R01` |
{:.grid}

So a consumer can take the same data product in whichever standard its system uses, without losing
meaning in translation. Few other contexts in the diagram have this: their concepts are usually
defined differently, or only in one standard. See the NW Genomics Implementation Guide:
[reportable variant](https://nw-gmsa.github.io/en/StructureDefinition-GenomicTestReport.html#reportable-variant).

**3. International standards, with NHS additions.** All of NW Genomics'
data products are based on international standards. The main changes are additions: the
**workflow** (orders, status and reports, from IHE LTW) and **NHS data items** such as the Order
Placer Number, MRN, NHS Number and Account Number
([Annex A](AnnexA-IdentifiersAndCodes.md)).

**4. Openly published.** The result is openly published as a FHIR Implementation Guide. In data
mesh terms the guide is what makes the products
[**discoverable, addressable and self-describing**](20-DataEngineeringPatterns.md#2-data-as-a-product-published-to-a-contract);
building on international standards is what makes them **interoperable**, governed by standards
agreed outside the domain. In DDD terms it is a
[Published Language](05-ProcessModels.md#bounded-context).

## Where our data products go today

- **Operational plane: mostly as a PDF.** The data products are not often part of an EHR. In
  England only one provider can consume them as structured data at present, so most Requesters
  receive the PDF version of the report. The variants and implications reach the clinician, but
  as text to read, not data the EHR can use.
- **Analytical plane: mostly not at all.** The data products are not often found in analytical data
  stores. Central systems such as NDRS may contain an extract. *To confirm: whether NW Genomics
  produces that extract.*

So the products exist, with contracts, but most consumers take the composition, the PDF, rather
than the archetypes behind it: the data products are archetypes, not compositions
([Chapter 28: archetypes, not compositions](28-CancerRecordModels.md#one-operational-plane-per-bounded-context)).
The UGR Phase 2 and the SPR are the first national consumers that could take the structured data
products.


## The operational data platform

**Why: there is no EHR to hold the data products.** A Trust's EHR holds its patient record, and the
reports it receives. NW Genomics has no EHR, and the LIMS is not enough on its own. The LIMS holds
the orders, the laboratory workflow and the report, but the **analysers and data processing**
(sequencing, bioinformatics pipelines and decision support) produce entities, such as the
reportable variants, that are often not held in the LIMS. The data products need somewhere to live
on the operational plane: that is the **operational data platform**.

It is operational, not analytical. It holds the current data products for patients on the pathway,
to be queried and published while they are needed, as
[Chapter 15: an operational yard, not a clearing house](15-GenomicClinicalRepository.md#an-operational-yard-not-a-clearing-house)
describes. The data warehouse remains the analytical store.

**How it is populated: message flows into an aggregate.** Everything goes through the message
broker, the analysers and data processing included. Orders, status updates, results and reports
flow as messages, much like event streams:

- **Workflow between the Trusts and the LIMS:** Genomic Test Requests, status updates and reports.
- **The analysers and data processing:** the results the LIMS doesn't hold, such as the reportable
  variants.

Each message is a domain event that carries its own state, not just a notification that something
changed: **event-carried state transfer**. The message broker does two things with it, in
Enterprise Integration Patterns terms. A **Message Dispatcher** sends a copy of each message to the
operational data platform without disturbing the flow to its destination. An **Aggregator**
combines related messages, using the shared identifiers (Order Placer Number, Filler Order Number,
NHS Number, MRN and Account Number, see [Annex A](AnnexA-IdentifiersAndCodes.md)) as correlation
identifiers.

The result, for each Genomic Test Request, is a **DDD aggregate**: the request and everything
attached to it (the specimen, the status, the results from the analysers and the report), held
together as one unit. No single message carries the whole picture; the aggregate is assembled from
all of them
([Chapter 25: assembling the aggregate from many messages](25-InformaticsModels.md#assembling-the-aggregate-from-many-messages)).
Strictly, in DDD, an aggregate is owned and changed by one bounded context. What the platform holds
is a **read model** of that aggregate, a projection of the messages, so the systems that produce
each part, the LIMS and the analysers, remain its systems of record. The platform then holds the
complete data products, to the NW Genomics Implementation Guide's profiles, whichever system
produced each part.

![The operational data platform: requests, status updates, results and reports pass through the message broker, between the NHS Trusts, the LIMS and the analysers and data processing; the message broker copies each message to the platform, which assembles one aggregate per Genomic Test Request; the message broker publishes the data products to the shared care records (MDM_T02, IHE MHD) and to NHS England's UGR (a FHIR Document)](images/nw-genomics-operational-data-platform.svg)

## Adding GOMS

NHS England's Genomics Order Management Service (GOMS) has three parts: a **Central Broker**, which
orchestrates Genomic Test Requests and test and sample status updates across organisational
boundaries; a **Genomic Test Order Portal** (the Web Portal), for Requesters whose local systems
can't order electronically; and EPRs and LIMS connected to the Central Broker
([GOMS requirements specification](https://digital.nhs.uk/binaries/content/assets/website-assets/corporate-information/directions-and-data-provision-notices/secretary-of-state-directions/nhs-genomic-medicine-services-directions-2026/genomics-order-management-requirements-specification-v1.0.pdf)).

**GOMS's view: all orders go via the Central Broker.** NW Genomics takes a different approach:

- **Within the region, every test goes to our LIMS first.** This is for operational reasons: the
  laboratory receives, checks and routes every request itself, and the message broker can divert it
  to the right LIMS as services are reconfigured ([Status](#status)).
- **The Web Portal as order comms.** NW Genomics has no order comms product of its own to offer
  Requesters whose systems can't order electronically. The GOMS Web Portal can fill that gap.
- **The Central Broker for out-of-area orders and reports.** Orders from outside the region, and
  their reports, can use the Central Broker, connected through the message broker, the one place
  NW Genomics' LIMS meet the outside world.

![Adding GOMS: Requesters in the region with order comms send orders directly to the message broker and the LIMS, not via the Central Broker; Requesters without order comms use the GOMS Web Portal, whose orders reach the message broker through the Central Broker; out-of-area Requesters and laboratories exchange orders and reports through the Central Broker](images/nw-genomics-goms.svg)

In DDD terms the Central Broker is another bounded context, NHS England's. The message broker sits
on the boundary between it and NW Genomics, translating where the two models differ, so neither
the Trusts' interface nor the LIMS has to change.

## Shared care records

NW Genomics also sends its reports to the regional and ICS shared care records
([Chapter 14](14-SharedCareRecordsAndSPR.md)):

- **Initially as HL7 v2 `MDM_T02`**, a document notification with its content: the report as a
  document.
- **Moving to FHIR, IHE MHD**, for the more advanced data products
  ([Chapter 18: MHD adds a FHIR API](18-DocumentAndDataSharingInfrastructure.md#modernising-xds-mhd-adds-a-fhir-api)).

![Shared care records: the LIMS sends the report (ORU_R01) through the message broker to the Requesters and, today as HL7 v2 MDM_T02, to the regional and ICS shared care records; for the more advanced data products, drawn from the operational data platform, it is moving to FHIR, IHE MHD](images/nw-genomics-shared-care-records.svg)

## The UGR and the Single Patient Record

NHS England is asking for:

- **UGR Phase 1:** genomic reports shared as a PDF, found through the National Record Locator.
- **UGR Phase 2:** ctDNA and pharmacogenomic reports shared as a FHIR Document conforming to the
  HL7 Europe Laboratory Report, with the reportable variants as structured entries.
- **The SPR:** reports found through the National Record Locator and their data held by the Patient
  Data Manager, expected to follow the HL7 Europe report standards
  ([Chapter 16](16-EUReportsAndSPR.md)).

**The UGR will be fed from the operational data platform, triggered by the report.** When the LIMS
sends a report (`ORU_R01`) through the message broker, that triggers the publication: the report
and the results for that order are taken from the operational data platform, assembled into the
FHIR Document, and sent. The UGR doesn't need its own interface to any LIMS.

![The UGR: the LIMS report (ORU_R01) triggers publication; the message broker takes the report and the results for that order from the operational data platform, assembles the FHIR Document and sends it to UGR Phase 2; Phase 1 receives the report as a PDF, found through the NRL; the Single Patient Record follows later](images/nw-genomics-ugr.svg)

Detail: [UGR Delivery](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/UGRDelivery.md) and
[ctDNA UGR](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md).

## The approach, pattern by pattern

**1. Domain ownership: NW Genomics owns its bounded context, and is only a producer.** With no
EHR, NW Genomics doesn't hold a patient record. It owns the genomic orders, results and reports,
and it is the only place their quality can be fixed. Because it is a bounded context of its own,
and not part of MFT's EHR, it publishes to the UGR and the SPR for itself, for the whole region,
rather than through any one Trust's record. This is the
[IHE split](20-DataEngineeringPatterns.md#1-domain-ownership-the-source-owns-the-data) in practice: by domain, not by
organisation.

**2. Data as a product: NW Genomics already has data products.** What NW Genomics publishes to the
Trusts is already a set of data products, with contracts:

| Data mesh | Integration | FHIR | HL7 v2 |
|---|---|---|---|
| Data products | Canonical Data Model | Standard FHIR profiles ([NW Genomics Implementation Guide](https://nw-gmsa.github.io/en/)) | Standardised messaging ([HL7 v2.5.1](https://nw-gmsa.github.io/en/hl7v2.html), based on IHE LTW) |
{:.grid}

The same thing has several names, depending on who is describing it. Integration engineers call it
a **Canonical Data Model**: one model that every system connects to, rather than to each other
([Chapter 8: the Canonical Data Model](08-CoreDataModel.md#the-integration-pattern-why-the-other-patterns-stay-simple);
[Chapter 29, 2.7](29-InformaticsIssues.md#27-case-study-nw-genomics-canonical-model)). This is not
the FDP Canonical Data Model: NHS England uses the same term on the analytical plane, another word
shared by both planes, like "report".

The UGR and the SPR are new consumers of the same products, not new ones. They consume two:

- **The report**, as authorised in the LIMS and already sent to the ordering Trust (`ORU_R01`). For
  Phase 2 a second feed carries each report section as its own `OBX`, so the sections can fill the
  document.
- **The results**, such as the reportable variants.

The FHIR Document is then a **read model**, assembled from those products for the national
consumer, not a product of its own
([Chapter 28: archetypes, not compositions](28-CancerRecordModels.md#one-operational-plane-per-bounded-context)).
The contract is the NW Genomics
[Composition Genomic Report](https://nw-gmsa.github.io/en/StructureDefinition-Composition-GenomicReport.html),
built on the HL7 Europe Laboratory Report and HL7 Genomics Reporting. Its layout is a clinical
decision, and it changes every report, including those already sent to Trusts.

**3. Self-serve platform: one route out, whichever LIMS wrote the report.** Each LIMS shouldn't
build its own interface to the UGR, then another to the SPR, then the shared care records. The
message broker and the operational data platform are the platform: a report from the LIMS
triggers the publication, the platform supplies the data products, and the message broker sends
the document, as it already sends reports to the Requesters.

**4. Federated computational governance: three levels of rules.** National: the UGR and SPR
specifications and the National Genomic Test Directory. Regional: the NW Genomics Implementation
Guide. Local: each LIMS's report sections and codes, mapped to the regional sections. Each document
is validated against the profiles before it leaves the message broker.

## Open questions

*To write:*

- Which entities the operational data platform holds that the LIMS doesn't, system by system.
- Whether UGR Phase 1 and Phase 2, and the SPR, can share one publication route, or whether each
  needs its own.
- Who agrees the report layout: NW Genomics, the ordering Trusts' clinicians, or NHS
  England.
- What NW Genomics needs from its own products to monitor its transformation projects.
- Whether NW Genomics produces the extract that NDRS holds, or NDRS receives it another way.

## Further reading

- [Chapter 20: Data Engineering Patterns](20-DataEngineeringPatterns.md): domains, data products and contracts
- [Chapter 28: Cancer Record Informatics Models](28-CancerRecordModels.md): the cancer record, re-cut by bounded context
- [Chapter 16: EU Reports and the NHS England Single Patient Record](16-EUReportsAndSPR.md)
- [NW Genomics Implementation Guide](https://nw-gmsa.github.io/en/)
- [Requirements Specification for NHS Genomics Order Management](https://digital.nhs.uk/binaries/content/assets/website-assets/corporate-information/directions-and-data-provision-notices/secretary-of-state-directions/nhs-genomic-medicine-services-directions-2026/genomics-order-management-requirements-specification-v1.0.pdf)
- [Genomics testing reporting specification](https://www.england.nhs.uk/publication/genomics-testing-reporting-specification/)
