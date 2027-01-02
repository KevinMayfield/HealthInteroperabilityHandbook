# Data Engineering Patterns: Domains, Products and Contracts

<div class="alert alert-danger" role="alert">
Draft chapter. This is for information and analysis purposes only and is not in active development.
</div>

*This chapter is written for data engineers, and for the architects deciding how operational and analytical data
fit together.*

[Chapter 19](19-DataEngineering.md) showed that software engineering in health and data engineering are reaching the
same idea from opposite ends: **domains** that own their data, and **contracts** for what crosses between them.
Software engineers call it [Domain Driven Design](25-InformaticsModels.md#3-domain-driven-design-the-hidden-bridge).
Data engineers call it **data mesh**, from Zhamak Dehghani's
[Data Mesh Principles and Logical Architecture](https://martinfowler.com/articles/data-mesh-principles.html).

## The great divide of data

Dehghani starts from a divide. On one side is **operational data**: the systems that run the organisation, holding
current state and serving the applications that use them. On the other is **analytical data**: copies of the facts
over time, aggregated and joined for reports, planning, research and machine learning. Different people work on
each side, with different tools, and data crosses from one to the other through **data pipelines**: extract,
transform and load jobs. As the number of sources grows, the pipelines become a tangle that breaks easily, and the
analytical side is split again into lakes and warehouses.

![The two planes at a glance: applications and systems of record in the operational plane, using FHIR REST reads and events between systems; data pipelines across; analysts using SQL and data scientists using FHIR REST on the analytical store](images/data_planes_overview.svg)

In Dehghani's picture, analysts reach the analytical plane through **SQL**. When the analytical store is FHIR based,
such as a FHIR repository like the [Genomic Clinical Repository](15-GenomicClinicalRepository.md), **FHIR REST works
alongside SQL**: analysts keep SQL, increasingly through [SQL on FHIR](https://build.fhir.org/ig/FHIR/sql-on-fhir-v2/)
views, while data scientists and applications use FHIR search, read and Bulk export (`$export`) on the same data.
Applications in the operational plane use FHIR REST too, to read and search. What differs is **writing**. Between
systems, a change of state travels as an event; RESTful writes (`PUT`, `POST`, `PATCH`) belong inside a system,
between its own components ([Chapter 9: Messaging, REST and FHIR](09-EventNotifications.md#messaging-rest-and-fhir-what-replaces-what),
[Chapter 25: Domain Event = Resource](25-InformaticsModels.md#domain-event--resource)). So the same FHIR API can serve
both planes for reading, while the operational plane keeps its events.

![SQL and FHIR REST side by side: analysts use SQL and data scientists and applications use FHIR REST on the same FHIR-based store; between systems, a change of state is an event, not a REST write](images/sql_and_fhir_rest.svg)

**With real-time events, the lake can move across the divide.** A data lake is usually analytical: loaded overnight,
read later. But a FHIR repository fed by the network's events as they happen, holding the same resources the
messages carry, is current enough to use for care. It becomes an **operational data lake** and effectively moves
into the operational plane: clinicians and applications read it through FHIR REST while care is happening, and
analysts and data scientists read the same data through SQL and FHIR search. The
[Genomic Clinical Repository](15-GenomicClinicalRepository.md) is built this way: every train's wagons are unloaded
into the yard as they pass. The divide doesn't disappear, but the pipeline across it becomes the event stream itself,
and one store, to one contract, can serve both planes.

![The operational data lake, in one picture: the network's events feed one FHIR repository that straddles the divide; clinicians read it through FHIR REST for care now, analysts through SQL for analysis later](images/operational_data_lake_simple.svg)

![The operational data lake: before, an overnight ETL loads a lake in the analytical plane that clinicians can't use; after, the network's events feed a FHIR repository that straddles the divide, read by applications through FHIR REST and by analysts and data scientists through SQL and FHIR search](images/operational_data_lake.svg)

The NHS has the same divide, and this handbook spans it. Parts 1 to 3 are the **operational plane**; this part is
the **analytical plane**. The distinction that matters is **how data moves on each side**:

- **Within the operational plane, data moves as messages and APIs**, as care happens:
  [Command, Event and Document Messages](09-EventNotifications.md#three-kinds-of-message-command-event-and-document)
  (an order, a status change, a report) and FHIR REST and document APIs. Each message is built for one journey,
  to a receiver that must act on it.
- **From the operational plane to the analytical plane, data moves through data pipelines.** "Data pipeline" is the
  right term here, and only here. A pipeline copies the facts for people who will analyse them later; it is not how
  a Trust tells a laboratory what to do.

![The great divide: Command, Event and Document Messages and APIs within the operational plane; data pipelines across to the analytical plane; FHIR profiles as the data contract across both](images/data_planes_divide.svg)

Calling operational exchange a "pipeline", or treating an analytical extract as if it were a message, is where
projects go wrong: a discharge notification becomes a nightly extract, or a national return becomes a message
that no receiver acts on.

**The contract can cross the divide.** The FHIR profiles that are the contract for operational messages
([pattern 2](#2-data-as-a-product-published-to-a-contract)) can describe the same data on the analytical side too.
Used that way, they are a **Core Data Model across both planes**: the identifiers and codes keep their meaning as
the data crosses, and a pipeline that starts from the messages, events and APIs inherits them rather than
reconstructing them ([Chapter 8](08-CoreDataModel.md); for the naming, see
[Annex B: Which Canonical Data Model?](AnnexB-FDPCanonicalDataModel.md#which-canonical-data-model)).

**A gotcha: the standards don't sit neatly on one side.** HL7 has traditionally worked in the operational plane,
and HL7 v2 and the IHE profiles built on it still do: they are about events and workflow between systems, with
event support, `ADT` and order and result messages, at their core
([Chapter 9](09-EventNotifications.md)). Many FHIR Implementation Guides, though, lean towards data engineering:
they define data to be queried, extracted and reused. They model resources well, but events and workflow less so.
For example:

| Guide | What it is for |
|---|---|
| [FHIR Bulk Data Access](https://hl7.org/fhir/uv/bulkdata/) | Population-level extracts (`$export`) from a FHIR server: in effect, a standard data pipeline |
| [US Core](https://hl7.org/fhir/us/core/) | The data a US system must make available through its APIs, for access and reuse |
| [mCODE (minimal Common Oncology Data Elements)](https://hl7.org/fhir/us/mcode/) | A core set of cancer data elements, for analysis, registries and research |
| [Data Exchange for Quality Measures (DEQM)](https://hl7.org/fhir/us/davinci-deqm/) | Reporting the data behind quality measures |
| [Vulcan Real World Data](https://hl7.org/fhir/uv/vulcan-rwd/) | Using data from EHRs as real-world data for clinical research |
| [FHIR to OMOP](https://build.fhir.org/ig/HL7/fhir-omop-ig/en/) | Mapping FHIR resources into the OMOP Common Data Model: the analytical plane itself |
{:.grid}
 So "FHIR" on a project doesn't say which plane it serves: check whether a guide defines
messages and events between systems, or data for someone to read later. The contract can cross the divide, but
the operational side still needs the events.

Data mesh's answer to the divide is not to remove either plane, but to give each domain ownership of its data on
both sides, published as products to contracts. The four principles are the patterns of this chapter.

## Four principles, four patterns

This handbook leans towards data mesh, and data mesh depends on Domain Driven Design: its first principle is
domain ownership, and its domains are DDD's bounded contexts. This chapter takes the four data mesh principles in
turn, as patterns, and shows what each looks like on the diagnostic railway.

| Pattern | The data mesh principle | On the railway |
|---|---|---|
| [1. Domain Ownership](#1-domain-ownership-the-source-owns-the-data) | Data is owned by the domain that produces it | Domains follow IHE: laboratory, imaging and care coordination, each owning its own data |
| [2. Data as a Product](#2-data-as-a-product-published-to-a-contract) | Each domain publishes data that others can rely on, to a contract | Messages, events and APIs, to an openly published FHIR profile |
| [3. Self-Serve Data Platform](#3-self-serve-data-platform-shared-infrastructure-and-tooling) | Shared infrastructure, so each domain doesn't build its own | The ROX, FHIR repositories, terminology services, national services, and the IG toolchain |
| [4. Federated Computational Governance](#4-federated-computational-governance-shared-rules-checked-by-machine) | Shared rules, agreed federally and enforced automatically | UK Core, the NHS Data Dictionary and regional IGs, enforced by validation |
{:.grid}

![Data mesh on the railway: domains split as IHE splits them (laboratory, imaging and care coordination), each owning its operational systems and publishing data products to a contract; consumers read the products through events and APIs; a self-serve platform underneath and federated computational governance above](images/data_mesh_domains.svg)

## 1. Domain Ownership: the source owns the data

**The domain that produces the data owns it, and is responsible for it.** Each domain is the source of truth for its
own data, in its own model and its own words.

**Split the domains as IHE does, not by organisation.** IHE organises its profiles by clinical domain:
**laboratory** (IHE Pathology and Laboratory Medicine, PaLM), **imaging** (IHE Radiology), and **care coordination**
(IHE Patient Care Coordination, with IT Infrastructure for patients, encounters and documents). Care coordination
includes both secondary care (NHS Trust EPRs and PAS) and primary care (GP systems). One organisation usually spans
several domains: an NHS Trust has a laboratory, an imaging department and an EPR, and each belongs to a different
domain, with its own systems, data and standards. Splitting by organisation would put a Trust's LIMS and its EPR in
one domain, although they exchange orders and results with each other exactly as they do with another Trust's.
The IHE split also matches the contracts: IHE LTW for the laboratory, IHE Scheduled Workflow for imaging, and IHE PAM
and document sharing for care coordination.

This is Domain Driven Design's **bounded context** ([Chapter 5: Bounded Context](05-ProcessModels.md#bounded-context)).
What is standardised is the exchange between contexts, not the inside of each system. Neither the laboratory nor
the Trust redesigns its system around the other: they agree what crosses the boundary.

For data engineers, domain ownership has two consequences:

- **Quality is fixed at the source.** A missing code or a wrong identifier is the producing domain's to correct,
  in its own system. A pipeline that patches it downstream hides the fault from the only people who can fix it.
- **The domain is not always one organisation.** Some data is owned at more than one level. Terminology is the
  clearest case: the centre owns the standard, the region the shared implementation, and the laboratory its local
  codes and the sign-off of its own maps
  ([Chapter 23: Who owns what](23-TerminologyPatterns.md#who-owns-what-central-regional-and-local)).

## 2. Data as a Product: published to a contract

**Each domain publishes its data as a product that others can rely on, for consumers it may never meet.** A data
product has a contract: what it contains, how it is identified and coded, its quality rules, its version and its
owner. In data mesh the contract is part of the product, its interface. So **a data contract is how data is treated
as a product**: without one, the data is an extract.

On the railway the products are the messages, events and APIs each domain publishes
([Chapter 19: The main link](19-DataEngineering.md#the-main-link-data-and-document-apis)), and the contract is the
FHIR profile.

### Data contracts: FHIR profiles

This handbook uses **FHIR profiles as data contracts**, and you can start with
[Chapter 8: Core Data Model](08-CoreDataModel.md). It describes five "wagons" that appear in
every diagnostic exchange: the patient, the encounter (hospital spell), the service request (the
order), the specimen, and the diagnostic report.

A profile gives you what you would expect from a data contract:

| You'd expect | A FHIR profile gives you |
|---|---|
| Schema | The elements of a resource, their data types, and which are required (cardinality) |
| Keys | Typed identifiers: an NHS Number, a hospital number with the issuing Trust, a spell number, placer and filler order numbers |
| Reference data | Code bindings: which code system or value set each coded field must use |
| Quality rules | Constraints (invariants), and validation that checks every instance against them |
| Versioning | A published, versioned Implementation Guide |
| Ownership | A publisher, and the domains that agreed it |

Chapter 8 also describes how the contract was agreed: as a flat list of data items, first in
FHIR Questionnaires, which the chapter compares to a model in first normal form, before deciding
how the items are grouped into resources or HL7 v2 segments. It was agreed **between the
producer and the consumer**, the Trust placing the order and the laboratory filling it, the way
data mesh recommends (see
[Chapter 8: The data contract](08-CoreDataModel.md#the-data-contract)). The same contract is
carried in HL7 v2 and in FHIR, so it doesn't depend on the wire format.

**Publish the contract openly.** The regional contracts are public web
pages that anyone can read without an account or an agreement: the
[NW Genomics FHIR IG](https://nw-gmsa.github.io/en/), and the
[Interweave FHIR IG](https://fhir.interweavedigital.com/R4/index.html) published by the Trusts of Yorkshire &
Humberside and the North Midlands. A supplier, a new Trust or a data platform can read the contract, and
validate against it, before it joins. Data mesh asks the same of a data product: that it is **discoverable,
addressable and self-describing**. An openly published Implementation Guide is all three.

One rule follows, and it is the most important one for data engineers: **define the contract
where the data is created, not where it lands.** A field the source system doesn't send can't
be recovered reliably downstream. [Chapter 24](24-MonitoringNetworkPerformance.md#putting-the-contract-in-the-wrong-place)
gives the examples, such as clinical codes defined in an analytics model that no source system
sends.

### One contract on both sides of the divide

A data contract written as a FHIR profile isn't only for the operational plane. The same profile can be the target
of an analytical pipeline, so the contract is a **Core Data Model across both planes**
([The great divide of data](#the-great-divide-of-data)). The operational systems publish to it, and the analytical
side reads, stores and joins to it, without a second model to keep in step.

### openEHR: an influence on the contract, aimed at the system

openEHR archetypes and templates can influence a data contract, or form the basis of one: they are carefully
modelled, clinically reviewed definitions of the same content, and a FHIR profile or an HL7 v2 segment can be
derived from them ([Chapter 25: Health informatics models](25-InformaticsModels.md#2-health-informatics-models-archetype-template-composition)).
But openEHR is often aimed at something different: the **design of an individual system** in the operational plane,
how one EHR stores and captures its data. That is the inside of a domain, its bounded context. A data contract is
about what crosses **between** domains, and across the divide. Use openEHR models as a source for the contract,
not as a substitute for it.

### Contracts are agreed by the parties that exchange the data

The strongest contracts are agreed together. The
[NW Genomics FHIR IG](https://nw-gmsa.github.io/en/) and the
[Interweave FHIR IG](https://fhir.interweavedigital.com/R4/index.html) are published regional standards, each
worked out in conjunction with many NHS Trusts. A model written by one organisation, or inside one platform, is a
schema; a model agreed and published by the parties that exchange the data is a contract
([Annex B: Two regional FHIR IGs](AnnexB-FDPCanonicalDataModel.md#two-regional-fhir-igs-data-contracts-built-together)).

## 3. Self-Serve Data Platform: shared infrastructure and tooling

**Domains shouldn't each build their own infrastructure to publish and consume data products.** A platform team
provides the shared capabilities, so a domain can publish a product without becoming an infrastructure team.

**Are the FHIR IGs the platform?** Not quite. An Implementation Guide is the *contract* (pattern 2) and the shared
*rules* (pattern 4). The self-serve platform is what lets a domain meet that contract without building it all
itself:

| Platform capability | On the railway |
|---|---|
| Move data between domains | The [ROX](07-ImplementationPatterns.md), Trust integration engines, and national services such as MESH and MNS: no Trust builds its own network |
| Store and serve data | FHIR repositories, such as the [Genomic Clinical Repository](15-GenomicClinicalRepository.md), and shared care records |
| Translate codes | Terminology services ([Chapter 23: Terminology Service](23-TerminologyPatterns.md#pattern-4-terminology-service)) |
| Publish a contract | The FHIR IG toolchain: FHIR Shorthand (SUSHI) and the HL7 IG Publisher, which build a versioned, browsable IG from source |
| Check against the contract | FHIR validators, run by the publisher, by the integration engine, and by data pipelines ([Chapter 21](21-DataPipelines.md)) |
{:.grid}

The IG toolchain is the closest thing the NHS has to a self-serve platform for contracts. Any domain, a region,
a network or a national programme, can write its profiles in FHIR Shorthand and publish an IG in the same way,
with the same validation, without building tools of its own. The regional IGs in this handbook are built that way.

The gap is on the data side. Each FDP instance, warehouse and research platform still builds its own ingestion. A
self-serve platform would let it consume the domains' published products, through their APIs and events, rather
than build a feed for each source.

## 4. Federated Computational Governance: shared rules, checked by machine

**Some rules must be shared by every domain, so that products can be joined.** Data mesh makes these rules
*federated*, agreed by the domains and the centre together, and *computational*, enforced by software rather than
by review.

| Level | Sets | Examples |
|---|---|---|
| **National** | The rules every product shares | UK Core, the NHS Data Dictionary (identifiers and code sets), SNOMED CT, LOINC, dm+d, the National Genomic Test Directory |
| **Regional** | The rules for a group of domains that exchange data | The NW Genomics and Interweave IGs, regional terminology maps |
| **Local** | Its own data, within those rules | A Trust's or laboratory's local codes and its maps to the standard |
{:.grid}

**Computational** is the part that matters. A rule in a document is advice; a rule in a profile is checked every
time data crosses a boundary. Validation against the profile, with its cardinality, identifier types, code bindings
and invariants, is federated computational governance in practice.

The shared identifiers and codes are what make products joinable: they are the **join keys** between domains
([Chapter 19: A common root](19-DataEngineering.md#some-good-news-a-common-root),
[Annex A](AnnexA-IdentifiersAndCodes.md)). Which model should hold the national rules, and how UK Core, EU Core and
the NHS Data Dictionary fit, is discussed in
[Annex B: Which Canonical Data Model?](AnnexB-FDPCanonicalDataModel.md#which-canonical-data-model).

## Layered models: conceptual, logical and physical

NHS England's [DAPB4121 Canonical Data Model](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4121-canonical-data-model-cdm#layers-of-cdm)
layers its models, and the layering is a good pattern in its own right:

| Layer | What it describes | Who it is for |
|---|---|---|
| **Conceptual** | The things the business deals with and how they relate: patient, encounter, order, specimen, report | Clinicians, business analysts, managers |
| **Logical** | Each thing's data items, definitions, identifiers and code sets, independent of any technology | Analysts, informaticians, data architects |
| **Physical** | The model as implemented in a technology: a FHIR profile, an HL7 v2 segment, a table, a data product | Software and data engineers |
{:.grid}

The value is in keeping the logical layer separate. One logical model can have several physical models, one per
technology or per plane, and they stay consistent because they share the same definitions. The pattern appears
in this handbook at three levels:

| | Conceptual | Logical | Physical |
|---|---|---|---|
| **NHS England (DAPB4121)** | NHS conceptual data model | NHS logical model (the Canonical Data Model), which merges the FDP and NHS logical models | Data products, such as the FDP CDM objects |
| **EU (EHDS)** | The EHDS priority categories: patient summary, laboratory results, imaging, discharge reports, ePrescriptions | The EHDS logical models for each category | [HL7 Europe Base and Core](https://hl7.eu/fhir/base/2.0.1/index.html) and the domain guides built on it, such as the [HL7 Europe Laboratory Report](https://hl7.eu/fhir/laboratory/) |
| **NW Genomics** ([Chapter 8](08-CoreDataModel.md)) | The five wagons: patient, encounter, service request, specimen, diagnostic report | **Mostly reused**: the EHDS logical models, and the NHS Data Dictionary for identifiers and code sets. NW adds only genomic domain logical models (Genomic Test Order, Genetic Clinical Referral, Genomic Test Report, Primary Sample) | The [NW Genomics FHIR IG](https://nw-gmsa.github.io/en/), built on HL7 Europe Base and Core, and the matching HL7 v2.5.1 definitions |
{:.grid}

![Layered models: conceptual, logical and physical for NHS England (DAPB4121), the EU (EHDS, with HL7 Europe Base and Core as its physical model) and NW Genomics (reusing the EHDS logical models and the NHS Data Dictionary, with the NW Genomics FHIR IG on HL7 Europe Base and Core, and HL7 v2.5.1, as its physical models); physical models in the operational and analytical planes; openEHR straddling the logical and physical layers](images/data_model_layers.svg)

**openEHR can be the logical model,** for clinical content. Archetypes define clinical concepts independently of any
one system, and templates constrain them to a use case, which is logical-layer work; FHIR profiles and HL7 v2
segments can then be mapped from them as physical models
([Chapter 25: Health informatics models](25-InformaticsModels.md#2-health-informatics-models-archetype-template-composition)).
Two cautions. Archetypes are built on the openEHR reference model, so in an openEHR system a template is also the
physical model: openEHR straddles the logical and physical layers, and it is often aimed at the design of an
individual system ([openEHR: an influence on the contract](#openehr-an-influence-on-the-contract-aimed-at-the-system)).
And it is strongest on clinical content: the identifiers, workflow and events that exchange between domains needs
come from HL7 v2, IHE and the NHS Data Dictionary, and have to be added to the logical model alongside it.

**A region doesn't need its own logical model.** The NW Genomics FHIR IG is a physical model: FHIR profiles built on
HL7 Europe Base and Core, which is itself the physical model for EHDS. Its logical layer is mostly reused: the
EHDS logical models for clinical content, and the NHS Data Dictionary for identifiers and code sets. NW adds logical
models only where the domain goes further than EHDS, for genomic orders, referrals and reports. What a region
really contributes is the physical model and the agreement with its Trusts: the data contract
([pattern 2](#2-data-as-a-product-published-to-a-contract)). That is also why the NW model could move from UK
Core to HL7 Europe Core without changing what was agreed with the Trusts: the data items stayed the same, and only
the physical base changed ([Chapter 8](08-CoreDataModel.md#a-core-data-model-built-use-case-by-use-case)).

This is also how the layers join the two planes of [the great divide](#the-great-divide-of-data): an operational
FHIR profile and an analytical data product are two physical models of one logical model. And it shows where the
national question in [Annex B](AnnexB-FDPCanonicalDataModel.md#which-canonical-data-model) sits: at the logical
layer, which both the operational and the analytical models should share, and which regions should reuse rather
than reinvent.

## Illustrative example: NW Genomics, the UGR and the Single Patient Record

<div class="alert alert-warning" role="alert">
<b>Illustrative example, early draft.</b> This example shows how one regional genomic laboratory
service has followed the patterns in this chapter and in
<a href="28-CancerRecordModels.html">Chapter 28</a>, and what that means for one question: how
should it publish to NHS England's Unified Genomic Record (UGR) and Single Patient Record (SPR)?
</div>

### The organisations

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
master LIMS, analysers, a message broker and a data warehouse. *To write: the full list of
systems.*

### Our data products: following the cancer record model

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
[**discoverable, addressable and self-describing**](#2-data-as-a-product-published-to-a-contract);
building on international standards is what makes them **interoperable**, governed by standards
agreed outside the domain. In DDD terms it is a
[Published Language](05-ProcessModels.md#bounded-context).

### Where our data products go today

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

### The basic data flows

NW Genomics has three basic data flows today, two operational and one analytical, either side of the
[great divide](#the-great-divide-of-data):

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

The terms follow NHS England's
[Requirements Specification for NHS Genomics Order Management](https://digital.nhs.uk/binaries/content/assets/website-assets/corporate-information/directions-and-data-provision-notices/secretary-of-state-directions/nhs-genomic-medicine-services-directions-2026/genomics-order-management-requirements-specification-v1.0.pdf)
(GOMS): Requester, Genomic Test Request, EPR and LIMS. In GOMS, NHS England's **Central Broker**
orchestrates Genomic Test Requests and test and sample status updates across organisational
boundaries, and EPRs and LIMS connect to it. NW Genomics' message broker is the local
counterpart: the one place its LIMS connect to the outside world, and so the natural place to
connect to the Central Broker.

### Status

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

### What NHS England is asking for

- **UGR Phase 1:** genomic reports shared as a PDF, found through the National Record Locator.
- **UGR Phase 2:** ctDNA and pharmacogenomic reports shared as a FHIR Document conforming to the
  HL7 Europe Laboratory Report, with the reportable variants as structured entries.
- **The SPR:** reports found through the National Record Locator and their data held by the Patient
  Data Manager, expected to follow the HL7 Europe report standards
  ([Chapter 16](16-EUReportsAndSPR.md)).

Detail: [UGR Delivery](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/UGRDelivery.md) and
[ctDNA UGR](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md).

### The approach, pattern by pattern

**1. Domain ownership: NW Genomics owns its bounded context, and is only a producer.** With no
EHR, NW Genomics doesn't hold a patient record. It owns the genomic orders, results and reports,
and it is the only place their quality can be fixed. Because it is a bounded context of its own,
and not part of MFT's EHR, it publishes to the UGR and the SPR for itself, for the whole region,
rather than through any one Trust's record. This is the
[IHE split](#1-domain-ownership-the-source-owns-the-data) in practice: by domain, not by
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

**3. Self-serve platform: one route out, whichever LIMS wrote the report.** Each LIMS shouldn't build its own interface to the UGR, then another to the SPR. The message
broker does the publishing: it converts the report to a FHIR `Composition`, adds the results, and
sends the document, as it already sends reports to the Requesters.

**4. Federated computational governance: three levels of rules.** National: the UGR and SPR
specifications and the National Genomic Test Directory. Regional: the NW Genomics Implementation
Guide. Local: each LIMS's report sections and codes, mapped to the regional sections. Each document
is validated against the profiles before it leaves the message broker.

### Open questions

*To write:*

- Which systems NW Genomics holds beyond its LIMS, and which of them produce data products.
- Whether UGR Phase 1 and Phase 2, and the SPR, can share one publication route, or whether each
  needs its own.
- Who agrees the report layout: NW Genomics, the ordering Trusts' clinicians, or NHS
  England.
- What NW Genomics needs from its own products to monitor its transformation projects.
- Whether NW Genomics produces the extract that NDRS holds, or NDRS receives it another way.

## Summary

- Data mesh's four principles are patterns for the railway, and they depend on Domain Driven Design.
- **Domain Ownership**: the source owns its data and fixes its quality; some data, such as terminology, is owned at
  several levels.
- **Data as a Product**: a data contract is how data becomes a product. FHIR profiles are the contracts: agreed by
  the parties that exchange the data, openly published, and defined where the data is created.
- **Self-Serve Data Platform**: the ROX, repositories, terminology services and the IG toolchain are the platform;
  the IGs themselves are contracts and rules, not the platform.
- **Federated Computational Governance**: national, regional and local rules, enforced by validation at every
  boundary.
- **Illustrative example, NW Genomics, the UGR and the SPR** (draft): NW Genomics, a laboratory domain with no EHR, publishes
  its reports and results once, through its message broker; the national FHIR Document is a read model
  assembled from them.
- **Layered models**: conceptual, logical and physical, as in DAPB4121 and EHDS. One logical model, several
  physical models, one per technology or plane. A region reuses the logical model and contributes the physical
  model and the contract.

## Further reading

- Zhamak Dehghani, [Data Mesh Principles and Logical Architecture](https://martinfowler.com/articles/data-mesh-principles.html) (martinfowler.com)
- [Data Contract](https://en.wikipedia.org/wiki/Data_contract)
- [Chapter 8: Core Data Model](08-CoreDataModel.md): the data contract and the five wagons
- [Chapter 23: Terminology Patterns](23-TerminologyPatterns.md): who owns the translation
- [Annex B: The NHS FDP Canonical Data Model and the Upstream Operational Models](AnnexB-FDPCanonicalDataModel.md)
