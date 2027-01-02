# Annex C: NW Genomics, the UGR and the Single Patient Record

*This annex is an illustrative example for [Chapter 20: Data Engineering Patterns](20-DataEngineeringPatterns.md)
and [Chapter 28: Cancer Record Informatics Models](28-CancerRecordModels.md).*

<div class="alert alert-warning" role="alert">
<b>Illustrative example, early draft.</b> This example shows how one regional genomic laboratory
service has followed the patterns in <a href="20-DataEngineeringPatterns.html">Chapter 20</a> and
<a href="28-CancerRecordModels.html">Chapter 28</a>, and what that means for one question: how
should it publish to NHS England's Unified Genomic Record (UGR) and Single Patient Record (SPR)?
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
master LIMS, analysers, a message broker and a data warehouse. *To write: the full list of
systems.*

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

The terms follow NHS England's
[Requirements Specification for NHS Genomics Order Management](https://digital.nhs.uk/binaries/content/assets/website-assets/corporate-information/directions-and-data-provision-notices/secretary-of-state-directions/nhs-genomic-medicine-services-directions-2026/genomics-order-management-requirements-specification-v1.0.pdf)
(GOMS): Requester, Genomic Test Request, EPR and LIMS. In GOMS, NHS England's **Central Broker**
orchestrates Genomic Test Requests and test and sample status updates across organisational
boundaries, and EPRs and LIMS connect to it. NW Genomics' message broker is the local
counterpart: the one place its LIMS connect to the outside world, and so the natural place to
connect to the Central Broker.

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

## What NHS England is asking for

- **UGR Phase 1:** genomic reports shared as a PDF, found through the National Record Locator.
- **UGR Phase 2:** ctDNA and pharmacogenomic reports shared as a FHIR Document conforming to the
  HL7 Europe Laboratory Report, with the reportable variants as structured entries.
- **The SPR:** reports found through the National Record Locator and their data held by the Patient
  Data Manager, expected to follow the HL7 Europe report standards
  ([Chapter 16](16-EUReportsAndSPR.md)).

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

**3. Self-serve platform: one route out, whichever LIMS wrote the report.** Each LIMS shouldn't build its own interface to the UGR, then another to the SPR. The message
broker does the publishing: it converts the report to a FHIR `Composition`, adds the results, and
sends the document, as it already sends reports to the Requesters.

**4. Federated computational governance: three levels of rules.** National: the UGR and SPR
specifications and the National Genomic Test Directory. Regional: the NW Genomics Implementation
Guide. Local: each LIMS's report sections and codes, mapped to the regional sections. Each document
is validated against the profiles before it leaves the message broker.

## Open questions

*To write:*

- Which systems NW Genomics holds beyond its LIMS, and which of them produce data products.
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
