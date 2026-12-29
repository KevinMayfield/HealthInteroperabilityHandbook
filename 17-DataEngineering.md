# Data Engineering on the Railway: Domains, Contracts and APIs

<div class="alert alert-danger" role="alert">
Draft chapter. This is for information and analysis purposes only and is not in active development.
</div>

*This chapter is written for data engineers. It explains how the first three parts of this
handbook move data, in the terms you already use.*

If you work in data engineering, you probably meet health data at the end of its journey. An
extract lands, from an EPR, a laboratory system or a national return. You profile it, clean it,
join it and load it into a warehouse, a lake or a platform such as the Federated Data Platform.
The system it came from is a black box, and the extract is the interface.

The earlier parts of this handbook describe the same data from the other end: while it is
moving, as care happens. Software engineers move it as **messages** (an order, a result), as
**events** (a patient admitted, a specimen received) and through **APIs** (read the report,
search the results). This is likely to be new if your experience is ETL, and it changes where
your pipelines can start.

The good news is that the two sides are closer than they look. Software engineering in health
is moving towards **domains** and **contracts**, and so is data engineering. The main
difference is vocabulary.

## The railway, in data engineering terms

The handbook uses a railway as its analogy ([Chapter 1](01-DiagnosticRailNetwork.md)). Here is
the same railway described in the terms you already use:

| What you know | What the earlier parts call it | Where to read about it |
|---|---|---|
| Source system | A system of record: the EPR, the laboratory system (LIMS), the radiology system | [Chapter 2](02-DistributedIntegrationPatterns.md) |
| Change data capture, a change feed | **Event messages**: HL7 v2 `ADT` (admitted, discharged), `ORU_R01` (a result), FHIR Event Messages and subscriptions | [Chapter 8](08-EventNotifications.md), [Chapter 10](10-JourneyAlerts.md) |
| A row, a record | A **message** (one order, one result) or a **resource** (one `Patient`, one `Observation`) | [Chapter 5](05-ImplementationPatterns.md) |
| Table schema | A **profile**: a FHIR profile or an HL7 v2 conformance profile | [Chapter 6](06-CoreDataModel.md) |
| Primary and foreign keys | **Identifiers** (NHS Number, hospital number, spell number, order numbers) and **references** between resources | [Chapter 6: Closing the loop](06-CoreDataModel.md#closing-the-loop-identifiers) |
| Reference data, dimension tables | **Code systems** and value sets: SNOMED CT, LOINC, ODS, the National Genomic Test Directory | [Chapter 24](24-TerminologyPatterns.md) |
| A source API or extract endpoint | **Data and document APIs**: FHIR REST, IHE document sharing | [Chapter 11](11-APIImplementationPatterns.md) |
| Schema tests, data quality rules | **Validation** against a profile | [Chapter 18](18-DataPipelines.md#the-same-four-steps-every-time) |
| The integration layer | The **integration engine**: it routes, translates and enriches messages | [Chapter 5](05-ImplementationPatterns.md) |

Two differences matter most.

- **The data is moving, not resting.** A message is built for one journey: an order from a
  Trust to a laboratory. It isn't a table snapshot, and it isn't designed to be kept. What a
  system keeps, it keeps in its own model, which is why
  [Chapter 12](12-SharedCareRecordsAndSPR.md#messages-move-depots-keep) says messages move and
  depots keep.
- **The receiver is another system, not an analyst.** The contract has to be precise enough for
  software on the other side to act on it without asking anyone. That precision is what makes
  operational data useful to analytics too.

## Domains on both sides

Software engineering in health increasingly follows **Domain Driven Design**. Each
organisation, or each service within one, is a **bounded context**: it owns its own model, in
its own words, and what is standardised is the exchange between contexts, not the inside of
each system (see [Chapter 4: Bounded contexts](04-ProcessModels.md#bounded-contexts) and
[Chapter 21: Domain Driven Design](21-InformaticsModels.md#3-domain-driven-design-the-hidden-bridge)).
The laboratory owns the result. The Trust owns the hospital stay. Neither redesigns its system
around the other; they agree what crosses the boundary.

Data engineering has reached the same idea from the other direction, as **data mesh**. Its four
principles line up closely:

| Data mesh principle | The same idea on the railway |
|---|---|
| **Domain ownership**: data is owned by the domain that produces it | The laboratory owns its results, the Trust its encounters, the GP practice its record. Each is the source of truth for its own data |
| **Data as a product**: each domain publishes data that others can rely on | Each domain publishes through messages, events and APIs, to a published profile, for consumers it may never meet |
| **Self-serve data platform**: shared infrastructure, so each domain doesn't build its own | Integration engines, shared care records and national services carry the data; no Trust builds its own network |
| **Federated computational governance**: shared rules, enforced automatically | Shared profiles, identifiers and code systems, enforced by validation at every boundary |

So when you see a FHIR profile, read **the contract for a data product**. When you see an
integration engine, read **the platform**. The domain approach is the same; only the words
differ.

## FHIR profiles as data contracts

This handbook uses **FHIR profiles as data contracts**, and you can start with
[Chapter 6: Core Data Model](06-CoreDataModel.md). It describes five "wagons" that appear in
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

Chapter 6 also describes how the contract was agreed: as a flat list of data items, first in
FHIR Questionnaires, which the chapter compares to a model in first normal form, before deciding
how the items are grouped into resources or HL7 v2 segments. It was agreed **between the
producer and the consumer**, the Trust placing the order and the laboratory filling it, the way
data mesh recommends (see
[Chapter 6: The data contract](06-CoreDataModel.md#the-data-contract)). The same contract is
carried in HL7 v2 and in FHIR, so it doesn't depend on the wire format.

One rule follows, and it is the most important one for data engineers: **define the contract
where the data is created, not where it lands.** A field the source system doesn't send can't
be recovered reliably downstream. [Chapter 20](20-MonitoringNetworkPerformance.md#putting-the-contract-in-the-wrong-place)
gives the examples, such as clinical codes defined in an analytics model that no source system
sends.

## Some good news: a common root

Analytics in NHS England and software engineering grew from a common root, and much of it is
still shared. The root is the **NHS Data Dictionary**.

- **Identifiers.** The NHS Number, the Local Patient Identifier (the hospital number), the
  Hospital Provider Spell and the referral numbers (UBRN, PPID) are defined in the NHS Data
  Dictionary. HL7 v2 carries them in `PID` and `PV1`, following the HSCIC ITK HL7 v2
  specifications. FHIR carries them as identifiers in the NHS and NW Genomics profiles. The
  FDP Canonical Data Model holds the national ones by name.
- **Code sets.** Admission method and source, discharge destination, ethnic category and
  treatment function come from the NHS Data Dictionary in all of them. HL7 v2 carries them in
  `PV1` and `PID`, FHIR in UK Core extensions, and the FDP model references 240 distinct NHS Data
  Dictionary items.
- **Lineage.** The national FHIR models share a lineage too. GP Connect, the Interweave shared
  care record model and the NW Genomics profiles all descend from CareConnect, the earlier national
  FHIR profiles that UK Core replaced.

These identifiers and codes pass through every transformation unchanged, so they are your **join
keys**: between an EPR extract, an HL7 v2 feed, a FHIR resource and an analytics model. Where
they are carried consistently, the data links up. Where they aren't, records can't be joined, or
are wrongly merged.

The gaps are specific, and they are where the two sides drifted apart. The FDP model has no
hospital spell identifier and no order numbers for tests, and its test codes are weak: one
field allows either SNOMED CT or ICD-10, and there is no genomic test coding. The full
comparison is in the research note
[NHS FDP Canonical Data Model and the upstream operational models](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/FDPCanonicalDataModel.md#identifiers-and-codes-the-links-between-the-models).

## The main link: data and document APIs

The strongest link between the two sides is the **data and document APIs** that operational
systems publish. They are where software engineering hands data over, and they can be where
your pipelines start, instead of a bespoke extract.

[Chapter 11](11-APIImplementationPatterns.md) and
[Chapter 13](13-GenomicClinicalRepository.md#looking-in-the-yard-the-rest-api) describe two
kinds, following the EU Health Data API:

- **Resource access**: FHIR REST search over discrete data, such as results, orders, specimens
  and conditions. For you, this is a query interface over the source domain's own model.
- **Document exchange**: IHE document sharing (MHD, and XDS behind it), for whole, signed
  documents such as a laboratory report. For you, this is the authoritative record of what was
  reported, with the discrete data alongside it.

Sourcing from these APIs has real advantages over extracts:

- **The same contract as every other consumer.** You read data to the same profile as a
  clinician's application. You don't need a separate extract specification, and a fix to the
  contract fixes your feed too.
- **Events tell you when to read.** Event messages and subscriptions say that something has
  changed. The API gives you the current state. Together they work like change data capture
  (see [Chapter 8](08-EventNotifications.md)).
- **Identifiers and codes come with the data.** They are part of the contract, not
  reconstructed afterwards.

There are limits to know about. These APIs are mostly designed for one patient at a time, for
care, so reading a whole population through them needs care. FHIR also defines Bulk Data Access
(`$export`) for population-level extracts, where a source supports it. And access is governed:
an API built for direct care doesn't automatically permit secondary use.

## What Part 4 covers

The rest of this part follows data from the railway into data engineering:

- [Chapter 18: Loading the Wagons](18-DataPipelines.md) is the reverse journey: pipelines that
  load files, such as CSVs, VCFs and spreadsheets, onto the network's wagons, validated against
  the profiles.
- [Chapter 19: Labelling the Wagons](19-StructuredData.md) covers coded data: why analytics
  depends on codes that only operational systems can add.
- [Chapter 20: Monitoring Network Performance](20-MonitoringNetworkPerformance.md) is where the
  data goes afterwards: the telegraph that watches the network, and the registries and
  platforms that reuse its data.

## Summary

- The earlier parts move data as messages, events and APIs, while care happens. For a data
  engineer, these are change feeds, records and query interfaces, with a contract on each.
- Software engineering follows Domain Driven Design; data engineering follows data mesh. They
  are the same domain approach: domains own their data, and publish it to an agreed contract.
- FHIR profiles are the data contracts, starting with the five wagons in Chapter 6. Define the
  contract where the data is created, not where it lands.
- The two sides share a root in the NHS Data Dictionary. Its identifiers and codes are the join
  keys between operational and analytical models.
- Data and document APIs are the main link: they can be where analytics pipelines start.

## Worked examples

- [Notebook 01: FHIR search basics](notebooks/01-fhir-search-basics.ipynb): querying a FHIR
  repository, the resource access API
- [Notebook 07: RESTful writes to a FHIR repository](notebooks/07-fhir-repository-events-and-aggregates.ipynb):
  the same repository from the producer's side

## Further reading

- [Chapter 6: Core Data Model](06-CoreDataModel.md): the data contract and the five wagons
- [Chapter 11: API Implementation Patterns](11-APIImplementationPatterns.md): sharing data and
  documents through APIs
- [Chapter 20: Same railway, different words](20-MonitoringNetworkPerformance.md#same-railway-different-words)
- [NHS FDP Canonical Data Model and the upstream operational models](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/FDPCanonicalDataModel.md)
- [EU Health Data API](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/): resource
  access and document exchange
- [FHIR Bulk Data Access](https://hl7.org/fhir/uv/bulkdata/)
