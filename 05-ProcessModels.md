# Analysis Patterns

<div class="alert alert-danger" role="alert">
Draft chapter. This is currently being elaborated and subject to change.
</div>

A railway isn't only track and trains. It runs to a **working timetable** and
a rule book: which trains run between which stations, who may send a train
onto the line, what happens when one is cancelled, and how a train that has
been handed over at a junction carries on to its destination. The rules are
about the **process**, not about what each wagon carries.

Diagnostic testing is the same. This chapter is about the **analysis
patterns** of diagnostic testing: shapes that recur whenever a business
analyst reads a pathway, whatever the technology underneath. Martin Fowler's
*Analysis Patterns* (1997) named the idea: a pattern found in the analysis of
a domain, before any design. Orders and reports are the best example. Who
asks for a test, who accepts it, who does the work, who receives the report,
and how each report finds its way back to the order that asked for it, is the
same shape in pathology, genomics, imaging and clinical referrals.

This is also where the handbook's **software and data architecture** starts.
Health software architecture is not chosen first and then filled with
pathways. It falls out of them: the organisations and services a pathway
passes through become the **bounded contexts**, each with its own system and
its own model, and the hand-offs between them become the exchanges. The
[28-day colorectal
pathway](#putting-it-together-the-28-day-colorectal-pathway-as-an-architecture),
near the end of this chapter, is drawn that way, and leads into
[Chapter 6: Delivery](06-Delivery.md), which splits the work across Parts 2 to 5.

The chapter starts with three patterns from Domain Driven Design that frame all
the others, **Ubiquitous Language**, **Subdomain** and **Bounded Context**, and
the two anti-patterns they guard against, the **Big Ball of Mud** and
**Boil the Ocean**. Five subdomains
then show the strategic patterns at work, each standardised by a family of IHE
or HL7 profiles: **orders and reports**, **patient administration**,
**cross-enterprise document sharing**, **cross-enterprise data access** and
**care plan coordination**. The process patterns of orders and
reports, such as reflex and sub-contracted orders, sit inside the first. That
process is modelled by **IHE Laboratory Testing Workflow (LTW)**, for
pathology and genomics, and its radiology equivalent. What travels in each
message, the patient, the encounter, the order and the report, is the
subject of [Chapter 8: Core Data Model](08-CoreDataModel.md).

> **Railway analogy:** [Chapter 1: One line, or a network?](01-DiagnosticRailNetwork.md#one-line-or-a-network)

The chapter draws on our article *Standardising HL7 v2 for a Regional Genomic
Diagnostic Service* (draft, for HL7 Netherlands), which describes how NW
Genomics built one model for order and report exchange with around 30
hospitals and several laboratory systems. Its process sections are here; its
data sections are in chapter 8.

> **Before the patterns: two up and one up.** This chapter is our own task.
> [Chapter 3: The Clinical Process](03-ClinicalProcess.md) is two up, the patient
> and the practitioner; [Chapter 4: Clinical Pathways](04-ClinicalPathways.md) is
> one up, the pathway, usually from NICE, GIRFT or a national screening programme.

## The patterns in this chapter

| Pattern | The problem it answers | Section |
|---|---|---|
| **Ubiquitous Language** | The same word means different things to different people | [Ubiquitous Language](#ubiquitous-language) |
| **Subdomain** | Health is too big to analyse as one problem | [Subdomain](#subdomain) |
| **Bounded Context** | One model can't cover the whole of health | [Bounded Context](#bounded-context) |
| **Big Ball of Mud** (anti-pattern) | Nobody can see the wood for the trees | [Big Ball of Mud](#anti-pattern-big-ball-of-mud) |
| **Boil the Ocean** (anti-pattern) | One team tries to solve everything at once | [Boil the Ocean](#anti-pattern-boil-the-ocean) |
| **Out of Context** (anti-pattern) | A standard set from the centre, without the pathway or the patterns already shared along it | [Out of Context](#anti-pattern-out-of-context) |
| | ***Orders and reports*** | [IHE LTW, ILW, SET and RAD SWF](#orders-and-reports-ihe-ltw-ilw-set-and-rad-scheduled-workflow) |
| **Closed loop** | How does a report find its way back to the order? | [The closed loop](#the-closed-loop) |
| **Several related loops** | Work passes from laboratory to laboratory and to analysers | [Several closed, related loops](#several-closed-related-loops) |
| **Order types** | Who raised this order, and what is it based on? | [Order types](#who-raises-the-order-order-types) |
| **Reflex order** | The laboratory needs a further test nobody asked for | [Reflex orders](#orders-the-laboratory-raises-reflex-orders) |
| **Sub-contracted order** | Work is sent to another laboratory | [Sub-contracted orders](#work-sent-to-another-laboratory-sub-contracted-orders) |
| **Specimen tracking** | The order and the specimen travel separately | [IHE Specimen Event Tracking](#following-the-specimen-ihe-specimen-event-tracking) |
| **Order group** | Tests ordered together | [The Placer Group Number](#tests-ordered-together-the-placer-group-number) |
| **Spell** | Many orders in one stay | [One spell, many orders](#one-spell-many-orders) |
| **Unsolicited report** | A report arrives with no order of ours | [Unsolicited reports](#reports-nobody-ordered-unsolicited-reports) |
| | ***Patient administration*** | [IHE PIX, PDQ and PAM](#patient-administration-ihe-pix-pdq-and-pam) |
| **Patient identity feed** | Every system must hear when a patient is registered or changes | [IHE PIX](#patient-demographics-ihe-pix) |
| **Encounter events** | Every system must know the patient's current spell and location | [IHE PAM](#admissions-transfers-and-discharges-ihe-pam) |
| | ***Cross-enterprise document sharing*** | [IHE XDS, XCA and MHD](#cross-enterprise-document-sharing-ihe-xds-xca-and-mhd) |
| **Publish, find and retrieve** | A report is needed by people outside the loop that produced it | [Publish once, find and retrieve](#publish-once-find-and-retrieve) |
| | ***Cross-enterprise data access*** | [IHE QEDm, IHE mXDE and HL7 IPA](#cross-enterprise-data-access-ihe-qedm-ihe-mxde-and-hl7-ipa) |
| **Query for existing data** | A practitioner needs the patient's current data, not a pile of documents | [Query for existing data](#query-for-existing-data) |
| | ***Care plan coordination*** | [IHE DCP and DCTM](#care-plan-coordination-ihe-dcp-and-dctm) |
| **Shared care plan and care team** | Many practitioners plan one patient's care, each in their own system | [One plan, one team](#one-plan-one-team) |
| **Process and data branches** | Workflow and information requirements pull towards different standards | [Process and data: two branches](#process-and-data-two-branches) |
| **Follow the IHE process** | How the analysis becomes tested, working systems | [Recommendation: follow the IHE process](06-Delivery.md#recommendation-follow-the-ihe-process) |
{:.grid}

## Background

### NW Genomics

The Genomic Diagnostic Service for the North West (NW Genomics) is a new NHS
service. It became formally operational in April 2026, as part of a wider NHS
restructuring that consolidates diagnostic services:

- Pathology and radiology are consolidating at Integrated Care Board (ICB) level, each covering around 10 NHS Trusts (hospitals).
- Genomics is consolidated at a larger scale. Our service works with around **30 NHS Trusts**, each with its own EPR and integration engine.
- Internally, we took on **several Genomic Laboratory Information Management Systems (LIMS)**, each with its own HL7 v2 flavour.

We also serve Wales, especially North Wales, and hospitals outside the UK,
such as in Ireland and Norway.

> **Railway analogy:** [Chapter 1: Genomic testing is already a rail network](01-DiagnosticRailNetwork.md#genomic-testing-is-already-a-rail-network)

### No national standard for diagnostics

NHS England's national FHIR services cover a narrow slice of hospital data
exchange, mostly the single hop from a hospital to the patient's GP. Inside
and between hospitals, orders and results travel as HL7 v2 through each
Trust Integration Engine (TIE). Formal UK HL7 v2 standards are few: an NHS
England ADT specification aligned to IHE Patient Administration Management
(PAM), and a Department of Health and Care Wales (DHCW) HL7 v2.5.1 `ORU_R01`
standard. There was no English standard for diagnostic orders and reports.

So each new integration was pairwise, mapping one supplier's v2 flavour to
another's. That is the problem we had to solve, at the scale of 30 hospitals
and several LIMS.

> **Railway analogy:** [Chapter 1: The gauge problem](01-DiagnosticRailNetwork.md#the-gauge-problem)

## Strategic patterns

Before any order or report, three patterns from Eric Evans's *Domain-Driven
Design* (2003) decide how the analysis is divided up and how it is written
down. They are **strategic** patterns: they apply to the whole network, not to
one message. Together they guard against three common anti-patterns in
health software: the [Big Ball of Mud](#anti-pattern-big-ball-of-mud),
[Boil the Ocean](#anti-pattern-boil-the-ocean) and
[Out of Context](#anti-pattern-out-of-context).

### Ubiquitous Language

**Problem.** A clinician, a business analyst, a laboratory scientist and an
integration engineer use the same words for different things, and nobody
notices until the system is built.

**Pattern.** A [ubiquitous language](https://martinfowler.com/bliki/UbiquitousLanguage.html)
is one vocabulary, shared by everyone working in a domain and used in the
conversations, the documents, the models and the code alike. When a word is
ambiguous, the team agrees one meaning, or two words.

![Ubiquitous Language: four words for one closed loop, and one vocabulary inside a bounded context](images/ddd-ubiquitous-language.svg)

*Ubiquitous Language: four words for one closed loop, and one vocabulary inside a bounded context.*

**In health.** Examples from this handbook:

- **Order, request or referral.** A laboratory order, a service request and a
  clinical referral all have the same shape, a
  [closed loop](#the-closed-loop), but each group uses its own word, and
  some use one word for all three.
- **Report or result.** A report is the document a clinician reads; a result is
  one value inside it. Asking for "the results" can mean either.
- **Abnormal.** A screening FIT reported as *abnormal* is a programme outcome,
  above the programme's threshold at the time; a symptomatic FIT is a
  measurement in µg Hb/g (see
  [Chapter 4: FIT, one test in two pathways](04-ClinicalPathways.md#step-1-fit-one-test-in-two-pathways)).
- **Template, archetype and composition** mean something different to each
  informatics and engineering group (see
  [Chapter 25: a ubiquitous language problem](25-InformaticsModels.md#a-ubiquitous-language-problem)).

**In practice.** The canonical data model names each data item in words people
already use, and maps it to HL7 v2 and FHIR (see
[Chapter 8](08-CoreDataModel.md)). A ubiquitous language holds only **inside**
a bounded context: across a whole region, one meaning per word is not
achievable.

### Subdomain

**Problem.** Health is too big to analyse as one problem. A requirement such as
"share the patient's record" touches identity, orders, results, documents,
medicines and care plans at once, and analysis that starts there never
finishes.

**Pattern.** Split the **problem space** into subdomains, each a part of the
business with its own experts and its own purpose, and classify each one:

- **Core**: what the organisation exists to do, where it needs the most
  care and its own expertise.
- **Supporting**: needed for the core to work, specific to the business, but
  not what distinguishes it.
- **Generic**: needed by everyone and solved the same way everywhere. Buy or
  reuse it; don't build it.

![Subdomains of a genomic laboratory service: core, supporting and generic](images/ddd-subdomains.svg)

*Subdomains of a genomic laboratory service: core, supporting and generic.*

**In health.** What is core depends on whose view it is. For a genomic
laboratory service:

| Subdomain | Type | Example |
|---|---|---|
| Genomic testing and interpretation | Core | Variant analysis and the genomic report |
| Order management | Supporting | [Closed loops](#the-closed-loop), [order types](#who-raises-the-order-order-types), [reflex orders](#orders-the-laboratory-raises-reflex-orders) |
| Specimen tracking | Supporting | [IHE SET](#following-the-specimen-ihe-specimen-event-tracking) and [GS1](11-TrackingTheWagons.md) |
| Directory and routing | Supporting | [Which station takes which train](10-DirectoryServicesAndRouting.md) |
| Patient identity | Generic | NHS Number, PDS, [IHE PIX](#patient-demographics-ihe-pix) |
| Terminology | Generic | SNOMED CT, LOINC |
| Messaging and document sharing | Generic | The [infrastructure](02-DistributedIntegrationPatterns.md) of Chapter 2 |
{:.grid}

For a GP practice the same laboratory testing is supporting, and the care of
the patient is core. For a shared care record, documents are core. Each
organisation should spend its effort on its own core, and reuse the generic
subdomains that everyone else already has.

**Subdomain and bounded context.** A subdomain is part of the **problem**; a
bounded context is part of the **solution**. Ideally they line up one to one.
In health they rarely do: one subdomain, such as pathology, is spread over many
bounded contexts, every Trust's LIMS and EPR, each with its own model. That is
why what crosses between them has to be agreed, as the next pattern describes.

### Bounded Context

**Problem.** A single model of health, used by every organisation and every
system, is never finished. Every attempt to agree one grows until it stalls.

**Pattern.** A [bounded context](https://martinfowler.com/bliki/BoundedContext.html)
is the part of a large domain within which one model, and one ubiquitous
language, holds. Instead of one model for everything, the domain is split into
contexts, each with its own model, and they are joined at their boundaries.
What is agreed between contexts is not their internal models but what crosses
the boundary: a **Published Language** such as HL7 v2, FHIR or IHE XDS, with
a translation at each edge (an **Anti-Corruption Layer**).

![Bounded contexts: each organisation keeps its own model; only the published language between them is agreed, with a translator at each edge](images/ddd-bounded-context.svg)

*Bounded contexts: each organisation keeps its own model; only the published language between them is agreed, with a translator at each edge.*

**In health.**

- **Organisations and services.** A GP practice, a screening programme, a
  hospital and a laboratory each have their own system and their own model.
  The hand-offs between them, drawn from the pathway, are the boundaries (see
  [Chapter 4](04-ClinicalPathways.md)).
- **IHE domains and HL7 v2 chapters** split health the same way: IT
  Infrastructure, Laboratory, Radiology; patient administration, orders,
  observation reporting, documents.
- **Each loop in IHE LTW is a bounded context with its own data model.**
  LAB-3, LAB-36 and LAB-5 all use `ORU_R01`, but they do not carry the same
  content. Hospitals mostly asked for **report metadata plus a PDF**.
  Laboratories and analytic pipelines exchange detailed, structured genomic
  results. We did not have to invent this split. It was already present in IHE
  LTW (see [several closed, related loops](#several-closed-related-loops)).

**In practice.** In this handbook the translation at each boundary is the
ROX's [Message Translator](07-ImplementationPatterns.md#2-message-translator-any-format-in-the-regional-standard-out).
The rest of the Domain Driven Design vocabulary, aggregates, commands, domain
events and read models, is in
[Chapter 25: Domain Driven Design, the hidden bridge](25-InformaticsModels.md#3-domain-driven-design-the-hidden-bridge),
and bounded contexts as data domains in
[Chapter 20](20-DataEngineeringPatterns.md#1-domain-ownership-the-source-owns-the-data).

### Anti-pattern: Big Ball of Mud

**Problem.** A [Big Ball of Mud](http://www.laputan.org/mud/) (Brian Foote and
Joseph Yoder, 1997) is a system with no recognisable structure: everything
connected to everything, every boundary crossed, each fix adding to the tangle.
Nobody can see the wood for the trees. It is rarely designed. It grows, one
reasonable request at a time.

**In health.** It is a big problem, and it is often hidden, because projects
describe products, not structure (see
[Chapter 2: the hidden infrastructure](02-DistributedIntegrationPatterns.md#the-hidden-infrastructure)).
Three ways it grows:

- **A message that grows into a report.** A discharge notification collects the
  notes, then the diagnoses, then the medications, until an `ADT_A03` describes
  the whole episode
  ([Chapter 3: the discharge notification](03-ClinicalProcess.md#an-example-the-discharge-notification)).
- **Pairwise mappings.** Each new integration maps one supplier's HL7 v2 variant
  to another's, inside the integration engine, until the engine holds hundreds
  of bespoke transformations that nobody can change safely (see
  [Background](#no-national-standard-for-diagnostics) above).
- **One model for everything.** A shared care record or national data model that
  tries to hold every item for every purpose has no boundaries, so every change
  affects everyone.

**The way out: look one up and two up.** The mud comes from analysing a
requirement on its own. Looking at it **one up**, in its **clinical pathway**,
shows which hand-offs exist, and so where the boundaries are: the
notification belongs to the discharge process, and the discharge report is a
different exchange. Looking **two up**, at the **patient and the practitioner**
whose care spans many pathways, shows what is shared across them, such as
identity, orders, reports and documents, and so which parts are generic and
should be reused rather than rebuilt for each pathway. Then the strategic
patterns keep it that way: [subdomains](#subdomain) to divide the problem,
[bounded contexts](#bounded-context) to divide the solution, and a
[ubiquitous language](#ubiquitous-language) within each. See
[Chapter 3: own task, one up, two up](03-ClinicalProcess.md#own-task-one-up-two-up).

![Big Ball of Mud: pairwise mappings with no boundaries, and the way out, contexts found from the pathway and joined by a published language](images/ddd-big-ball-of-mud.svg)

*Big Ball of Mud: pairwise mappings with no boundaries, and the way out, contexts found from the pathway and joined by a published language.*

### Anti-pattern: Boil the Ocean

**Problem.** The opposite failure to the Big Ball of Mud. Instead of growing
without boundaries, a team tries to cover everything before it delivers
anything: every pathway, every practitioner's need, one model for the whole of
health. The work never finishes. An application team that tries it stalls;
one that doesn't is blamed for what it left out.

**In health.** Each team should solve its own problem well, inside its own
[bounded context](#bounded-context). The screening FIT result, a coded outcome
designed for the patient letter, is the right answer for the screening
programme, even though other contexts need the value
([Chapter 4: step 1](04-ClinicalPathways.md#step-1-fit-one-test-in-two-pathways);
[Chapter 6](06-Delivery.md#why-not-go-straight-to-the-technology)).

**The way out.** Don't ask one team to boil the ocean; divide it. The analysis
one up and two up finds the [subdomains](#subdomain) and the boundaries once,
across the pathway, so that each team can deliver its own part and trust that
the parts fit. Health standards already work this way: IHE and HL7 split
health into domains rather than modelling it all at once (see
[Chapter 25: bounded contexts](25-InformaticsModels.md#bounded-contexts)).

![Boil the Ocean: one team and one model for everything, or the boundaries found once so each team delivers its own context](images/ddd-boil-the-ocean.svg)

*Boil the Ocean: one team and one model for everything, or the boundaries found once so each team delivers its own context.*

### Anti-pattern: Out of Context

**Problem.** A design that was right in one place, for its reasons, is set as
the standard for places where those reasons don't hold. *Software Architecture:
The Hard Parts* calls this the
[out-of-context trap](00-Introduction.md#second-law-why-is-more-important-than-how).
Within a single team it shows up as a design that looks right in isolation
([Chapter 3](03-ClinicalProcess.md#own-task-one-up-two-up)). As an
anti-pattern of the whole network, it is a standard set from the centre for a
pathway the centre doesn't see.

**In health.** It often occurs in central NHS bodies. A national programme
reasonably sees itself as setting the standard, and for its own service it
does. But by [Conway's law](08-CoreDataModel.md#from-a-local-standard-to-a-shared-one),
what it designs mirrors its own structure: national services are commissioned
and designed service by service
([Chapter 29, 2.5](29-InformaticsIssues.md#25-national-services-are-designed-service-by-service)).
The clinical pathway crosses those services, and the organisations seen as
**subordinate**, Trusts and regional diagnostic services, are where it is
actually joined up. They have usually already converged on common patterns:
HL7 v2 orders and results, the closed loop of placer and filler, integration
engines, and the IHE profiles in this chapter. A national standard set without
that context can be right for its service and still cut across the pathway:

- **A pattern for one service becomes the pattern for every service.** A
  national API designed for one service is applied to the next, with a
  different model and interaction style each time
  ([Introduction](00-Introduction.md#second-law-why-is-more-important-than-how)).
- **The standard assumes capabilities the pathway doesn't have.** National FHIR
  services assume a Trust can present a FHIR API, while most Trust systems
  still send and receive HL7 v2, so a facade has to be built, often separately
  in each Trust
  ([Chapter 29, 2.3](29-InformaticsIssues.md#23-the-cost-falls-on-nhs-trusts-not-suppliers)).
- **The patterns below are not reused.** Orders, reports and identifiers that
  Trusts and regional services already handle in common ways are modelled
  again, differently, for each national service.
- **Secondary care is assumed to work like primary care.** Central NHS is used
  to working with suppliers, especially in primary care, where a small number
  of GP clinical system suppliers work under nationally run frameworks, so a
  national standard can be delivered through them. Secondary care is different.
  Each Trust buys its own EPR, laboratory and radiology systems from many
  suppliers, and joins them up in its own integration engine. A national
  standard can't be switched on through a national contract: each Trust has to
  ask its own suppliers for it, often as an HL7 v2 upgrade, and build the
  translation itself
  ([Chapter 29, 2.3 and 2.4](29-InformaticsIssues.md#23-the-cost-falls-on-nhs-trusts-not-suppliers)).

This is no one's fault. A national programme is funded and governed for its
own service, not for the pathway, so it is in the same position as the
application team in [Boil the Ocean](#anti-pattern-boil-the-ocean): it can't
be expected to see everything. The difference is that its decisions bind
everyone else.

**The way out: look across and down, as well as up.** Before setting a
standard, look **one up** at the clinical pathway the service is part of, and
**across and down** at the patterns the organisations on that pathway already
share, and start from those: many are already a
[Published Language](#five-subdomains-standardised-by-ihe-and-hl7) in IHE and
HL7. Where no organisation spans the pathway, Conway's law suggests the fix is
organisational as well as technical: an **inverse Conway manoeuvre**, giving
someone the remit for the pathway, not just the service (see
[Chapter 6: delivery in the NHS](06-Delivery.md#delivery-in-the-nhs-a-big-ball-of-mud)).

![Out of Context: a standard set from the centre, service by service, cutting across the patterns already shared along the pathway; and the way out, a standard that starts from those patterns](images/ddd-out-of-context.svg)

*Out of Context: a standard set from the centre, service by service, cutting across the patterns already shared along the pathway; and the way out, a standard that starts from those patterns.*

### Five subdomains, standardised by IHE and HL7

The rest of this chapter is five worked examples of the strategic patterns.
Each meets one of the needs that [Chapter 3](03-ClinicalProcess.md#one-patient-many-practitioners)
found shared by every practitioner: orders and reports, who the patient is,
documents, data and the plan.
Each is a **subdomain**. IHE has already split each one into **bounded
contexts**, which it calls actors, and given it a **Published Language**: a
family of integration profiles, each defining the actors and the transactions
between them.

| Subdomain | Type | Bounded contexts (IHE actors) | Published Language (IHE profiles) | Built in |
|---|---|---|---|---|
| [Orders and reports](#orders-and-reports-ihe-ltw-ilw-set-and-rad-scheduled-workflow) | Supporting | Order Placer, Order Filler, Automation Manager, Specimen Event Tracker | LTW, ILW, SET (PaLM); Scheduled Workflow (RAD) | [Part 2](07-ImplementationPatterns.md) |
| [Patient administration](#patient-administration-ihe-pix-pdq-and-pam) | Generic | Patient Identity Source, PIX Manager, PIX Consumer, Patient Encounter Supplier and Consumer | PIX, PDQ, PAM (ITI) | [Chapter 8: the patient wagon](08-CoreDataModel.md#the-patient-wagon) |
| [Cross-enterprise document sharing](#cross-enterprise-document-sharing-ihe-xds-xca-and-mhd) | Generic | Document Source, Document Registry, Document Repository, Document Consumer | XDS, XCA, MHD (ITI); XDS-I, XCA-I (RAD) | [Chapter 18](18-DocumentAndDataSharingInfrastructure.md) |
| [Cross-enterprise data access](#cross-enterprise-data-access-ihe-qedm-ihe-mxde-and-hl7-ipa) | Generic | Clinical Data Source, Clinical Data Consumer, Data Element Extractor | QEDm (PCC), mXDE (ITI); HL7 IPA | [Chapter 13](13-APIImplementationPatterns.md) |
| [Care plan coordination](#care-plan-coordination-ihe-dcp-and-dctm) | Supporting | Care Plan Contributor, Care Plan Service, Care Team Contributor, Care Team Service | DCP, DCTM (PCC) | [Chapter 4: linking the loops](04-ClinicalPathways.md#same-principles-wider-scope) |
{:.grid}

In IHE's own terms a *Technical Framework* is a whole domain, such as IT
Infrastructure (ITI), Pathology and Laboratory Medicine (PaLM), Radiology (RAD)
or Patient Care Coordination (PCC). The profiles above are parts of those
frameworks, not frameworks in their own right. The subdomains here are named
for the problem, not the IHE domain, so they don't line up exactly: IHE PCC
holds the care plan profiles, but also QEDm (data access) and the 360X closed
loop referral (orders and reports).

## Orders and reports: IHE LTW, ILW, SET and RAD Scheduled Workflow

| | |
|---|---|
| **Subdomain** | Order management: **supporting**. The testing is core to the laboratory; getting the order in and the report back is what supports it. |
| **Bounded contexts** | Order Placer (the requester's EPR), Order Filler (the laboratory's LIMS or the RIS), Automation Manager (analysers, pipelines), Specimen Event Tracker |
| **Published Language** | IHE PaLM [Laboratory Testing Workflow (LTW)](https://wiki.ihe.net/index.php/Laboratory_Testing_Workflow), Inter-Laboratory Workflow (ILW) and Specimen Event Tracking (SET); IHE RAD Scheduled Workflow.b; for clinical referrals, IHE PCC 360X Closed Loop Referral (Referral Request `PCC-55`, Referral Outcome `PCC-57`). HL7 v2.5.1 `OML_O21` and `ORU_R01`; FHIR `ServiceRequest`, `Task` and `DiagnosticReport` |
| **Process patterns inside it** | Closed loop, related loops, order types, reflex and sub-contracted orders, specimen tracking, order group, spell, unsolicited report |
{:.grid}

### The closed loop

Inside an NHS Trust, a diagnostic test is a **closed loop**. The order goes
out, and the report comes back to whoever asked for it, matched to the
original order.

In the language of [chapter 1](01-DiagnosticRailNetwork.md#steam-diesel-and-electric),
each is a **message train**. The **order train** leaves the hospital with two
wagons: the **Patient**, labelled with the NHS Number and MRN, and the
**Service Request**, labelled with the Order Placer Number and the test code.
The **report train** comes back from the laboratory with the **Diagnostic
Report**, which quotes the same Order Placer Number, the **Observation**
results, and the same **Service Request** and **Patient** wagons.

![The order goes out, the report comes back](images/order_report_trains.svg)

*The order message train carries the Patient and Service Request wagons to the laboratory. The report message train brings back the Diagnostic Report, the Observation results, the Service Request and the Patient. Because the Diagnostic Report quotes the same Order Placer Number, the hospital can match the report to its order and close it.*

The wagon names are the FHIR resource names, but the wagons are the same
whichever locomotive pulls them: HL7 v2 `OML_O21` and `ORU_R01`, or FHIR.
Between the two trains, the laboratory also announces that it has accepted
or rejected the order, quoting the same number: see
[Chapter 9: event notifications](09-EventNotifications.md).

The NW Genomics Implementation Guide describes this loop, IHE LTW LAB-1 and LAB-3, as a FHIR
workflow definition:
[PlanDefinition: Laboratory Order and Report](https://nw-gmsa.github.io/en/PlanDefinition-LaboratoryOrderAndReport.html).

![Laboratory Order and Report: BPMN view of the PlanDefinition](images/PlanDefinition-LaboratoryOrderAndReport-bpmn.svg)

*Laboratory Order and Report as BPMN, generated from the PlanDefinition: one lane per actor and a task per action. The BPMN 2.0 file, [PlanDefinition-LaboratoryOrderAndReport.bpmn](images/PlanDefinition-LaboratoryOrderAndReport.bpmn), opens in BPMN tools such as Camunda Modeler, or [open it in the BPMN editor](https://kevinmayfield.github.io/HealthInteroperabilityHandbook/bpmn-viewer.html?diagram=PlanDefinition-LaboratoryOrderAndReport&from=05-ProcessModels.html) to view and edit it in your browser.*

The same pattern applies to pathology, genomics and imaging, and to clinical
referrals: see [Chapter 4: the same bricks, a bigger build](04-ClinicalPathways.md#the-same-bricks-a-bigger-build).

### A process model, mapped to IHE LTW

We started from the clinical workflow, not from a message format. With the
Trusts and laboratories we documented each use case as a process: who asks
for a test, who accepts it, who does the work and who receives the report.

We then mapped the process model to **IHE LTW** actors and transactions, with
IHE **Inter-Laboratory Workflow (ILW)** for work sent from one laboratory to
another:

| Process step | IHE actors | IHE transaction |
| --- | --- | --- |
| Hospital orders a test | Order Placer to Order Filler | LAB-1 Placer Order Management |
| Laboratory reports back | Order Filler to Order Placer (or Result Tracker) | LAB-3 Order Results Management |
| Laboratory sends work to an analyser or analytic pipeline | Order Filler to Automation Manager | LAB-4 Work Order Management |
| Analyser or pipeline returns results | Automation Manager to Order Filler | LAB-5 Test Results Management |
| Laboratory sub-contracts to another laboratory | Requesting laboratory to subcontracting laboratory | **IHE ILW**: LAB-35 Sub-order management, LAB-36 Sub-order results delivery |

IHE LTW is built on event messaging in HL7 v2.5.1, so the process model gave
us the messages directly: `OML_O21` for orders and `ORU_R01` for results. We
chose **one version, v2.5.1**: Wales already uses it, IHE LTW is built on it,
and it maps well to FHIR R4 through the
[HL7 v2-to-FHIR Implementation Guide](https://build.fhir.org/ig/HL7/v2-to-fhir/index.html).

**Messages and signals.** The processes talk to each other in two ways. **Messages** carry the order and
the report between the Order Placer and the Order Filler: the laboratory order (`O21`) and the laboratory
report (`R01`), whose payload is the point. **Signals** mark the points where the specimen changes state:
collected (`S39`), dispatched (`S41`), arrived (`S42`), accepted (`S43`) or rejected (`S44`). A signal
carries little beyond the fact that it happened, and anyone interested, such as a Specimen Event Tracker,
can wait for it; see
[Chapter 9: signals, when events are emitted](09-EventNotifications.md#signals-when-events-are-emitted).
The PlanDefinitions and BPMN diagrams in this chapter show both: a BPMN message event is an envelope, and a
signal event a triangle, filled where it is sent and hollow where it is waited for.

**The order's own signals: O51 Task status.** Alongside the messages, the order signals each change in its
status, as `O51` with the FHIR `Task` status:

- **Task created**, when the order is placed: the Order Placer sends the order (`O21`) and signals it.
- **Task accepted** or **Task rejected**, when the order is received. This is a choice, drawn as a BPMN
  exclusive gateway (a diamond): an accepted order continues, a rejected one stops the process, in a signal
  end event. In the PlanDefinition it is an action group with `selectionBehavior` exactly-one.
- **Task completed**, only when the whole order is complete. A report doesn't complete its order, not even
  a final report: an order may have several reports, such as a preliminary and a final report, or a
  pathology report and a genomic report sent on later. So the Order Filler signals completion separately,
  as its own `O51` (`ORC-5` = `CM`) after the last report. iGene doesn't populate `ORC-1` or `ORC-5`: it
  sends a further `ORU_R01` with no `OBX` segments after the report, and the ROX converts that to the `O51`
  (`Task` completed).
  The BPMN diagrams in this chapter have one report per order, so the completion signal is drawn on the
  report step.

See [Chapter 9: Order acceptance uses O51](09-EventNotifications.md#existing-events-and-who-triggers-them).

**Messages persist, at both ends.** A message is a document, and both ends keep its content in their own
local repository. For the laboratory order (LAB-1, or LAB-35 between laboratories), the Order Placer
persists the **Order** it sends, and the Order Filler persists the Order it receives. For the laboratory
report (LAB-3, or LAB-36), the laboratory persists the **Report** when it creates it, alongside the order
it received, and the receiver persists the Report it receives. An Order Placer generally writes its
orders and reports to a single **Electronic Patient Record (EPR)**, and an Order Filler to a single
**Laboratory Information Management System (LIMS)**; see [Chapter 25: aggregates](25-InformaticsModels.md#aggregates).
In the BPMN diagrams a data store (a cylinder) under a task shows the system the Order or Report is
written to, and what it keeps.

### Several closed, related loops

We then checked the IHE LTW interaction models against our use cases. They
matched. In particular, LTW, with its companion profile ILW for work between
laboratories, already splits the workflow into **several closed, but related,
referral and report loops**:

```mermaid
flowchart LR
    OP["Order Placer<br/>(NHS Trust)"]
    OF["Order Filler<br/>(NW Genomics LIMS)"]
    SUB["Sub-contracted<br/>laboratory"]
    AM["Automation Manager<br/>(analyser, analytic pipeline)"]

    OP -- "LAB-1 order" --> OF
    OF -- "LAB-3 report" --> OP
    OF -- "ILW LAB-35 sub-order" --> SUB
    SUB -- "ILW LAB-36 results" --> OF
    OF -- "LAB-4 work order" --> AM
    AM -- "LAB-5 results" --> OF
```

Each loop is closed: every report can be matched back to the order that asked
for it, using the Placer and Filler Order Numbers. The loops are related: a
sub-contracted or work order is a child of the hospital's order, linked
through the Filler Order Number.

#### Who raises the order: order types

Laboratories also raise orders of their own, and IHE LTW gives each kind its
own transaction. In FHIR we tell them apart with `ServiceRequest.intent`; each
child order points back to its parent through the parent's Filler Order
Number (see [Chapter 8: the service request wagon](08-CoreDataModel.md#the-service-request-wagon)).

| Order type | FHIR intent | IHE transaction | Based on |
| --- | --- | --- | --- |
| Laboratory order | `order` | LAB-1 | The clinician's request |
| Sub-contracted order | `filler-order` | ILW LAB-35 | The original placer order |
| Reflex order | `reflex-order` | ILW LAB-35, or internal | The report or result that triggered it |
| Work order | `instance-order` | LAB-4 | The laboratory order |

#### Orders the laboratory raises: reflex orders

A **reflex order** is the one most often missed. The laboratory sees a result
that needs following up, such as a tumour biopsy that needs a genomic panel,
and orders the further test itself, without waiting for the hospital to ask.
For that order, the pathology laboratory becomes the Order Placer.

![Reflex orders: one order leads to another](images/reflex_trains.svg)

*1: the hospital orders a biopsy (ORD-0001), and pathology gives it its own Filler Order Number, LAB-9001. 2: pathology reflexes a tumour panel to genomics, based on LAB-9001. 3: the genomic report comes back to pathology, based on LAB-9001. 4: both reports reach the hospital. The genomic report quotes LAB-9001, so the hospital can link it to its own order, although it never placed the genomic order itself.*

The Filler Order Number is what holds the chain together. The hospital only
knows its own Order Placer Number, but every report it receives quotes the
laboratory's Filler Order Number, and so does every order the laboratory
raises from it. In IHE terms the reflex to another laboratory is sent as an
ILW sub-order (`LAB-35`), like a [sub-contracted order](#work-sent-to-another-laboratory-sub-contracted-orders); see
[Chapter 8: closing the loop](08-CoreDataModel.md#closing-the-loop-identifiers)
for the order types and how the parent is carried in HL7 v2 and FHIR, and
[Pathology to Genomics Reflex](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md) for the use
case. The NW Genomics Implementation Guide describes the process as a FHIR workflow definition:
[PlanDefinition: Reflex Order](https://nw-gmsa.github.io/en/PlanDefinition-ReflexOrder.html).

![Reflex Order: BPMN view of the PlanDefinition](images/PlanDefinition-ReflexOrder-bpmn.svg)

*Reflex Order as BPMN, generated from the PlanDefinition: one lane per actor and a task per action. The BPMN 2.0 file, [PlanDefinition-ReflexOrder.bpmn](images/PlanDefinition-ReflexOrder.bpmn), opens in BPMN tools such as Camunda Modeler, or [open it in the BPMN editor](https://kevinmayfield.github.io/HealthInteroperabilityHandbook/bpmn-viewer.html?diagram=PlanDefinition-ReflexOrder&from=05-ProcessModels.html) to view and edit it in your browser.*


#### Work sent to another laboratory: sub-contracted orders

Sometimes the laboratory that receives the order doesn't do all of the work
itself. It sends the test, or part of it, to another laboratory: one with the
equipment or the expertise it lacks, or one that has capacity when it
doesn't. This is a **sub-contracted order**, and IHE has a separate profile
for it: **Inter-Laboratory Workflow (ILW)**, with two transactions between
the requesting laboratory and the subcontracting laboratory:

- **LAB-35 Sub-order management**: the sub-order and the reply to it
  (`OML` / `ORL`).
- **LAB-36 Sub-order results delivery**: the results coming back (`ORU`).

![Sub-contracted orders: the work is done elsewhere](images/subcontract_trains.svg)

*1: the hospital orders a tumour panel (ORD-0001) from laboratory A, which gives it its Filler Order Number, LAB-9001. 2: laboratory A sub-contracts the work to laboratory B, placing the sub-order under LAB-9001. 3: laboratory B returns its results to laboratory A, quoting LAB-9001 and its own number, SUB-5001. 4: laboratory A reports to the hospital, quoting ORD-0001 and LAB-9001.*

The numbers work the same way as for a reflex order. For the sub-order,
laboratory A is the Order Placer, and its own **Filler Order Number becomes
the sub-order's placer number**. Laboratory B adds its own filler number, and
quotes both on its results, so they come back to the right piece of work. In
FHIR the sub-order is a `ServiceRequest` with `intent` = `filler-order`,
based on the original order (see
[Chapter 8: the service request wagon](08-CoreDataModel.md#the-service-request-wagon)). The NW
Genomics Implementation Guide describes the process as a FHIR workflow definition:
[PlanDefinition: Sub-contracted Order](https://nw-gmsa.github.io/en/PlanDefinition-SubContractedOrder.html).

![Sub-contracted Order: BPMN view of the PlanDefinition](images/PlanDefinition-SubContractedOrder-bpmn.svg)

*Sub-contracted Order as BPMN, generated from the PlanDefinition: one lane per actor and a task per action. The BPMN 2.0 file, [PlanDefinition-SubContractedOrder.bpmn](images/PlanDefinition-SubContractedOrder.bpmn), opens in BPMN tools such as Camunda Modeler, or [open it in the BPMN editor](https://kevinmayfield.github.io/HealthInteroperabilityHandbook/bpmn-viewer.html?diagram=PlanDefinition-SubContractedOrder&from=05-ProcessModels.html) to view and edit it in your browser.*

What's different is who the hospital deals with:

| | Sub-contracted order | Reflex order |
|---|---|---|
| **What is ordered** | The work the hospital asked for, done elsewhere | New work, triggered by a result |
| **Who reports to the hospital** | Laboratory A, in its own report, which includes laboratory B's results | Often both laboratories: the reflex result is a report of its own |
| **What the hospital sees** | Its own order, answered by laboratory A | Its own order, plus a report it never ordered, linked by laboratory A's Filler Order Number |
| **IHE** | ILW LAB-35 / LAB-36 | ILW LAB-35 / LAB-36 when sent to another laboratory, or internal |

Sub-contracting is everyday work in NW Genomics. Some orders received in iGene
are sub-contracted to StarLIMS in Liverpool, cytogenetic results come back
from another laboratory system as sub-order results, and dWGS sub-orders from
North East and Yorkshire Genomics are being added. See
[Chapter 29, Appendix C](29-InformaticsIssues.md#appendix-c-how-organisations-connect-to-the-canonical-model)
for the current flows, and
[Chapter 29: the same pathway at local level](29-InformaticsIssues.md#the-same-pathway-at-local-level)
for where ILW sits alongside LTW.

#### Following the specimen: IHE Specimen Event Tracking

The order and the specimen travel by different routes. The order goes electronically, ahead of the
specimen, behind it, or not at all; the specimen is collected, packaged, shipped and received at the
laboratory, where the two have to be reconciled. If the order hasn't arrived, reception transcribes it
from the specimen and its paperwork. Today this is generally a manual process.

**IHE Specimen Event Tracking (SET)** is the IHE profile for following the specimen. A **Specimen Event
Informer** at each step sends a specimen event (Track Specimen Information, `LAB-40`) to a **Specimen Event Tracker**: collected
(`S39`), departed (`S41`), arrived (`S42`), accepted (`S43`) or rejected (`S44`), and on through
processing, storage and disposal. See
[Chapter 9: existing events, and who triggers them](09-EventNotifications.md#existing-events-and-who-triggers-them)
for the full set of specimen events, and
[Chapter 11: tracking the wagons](11-TrackingTheWagons.md) for the GS1 barcodes that identify the specimen
and its package at each step.

The NW Genomics Implementation Guide describes the process on its
[Specimen Transportation and Management](https://nw-gmsa.github.io/en/SpecimenTransportationAndManagement.html)
page, and as a FHIR workflow definition:
[PlanDefinition: Specimen Transportation and Management (IHE SET)](https://nw-gmsa.github.io/en/PlanDefinition-SpecimenEventTracking.html).

![Specimen Transportation and Management: BPMN view of the PlanDefinition](images/PlanDefinition-SpecimenEventTracking-bpmn.svg)

*Specimen Transportation and Management as BPMN, generated from the PlanDefinition: one lane per actor and a
task per action. The BPMN 2.0 file, [PlanDefinition-SpecimenEventTracking.bpmn](images/PlanDefinition-SpecimenEventTracking.bpmn), opens in BPMN tools such as Camunda Modeler, or [open it in the BPMN editor](https://kevinmayfield.github.io/HealthInteroperabilityHandbook/bpmn-viewer.html?diagram=PlanDefinition-SpecimenEventTracking&from=05-ProcessModels.html) to view and edit it in your browser.*

#### Tests ordered together: the Placer Group Number

A clinician rarely asks for one test at a time. A set of blood tests (a full
blood count, urea and electrolytes, liver function) is requested together,
from one request form and often one sample. Each test is still its own order
with its own Order Placer Number, because each is reported separately, often
hours apart. What says they belong together is the **Placer Group Number**
(`ORC-4`; [chapter 29](29-InformaticsIssues.md#16-order-group-number) calls
it the Order Group Number).

![Tests ordered together](images/placer_group_trains.svg)

*One order train carries three Service Request wagons, each with its own Order Placer Number and the same Placer Group Number. The reports come back on separate trains as each test is finished, each quoting both numbers. When all three are back, the hospital knows the whole request is complete.*

The group number lets the hospital:

- **show the results together**, as the request the clinician made, rather
  than as three unrelated reports;
- **know when the request is complete**: all the tests in the group have
  reported, or the remaining ones are outstanding. The laboratory can announce
  this with a single event for the group: see
  [Chapter 9: the request is complete](09-EventNotifications.md#example-the-request-is-complete);
- **handle the request as one** when it is cancelled or the sample is
  rejected.

The same idea appears in genomics, in both directions. A family test (a
**trio**: a child and both parents) is one request made of an order for each
family member, grouped by the referral. And one genomic order can produce
several reports, such as an early report on a targetable variant and a later
full panel report, which the group number keeps together. See
[Chapter 29, 1.6: Order Group Number](29-InformaticsIssues.md#16-order-group-number).

#### One spell, many orders

It is the identifier that brings reports from **different diagnostic
services** together. A suspected cancer work-up may need a CT scan, a biopsy
and a genomic test. Each report comes back by its own route, but if each
carries the same spell number, the hospital can put them side by side for the
MDT. Without it, each report is linked only to the patient, and someone has
to work out by hand which reports belong to this episode and which to an
unrelated one.

![One spell, many orders](images/spell_trains.svg)

*Three orders leave the hospital for radiology, pathology and genomics. Each carries an **Encounter** wagon with the same spell number, and so does each report train that comes back. Each order still closes its own loop with its Order Placer Number; the spell number ties the loops together.*

The spell number itself, and how it is carried in HL7 v2 and FHIR, is in
[Chapter 8: the encounter wagon](08-CoreDataModel.md#the-encounter-wagon).

#### Reports nobody ordered: unsolicited reports

If a report comes back without it, the report is **unsolicited**. The
hospital can file it against the patient, but it can't tell which order it
answers, so the order stays open and someone has to match it by hand. This
matters most when orders and reports travel by different routes: an order
placed through a national service such as GOMS or eRS, and a report returned
through another.

Some reports are unsolicited by design. A patient admitted as an emergency to
another hospital may have blood tests and scans there, and the results can be
sent on to the hospital that normally cares for them, or to their GP. Those
reports answer **someone else's** orders: they quote the other hospital's
order numbers, its MRN and its spell, not ours. They can't close an order or
join one of our spells. The only link is the patient, so the NHS Number,
checked against PDS, matters most here, and a clinician has to review what
arrives.

![Unsolicited results: a train nobody booked](images/unsolicited_trains.svg)

*Top: a report for our own order quotes our Order Placer Number and closes the order. Bottom: a report from another hospital, after an emergency admission there, arrives with no order of ours. It is matched to the patient only, by NHS Number, and reviewed by a clinician.*

#### Each loop is a bounded context

Each of these loops is also a [bounded context](#bounded-context), with its
own data model: the same `ORU_R01` carries report metadata and a PDF to a
hospital, and detailed genomic results between laboratories and pipelines.

### Imaging: where IHE RAD overlaps with IHE LTW

Radiology's equivalent of IHE LTW is IHE Radiology **Scheduled Workflow.b (SWF.b)**. The two profiles share
the order loop between the person asking for the test (Order Placer) and the department doing it (Order
Filler). They differ inside the department, and in how the results are held and shared.

| Interaction | IHE LTW (pathology, genomics) | IHE RAD (radiology) | Overlap |
| --- | --- | --- | --- |
| Patient registration and updates | Carried in each order (`PID`, `PV1`); see [IHE PIX and PAM](#patient-administration-ihe-pix-pdq-and-pam) | RAD-1 Patient Registration, RAD-12 Patient Update (`ADT`) | Same patient and encounter foundation |
| Order from the requester | LAB-1 Placer Order Management (`OML_O21`) | RAD-2 Placer Order Management (`OMG_O19`) | **Same pattern**: create, cancel or change an order (`ORC-1` order control), with the Order Placer Number |
| Order from the department | LAB-2 Filler Order Management | RAD-3 Filler Order Management | **Same pattern**: the department creates or changes the order on its side, with the Order Filler Number |
| Work inside the department | LAB-4 Work Order Management, LAB-5 Test Results Management (analysers, pipelines) | RAD-4 Procedure Scheduled, RAD-13 Procedure Update, RAD-5 Query Modality Worklist (modalities, DICOM) | Different: specific to each department |
| Report back | LAB-3 Order Results Management (`ORU_R01`) | RAD-128 Send Imaging Result (Results Distribution, a trial implementation supplement); RAD-28 Structured Report Export (`ORU^R01` from the Report Manager to an Enterprise Report Repository) | Similar purpose, but radiology's report transactions sit outside the SWF.b order loop |
| Sharing beyond the organisation | IHE XDS and XCA documents, or MHD | IHE XDS-I.b and XCA-I, for example RAD-75 Cross Gateway Retrieve Imaging Document Set, used by the [National Imaging Registry](13-APIImplementationPatterns.md#radiology-national-imaging-registry) | Both build on IHE ITI document sharing |

**What this means.** The part the two profiles share is the **order lifecycle** between requester and
department: create, accept or reject, cancel, complete and report, matched on the Order Placer and Order
Filler Numbers. That is the part [HL7 Clinical Order Workflows (CoW)](https://build.fhir.org/ig/HL7/fhir-cow-ig/en/)
modernises, with a `ServiceRequest` and a `Task`. So one workflow standard could cover radiology, pathology
and genomics, while worklists, analysers and images stay specific to each department. It would complement the
document sharing standards (IHE XCA) already used by the National Imaging Registry: those share the reports,
and the workflow standard would coordinate the work. See [Pathology to Genomics Reflex: funding, a wider
opportunity](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md#recommendation).

RAD transaction titles are from the IHE Radiology Technical Framework, Volume 2, Rev. 23.0 (2025-08-08).

## Patient administration: IHE PIX, PDQ and PAM

| | |
|---|---|
| **Subdomain** | Patient identity and encounter: **generic**. Every organisation needs it, and it is solved the same way everywhere. |
| **Bounded contexts** | Patient Identity Source (the PAS or EPR), PIX Manager (a master patient index or the integration engine), PIX Consumer (LIMS, RIS, pharmacy), Patient Encounter Supplier and Consumer |
| **Published Language** | IHE ITI Patient Identifier Cross-referencing (PIX), Patient Demographics Query (PDQ) and Patient Administration Management (PAM). HL7 v2 `ADT`; FHIR `Patient` and `Encounter` (PIXm, PDQm, PMIR). Nationally, the NHS Number and PDS |
{:.grid}

Every order and report is about a patient, and usually belongs to an encounter, such as a hospital spell.
Both are recorded centrally, on the hospital PAS or EPR, and every other system that holds the patient
needs to hear when they change. Unlike an order or a report, these changes are **signals**: a patient
registered or updated, a patient admitted, transferred or discharged. Each system that receives one keeps
its own copy in its local repository. See
[Chapter 9: existing events, and who triggers them](09-EventNotifications.md#existing-events-and-who-triggers-them).

### Patient demographics: IHE PIX

When a patient is registered, or their demographics are updated, on the PAS or EPR, IHE **Patient
Identifier Cross-referencing (PIX)** spreads the change. The PAS or EPR, as **Patient Identity Source**,
sends a Patient Identity Feed (`ITI-8`) to the **PIX Manager**, a master patient index or the integration
engine: register (`A04`), update (`A08`) or merge (`A40`). The PIX Manager links the patient's identifiers
across systems, such as the PAS number, the NHS Number and each system's own identifier, and tells each
**PIX Consumer**, such as the LIMS, RIS or pharmacy system, with a PIX Update Notification (`ITI-10`,
`A31`). A consumer can also ask the PIX Manager for a patient's identifiers (PIX Query, `ITI-9`). The data
stores use the IHE PIXm and PMIR actor names: the PIX Manager writes the cross-reference to the **Patient
Identifier Cross-reference Manager**, and each other system keeps the patient in its own **Patient
Identity Registry**. In IHE
Patient Administration Management (PAM), the same changes are `A28` (add person) and `A31` (update person),
on `ITI-30`.

The NW Genomics Implementation Guide describes this as a FHIR workflow definition:
[PlanDefinition: Patient Demographics Update (IHE PIX)](https://nw-gmsa.github.io/en/PlanDefinition-PatientIdentityFeed.html).

![Patient Demographics Update (IHE PIX): BPMN view of the PlanDefinition](images/PlanDefinition-PatientIdentityFeed-bpmn.svg)

*Patient demographics as BPMN, generated from the PlanDefinition: each change is a signal, and each system
keeps the patient in its own repository. The BPMN 2.0 file,
[PlanDefinition-PatientIdentityFeed.bpmn](images/PlanDefinition-PatientIdentityFeed.bpmn), opens in BPMN tools such as Camunda Modeler, or [open it in the BPMN editor](https://kevinmayfield.github.io/HealthInteroperabilityHandbook/bpmn-viewer.html?diagram=PlanDefinition-PatientIdentityFeed&from=05-ProcessModels.html) to view and edit it in your browser.*

### Admissions, transfers and discharges: IHE PAM

Admissions, transfers and discharges are recorded on the central PAS or EPR, and distributed as IHE
**Patient Administration Management (PAM) Patient Encounter Management** (`ITI-31`). The PAS or EPR, as
**Patient Encounter Supplier**, signals each event: admit (`A01`), transfer (`A02`) and discharge (`A03`).
Each **Patient Encounter Consumer** keeps the encounter in its own repository:

- **the other hospital systems**, always, so that orders and results carry the right spell and location;
- **the GP system**, when the GP practice is on the patient's pathway;
- **social care**, when it is on the patient's pathway, for example arranging care for discharge.

Outside the hospital the events go through a regional or national service rather than `ITI-31` itself;
which one is still to be confirmed. The encounter's identifier, the spell number, is what ties a patient's
orders and reports to the episode: see [one spell, many orders](#one-spell-many-orders) and
[Chapter 8: the encounter wagon](08-CoreDataModel.md#the-encounter-wagon).

The NW Genomics Implementation Guide describes this as a FHIR workflow definition:
[PlanDefinition: Admissions, Transfers and Discharges (IHE PAM)](https://nw-gmsa.github.io/en/PlanDefinition-PatientEncounterManagement.html).

![Admissions, Transfers and Discharges (IHE PAM): BPMN view of the PlanDefinition](images/PlanDefinition-PatientEncounterManagement-bpmn.svg)

*Admissions, transfers and discharges as BPMN, generated from the PlanDefinition. The GP system and social
care are dashed: they receive the events only when they are on the patient's pathway. The BPMN 2.0 file,
[PlanDefinition-PatientEncounterManagement.bpmn](images/PlanDefinition-PatientEncounterManagement.bpmn), opens in BPMN tools such as Camunda Modeler, or [open it in the BPMN editor](https://kevinmayfield.github.io/HealthInteroperabilityHandbook/bpmn-viewer.html?diagram=PlanDefinition-PatientEncounterManagement&from=05-ProcessModels.html) to view and edit it in your browser.*

## Cross-enterprise document sharing: IHE XDS, XCA and MHD

| | |
|---|---|
| **Subdomain** | Document sharing: **generic**. Core to a shared care record; for everyone else, a service to reuse. |
| **Bounded contexts** | Document Source (the EPR, LIMS or RIS that produced the document), Document Registry (the index), Document Repository (the store), Document Consumer (anyone permitted to read it) |
| **Published Language** | IHE ITI Cross-Enterprise Document Sharing (XDS.b), Cross-Community Access (XCA) and Mobile access to Health Documents (MHD); IHE RAD XDS-I.b and XCA-I for imaging |
{:.grid}

### Publish once, find and retrieve

**Problem.** A closed loop sends the report back to whoever asked for it. But
a patient's other practitioners, on other pathways and in other organisations,
need it too: the **two up** view of [Chapter 3](03-ClinicalProcess.md#own-task-one-up-two-up).
Sending every report to everyone who might need it is pairwise integration
again, and a step towards the [Big Ball of Mud](#anti-pattern-big-ball-of-mud).

**Pattern.** The organisation that produced the document **publishes it
once**, with metadata, to a shared index. Anyone permitted **finds** it by
querying the index, and **retrieves** it from where it is kept. There is no
order and no loop to close. The unit is the **document**, and what makes it
findable is its **metadata**: the patient, the type of document, the author
and organisation, the date and the clinical event.

| Step | XDS.b (one community) | XCA (across communities) | MHD (FHIR API) |
|---|---|---|---|
| Publish | Provide and Register Document Set (`ITI-41`); Register (`ITI-42`) | Each community publishes locally | Provide Document Bundle (`ITI-65`) |
| Find | Registry Stored Query (`ITI-18`) | Cross Gateway Query (`ITI-38`) | Find Document References (`ITI-67`) |
| Retrieve | Retrieve Document Set (`ITI-43`) | Cross Gateway Retrieve (`ITI-39`) | Retrieve Document (`ITI-68`) |
{:.grid}

**The strategic patterns at work.**

- **Ubiquitous Language.** An XDS **affinity domain** agrees the metadata code
  sets, such as document types and care settings, so that a query means the
  same thing to every source and consumer. Without it, a document is stored but
  can't be found.
- **Bounded Context.** Each Document Source keeps its own model; only the
  document and its metadata cross the boundary. The content can be a PDF or a
  structured document, such as an HL7 Europe Laboratory Report
  ([Chapter 16](16-EUReportsAndSPR.md)).
- **Subdomain.** One registry per community, joined across communities by XCA,
  rather than a new index for each pathway.

**Relationship to orders and reports.** The two subdomains meet at the report.
The LAB-3 report closes the requester's loop; the same report, published as a
document, is shared with the rest of the care team. The imaging row of the
[RAD and LTW comparison](#imaging-where-ihe-rad-overlaps-with-ihe-ltw) shows
the same split.

The infrastructure that implements it, Enterprise Document Sharing,
Cross-Community Document Sharing and the Health Information Exchange, is in
[Chapter 18](18-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing), and
how shared care records use it in [Chapter 14](14-SharedCareRecordsAndSPR.md).

## Cross-enterprise data access: IHE QEDm, IHE mXDE and HL7 IPA

| | |
|---|---|
| **Subdomain** | Clinical data access: **generic**. Core to a shared care record that holds data, such as a centralised clinical repository; for everyone else, a service to reuse. |
| **Bounded contexts** | Clinical Data Source (the system that recorded the data), Clinical Data Consumer (anyone permitted to query it), Data Element Extractor (mXDE: extracts data from shared documents) |
| **Published Language** | IHE PCC [Query for Existing Data for Mobile (QEDm)](https://profiles.ihe.net/PCC/QEDm/) 3.0.0, transaction Mobile Query Existing Data (`PCC-44`); IHE ITI [Mobile Cross-Enterprise Document Data Element Extraction (mXDE)](https://profiles.ihe.net/ITI/mXDE/) 1.3.0; HL7 [International Patient Access (IPA)](https://hl7.org/fhir/uv/ipa/) 1.1.0 for patient-facing apps. All FHIR R4 |
{:.grid}

### Query for existing data

**Problem.** Documents are whole: a discharge summary, a clinic letter, a
laboratory report. A practitioner at the Assessment step of the
[clinical process](03-ClinicalProcess.md#the-clinical-process-adpie) usually
wants something else: the patient's current medicines, allergies, conditions
and latest results, **whoever recorded them**. Opening every document to find
them doesn't scale.

**Pattern.** Each source exposes the data it has recorded as individual
resources, and a consumer **queries** across sources by patient and by type of
data. No document is published and no order is placed: the data already
exists, and the consumer asks for it.

| Profile | For | Data it covers |
|---|---|---|
| **QEDm** | Practitioners and systems | Observations, allergies and intolerances, conditions, diagnostic results, medications, immunizations, procedures, encounters, and their provenance |
| **mXDE** | Joining data to documents | Extracts data elements from shared structured documents and links each one back to its source document, using QEDm with provenance |
| **IPA** | Patients, through apps | Patient, conditions, medications, immunizations, allergies, observations and documents; read-only, authorised with SMART App Launch |
{:.grid}

**The strategic patterns at work.**

- **Ubiquitous Language.** A query only works if "medication", "condition" and
  "result" mean the same to every source. The profiles (IPA internationally,
  UK Core nationally) are that shared vocabulary.
- **Bounded Context.** Each source keeps its own model and exposes a FHIR API
  over it, an **Open Host Service** in Domain Driven Design terms (see
  [Chapter 25](25-InformaticsModels.md#3-domain-driven-design-the-hidden-bridge)).
- **Subdomain.** Data access and document sharing are separate subdomains that
  meet at the document. mXDE is the bridge: data extracted from a document keeps
  a link to the document it came from, so a consumer can check the source.

**Relationship to document sharing.** The document is the report as written,
signed and kept: a composition, or read model. The data is the items inside it,
at the level of an archetype. A patient record needs both, which is why the EU
Health Data API offers **document access** and **resource access** side by side
(see [Chapter 13: REST API](13-APIImplementationPatterns.md#1-rest-api-share-persisted-data-as-resources)).
The infrastructure is in
[Chapter 18: centralised clinical repository](18-DocumentAndDataSharingInfrastructure.md#centralised-a-centralised-clinical-repository).

## Care plan coordination: IHE DCP and DCTM

| | |
|---|---|
| **Subdomain** | Care plan and care team coordination: **supporting**. Core to services that coordinate care, such as an MDT or a community team. |
| **Bounded contexts** | Care Plan Contributor and Care Plan Service; Care Team Contributor and Care Team Service |
| **Published Language** | IHE PCC Dynamic Care Planning (DCP), Rev. 3.1, Trial Implementation (2019): Update Care Plan (`PCC-37`), Retrieve Care Plan (`PCC-38`), Subscribe to Care Plan Updates (`PCC-39`), Provide Care Plan (`PCC-40`), Search for Care Plan (`PCC-41`). IHE PCC Dynamic Care Team Management (DCTM), Trial Implementation (2017): Update Care Team (`PCC-45`), Search for Care Team (`PCC-46`), Retrieve Care Team (`PCC-47`), Subscribe to Care Team Updates (`PCC-48`), Provide Care Team (`PCC-49`). FHIR `CarePlan`, `CareTeam` and `PlanDefinition` |
{:.grid}

### One plan, one team

**Problem.** The Plan step of the
[clinical process](03-ClinicalProcess.md#the-clinical-process-adpie) is rarely
done by one practitioner. A patient with cancer has a GP, a surgeon, an
oncologist, a specialist nurse and a dietitian, in different organisations
([Chapter 3: one patient, many practitioners](03-ClinicalProcess.md#one-patient-many-practitioners)).
If each keeps their own plan and their own list of who is involved, the plans
drift apart, and nobody knows who is doing what.

**Pattern.** Keep **one care plan** and **one care team** for the patient,
held by a service. Each practitioner **contributes** to the plan and the team,
rather than copying it, and those who need to know **subscribe** to changes.
The orders and referrals each practitioner makes point back to the plan they
carry out, so the loops of a pathway can be seen together.

**The strategic patterns at work.**

- **Ubiquitous Language.** "Care plan" means different things to different
  teams: an MDT's treatment plan, a nursing care plan, a personalised care and
  support plan. The plan's type and its goals have to be agreed before it can
  be shared.
- **Bounded Context.** Each contributor keeps its own record of the care it
  gives; only the shared plan and team cross the boundary.
- **Linking the loops.** A cancer pathway needs an identifier above the order,
  to tie each loop to the plan it belongs to: in FHIR, a request `basedOn` a
  `CarePlan` (see
  [Chapter 4: same principles, wider scope](04-ClinicalPathways.md#same-principles-wider-scope)
  and [Chapter 29: pathway identifiers](29-InformaticsIssues.md#12-pathway-identifiers)).

The NW Genomics process models use the same FHIR workflow resources to define
each process, as a `PlanDefinition` (see [the closed loop](#the-closed-loop)).

## Putting it together: the 28-day colorectal pathway as an architecture

The subdomains come together in a real pathway. This section reads a whole diagnostic
pathway and draws it as a software architecture. NHS England's
[timed colorectal cancer diagnostic pathway](https://www.england.nhs.uk/wp-content/uploads/2018/04/B2119-implementing-timed-colorectal-cancer-diagnostic-pathway-2.pdf)
(version 3.2, April 2023), summarised in the GIRFT
[Best Practice Timed Diagnostic Cancer Pathways](https://gettingitrightfirsttime.co.uk/wp-content/uploads/2024/03/BestPracticeTimedDiagnosticCancerPathwayssummary-guide-March-24-V3.pdf),
sets out the steps for a patient with symptoms:

1. **Day 0:** the GP offers FIT, as NICE NG12 recommends. If the result is at least
   10 µg Hb/g, the GP makes an urgent suspected cancer referral, with a locally agreed
   **minimum dataset**: symptoms, history, medication, performance status, and primary care
   results including the FIT and full blood count.
2. **Clinical triage** by a suitably experienced clinician, such as a supervised clinical nurse
   specialist, using the referral and its results.
3. **Straight to test:** colonoscopy or CT colonography, without a first outpatient
   appointment. Patients not fit for straight to test, or who choose otherwise, go to clinic.
4. **Straight to staging** if cancer is likely: CT, MRI for rectal cancer, histopathology
   including samples for genomic testing, and bloods.
5. **By day 28:** the patient is told that cancer is diagnosed or ruled out, and the outcome is
   recorded for the **Faster Diagnosis Standard**. Confirmed cancers go on to the MDT.

Each organisation or service is a bounded context, and each hand-off an exchange:

```mermaid
flowchart LR
    subgraph PC["GP practice"]
        GP["GP system"]
    end
    subgraph PATH["Pathology laboratory"]
        LAB["LIMS<br/>FIT, full blood count"]
    end
    subgraph TRUST["Hospital: lower GI service"]
        TRI["Clinical triage"]
        ENDO["Endoscopy / CT<br/>straight to test"]
        MDT["MDT"]
    end
    subgraph HIST["Histopathology"]
        HLIMS["LIMS"]
    end
    subgraph GLH["Genomic Laboratory Hub"]
        GLIMS["LIMS"]
    end
    subgraph NAT["National services"]
        ERS["e-Referral Service"]
        CWT["Cancer Waiting Times"]
    end

    GP -- "order" --> LAB
    LAB -. "report" .-> GP
    GP -- "urgent referral<br/>minimum dataset" --> ERS
    ERS --> TRI
    TRI -- "order" --> ENDO
    ENDO -- "specimen and order" --> HLIMS
    HLIMS -. "cancer pathology report" .-> MDT
    HLIMS -- "reflex order" --> GLIMS
    GLIMS -. "genomic report" .-> MDT
    TRI -. "diagnosis communicated" .-> CWT
```

*Solid lines are orders and referrals; dashed lines are reports and events. Each box is a
bounded context: its own system, its own model, and its own words.*

| Pathway step | From → to | Exchange | Analysis pattern | Where in this handbook |
|---|---|---|---|---|
| FIT ordered and reported | GP → pathology → GP | Laboratory order and report | [Closed loop](#the-closed-loop) | [Chapter 8: Core Data Model](08-CoreDataModel.md) |
| Urgent referral | GP → hospital, via eRS | Referral with a minimum dataset | Closed loop; [Ubiquitous Language](#ubiquitous-language): the minimum dataset must mean the same on both sides | [Chapter 4: national ticket offices](04-ClinicalPathways.md#national-ticket-offices) |
| Triage to straight to test | Triage → endoscopy or CT | Procedure or imaging order | [Order types](#who-raises-the-order-order-types) | [Chapter 5: imaging](#imaging-where-ihe-rad-overlaps-with-ihe-ltw) |
| Biopsy to histopathology | Endoscopy → histopathology | Order, specimen and report | Closed loop; [specimen tracking](#following-the-specimen-ihe-specimen-event-tracking) | [Chapter 11: Tracking the Wagons](11-TrackingTheWagons.md) |
| Tumour tested for Lynch syndrome | Histopathology → Genomic Laboratory Hub | Reflex order | [Reflex order](#orders-the-laboratory-raises-reflex-orders) | [Chapter 4: the DG27 example](04-ClinicalPathways.md#step-3-nice-dg27-the-laboratory-raises-a-reflex-order) |
| Reports brought together for the MDT | Several laboratories → MDT | Reports from several loops | [Several related loops](#several-closed-related-loops) | [Chapter 5: Cancer MDT](#cancer-mdt-imaging-pathology-and-genomic-reports-together) |
| Patient told, Faster Diagnosis Standard recorded | Hospital → national | Pathway event | [Bounded Context](#bounded-context): a national measure fed from local events | [Chapter 9: Events](09-EventNotifications.md) |
{:.grid}

Read this way, the architecture is not a product choice. The boxes are fixed by who does the
work, the lines by the pathway's hand-offs, and the [infrastructure](02-DistributedIntegrationPatterns.md)
of Chapter 2 carries the lines. What the architect chooses is how each line is built: which
[integration pattern](07-ImplementationPatterns.md), which standard, and which translation at
each boundary. [Chapter 4](04-ClinicalPathways.md#a-bowel-cancer-pathway-one-step-at-a-time) follows the same pathway one up, through treatment and after treatment, and [Chapter 3](03-ClinicalProcess.md) two up, the patient and the practitioners.

## Process and data: two branches

Each use case answers three questions in order: **why** (the clinical or
operational problem), **what** (the workflow and information needed) and
**how** (the implementation between systems). Underneath, two branches run
in parallel and meet in one place:

```mermaid
flowchart LR
    A["Clinical pathway"] --> B["Workflow<br/>requirements"]
    B --> G["Process model<br/>(IHE LTW, HL7 v2)"]
    A --> C["Information<br/>requirements"]
    C --> D["Data model<br/>(FHIR Questionnaire,<br/>openEHR template)<br/>first normal form"]
    G --> E["Canonical data model"]
    D --> E
    E --> V2["HL7 v2.5.1<br/>OML_O21, ORU_R01"]
    E --> FHIR["FHIR R4<br/>ServiceRequest, DiagnosticReport,<br/>Observation, Specimen"]
    E --> OTH["Other carriers<br/>(XDS, ASTM, CSV)"]
```

**Workflow requirements** align naturally with IHE and HL7 v2: actors,
transactions and message interactions ([above](#a-process-model-mapped-to-ihe-ltw)). **Information
requirements** align more with FHIR profiles and openEHR. The canonical data
model is where the two are reconciled.

The models are layered **Base, Core, Specialty**. HL7 v2 and FHIR are the
base. A core model constrains the base for a nation or region, as US Core
does in the US. A specialty model, here genomics, constrains the core for one
clinical domain. We reused existing core work from Wales, Yorkshire and
Humber, and Europe rather than starting again.

This split helped us recognise four common ways projects go wrong:

- **Semantic-only modelling.** Large programmes invest in the clinical data model but not in the workflow it has to travel inside, including the practitioner and organisation data that workflow needs. The exchange is technically correct but doesn't match how the work is done, so the information arrives at the wrong time or to the wrong person.
- **Workflow-only modelling.** Local projects lean on supplier HL7 for the workflow, with a semantic model local to one supplier or site. Often a PDF becomes the easier option.
- **Skipping the modelling.** Building directly against base HL7 v2, FHIR or UK Core. Without the clinical content and models, the profiles encode one vendor's view.
- **Modelling in one standard only.** Discarding a working Base, Core and Specialty stack in one standard to rebuild it in another.

The data branch, and the canonical model where the two meet, are in
[Chapter 8: Core Data Model](08-CoreDataModel.md). Who owns each branch in a national
delivery, and the delivery pitfalls, are in
[Chapter 6: a standards delivery chain](06-Delivery.md#process-modelling-in-parallel-with-the-information-path).

## Use case examples

The process model is easiest to see in a real pathway. Each example starts from the as-is process, as
the clinical teams describe it, and maps it to IHE LTW actors and transactions.

### NW Children's Cancer: blood tests during treatment

A child on a cancer pathway in the North West is treated by a **Primary Treatment Centre (PTC)**, with
care closer to home from a **Community Nurse** or a **Paediatric Oncology Shared Care Unit (POSCU)**.
During treatment the child has regular blood tests, and the results can change the treatment plan.
This is a pathology example, not a genomic one, but genomic tests follow a similar pattern, and the
same blood sample can lead to ctDNA testing.

![NW Children's Cancer: blood tests during treatment, as-is process](images/usecase-nw-childrens-cancer.svg)

*Each data store (a cylinder) marks where an order or report is persisted. The Community Nurse or POSCU
and the laboratory each keep the Order and the Report. The PTC has neither: the report is forwarded to it
by email, so no message persists it in the PTC's own record.*

The as-is process, from the NW Children's Cancer
[Test Orders and Results](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/reference/NorthWestChildrensCancer/Test%20Orders%20and%20Results-v11-20240814_100435.pdf)
analysis:

1. The PTC requests a blood test.
2. The Community Nurse or POSCU takes the blood sample and documents the specimen details.
3. A laboratory order is created and sent to the laboratory.
4. The laboratory performs the test and writes the report.
5. The report is sent to the Community Nurse or POSCU, and then on to the PTC.
6. The Community Nurse or POSCU phones the PTC to say the results have been sent, and to confirm they
   have arrived.
7. If the PTC can't read the results, usually because of a defective message, it phones the Community
   Nurse or POSCU, who sends them again in another format: by phone, or written out.
8. The PTC may change the child's prescription, or recall the child for more tests. If the prescription
   changes, the PTC must tell the POSCU.

**Mapped to IHE LTW:**

| Step | Who | IHE LTW actor | Transaction |
|---|---|---|---|
| Blood test requested | PTC clinician | The requesting clinician: not the Order Placer system | |
| Sample taken, order created and sent | Community Nurse or POSCU | Order Placer | LAB-1 |
| Test performed, report written | Laboratory | Order Filler | |
| Report sent to the Community Nurse or POSCU | Laboratory | Order Filler to Order Placer | LAB-3 |
| Report reaches the PTC | Today, forwarded by the Community Nurse or POSCU | Order Result Tracker (the PTC, as a copy recipient) | LAB-3 |
| "Results sent, and received?" | By phone | None: a workflow event | |
| Prescription changed | PTC to POSCU | Outside LTW: a treatment event | |
{:.grid}

**What the process model shows:**

- **The requester and the Order Placer are different.** The PTC clinician asks for the test, but the
  order is placed by the Community Nurse or POSCU. The order needs to carry both: the PTC clinician as the
  ordering provider, and the PTC as a copy recipient (`OBR-28` Result Copies To in HL7 v2).
- **The PTC should be a recipient in its own right.** As an Order Result Tracker it would receive the
  report directly, rather than by forwarding.
- **The phone calls are missing events.** "Results sent" and "results received" are exactly the workflow
  events in [Chapter 9: event notifications](09-EventNotifications.md). A prescription change is an
  event too, outside the laboratory workflow.
- **The PTC has no copy of its own.** The data stores show who keeps the order and the report: the
  Community Nurse or POSCU and the laboratory each keep both. But the report reaches the PTC by email, so
  nothing persists it to the PTC's record. As an Order Result Tracker, the PTC would
  receive the report as a message and keep it.
- **Unreadable results are a data contract problem.** A report the PTC can't read was sent in a form the
  receiving system doesn't accept: see
  [Chapter 25: data contracts](25-InformaticsModels.md#data-contracts).

The NW Genomics Implementation Guide describes this process as a FHIR workflow definition:
[PlanDefinition: NW Children's Cancer](https://nw-gmsa.github.io/en/PlanDefinition-NWChildrensCancerBloodTest.html).

![NW Children's Cancer: blood tests during treatment: BPMN view of the PlanDefinition](images/PlanDefinition-NWChildrensCancerBloodTest-bpmn.svg)

*NW Children's Cancer: blood tests during treatment as BPMN, generated from the PlanDefinition: one lane per actor and a task per action. The BPMN 2.0 file, [PlanDefinition-NWChildrensCancerBloodTest.bpmn](images/PlanDefinition-NWChildrensCancerBloodTest.bpmn), opens in BPMN tools such as Camunda Modeler, or [open it in the BPMN editor](https://kevinmayfield.github.io/HealthInteroperabilityHandbook/bpmn-viewer.html?diagram=PlanDefinition-NWChildrensCancerBloodTest&from=05-ProcessModels.html) to view and edit it in your browser.*

See also [Chapter 4: NHS North West Children Cancer example](04-ClinicalPathways.md#nhs-north-west-children-cancer-example).

### Pathology to genomics: a reflex order

A genomic test often follows on from a pathology test. The pathology result shows that a genomic test is
needed, and the pathology laboratory sends the work on to genomics as a **reflex order**: no clinician
orders the genomic test. The example here is **Lynch syndrome screening in colorectal cancer**, taken from
the [Macmillan genomics toolkit](https://www.macmillan.org.uk/healthcare-professionals/innovation-in-cancer-care/genomics-toolkit/colorectal)
and [NICE DG27](https://www.nice.org.uk/guidance/dg27). Lynch syndrome is an inherited condition, caused
by a fault in a mismatch repair (MMR) gene, and all new colorectal cancers should have their tumour
screened for it. The same pattern applies to any pathology laboratory in the region sending work to the
genomics laboratory, for example lung cancer.

![Pathology to genomics reflex: colorectal cancer, Lynch syndrome screening, as-is process](images/usecase-pathology-genomics-reflex.svg)

*The genomic order is raised by pathology, not the clinician, and the genomic report comes back through
pathology. Each data store marks where an order or report is persisted: by the system that sent, received
or created it.*

The as-is process, from the [Pathology to Genomics Reflex](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md) analysis:

1. The clinician orders pathology on a biopsy or resection.
2. Pathology confirms colorectal cancer, and screens the tumour for MMR deficiency, by
   immunohistochemistry (IHC) or microsatellite instability (MSI) testing. The pathology report goes back
   to the clinician.
3. If the tumour is MMR deficient, pathology sends a reflex order to genomics for **BRAF** or **MLH1
   promoter hypermethylation** testing, to separate inherited Lynch syndrome from a change found only in
   the tumour. The tumour block goes with it: no new specimen is collected.
4. Genomics tests the block and sends its report to pathology.
5. Pathology passes the genomic report on to the clinician.
6. If Lynch syndrome is still possible, the clinician orders a germline test (R210, Inherited MMR
   deficiency), with consent and a blood sample. This is a new order, **not** a reflex.

Today the step from pathology to genomics is largely paper-based, using the NW GLH
[test request forms](https://mft.nhs.uk/nwglh/documents/test-request-forms/), and it adds directly to how
long a patient waits for a genomic result.

**Mapped to IHE LTW and ILW:**

| Step | Who | IHE actor | Transaction |
|---|---|---|---|
| Pathology ordered | Clinician, Trust EPR | Order Placer | LAB-1 |
| Cancer confirmed, MMR screened | Pathology LIMS | Order Filler | |
| Pathology report | Pathology LIMS to Trust EPR | Order Filler to Order Placer | LAB-3 |
| Reflex order, tumour block sent | Pathology LIMS to genomics LIMS | Requestor to Subcontractor | LAB-35; the block is a specimen event (`S41`) |
| Genomic report | Genomics LIMS to pathology LIMS | Subcontractor to Requestor | LAB-36 |
| Genomic report to the clinician | Pathology LIMS to Trust EPR | Order Filler to Order Placer | LAB-3 |
| Germline test | Clinician | Order Placer: a new order | LAB-1 |
{:.grid}

**What the process model shows:**

- **The laboratory places the order.** Pathology is the Order Filler for the clinician's order and the
  Order Placer, as Requestor, for the genomic one: the [reflex order](#orders-the-laboratory-raises-reflex-orders)
  pattern above.
- **The original order placer has to travel with the reflex order.** The clinician's EPR receives a
  genomic report for an order it never placed. The reflex order carries the pathology report as a prior
  result, with the clinician's order number, the requesting clinician and the ordering Trust, so the
  report can be filed against the original pathology order. Some LIMS lose this today; see the Epic Beaker
  case study in the [analysis](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md#case-study-epic-beaker-mft).
- **Every order and report is kept at both ends.** The Trust EPR and pathology each keep the pathology
  order and report. Pathology and genomics each keep the reflex order. Genomics keeps the genomic report it
  creates, and pathology and the Trust EPR each keep the copy they receive. Each copy is right for its
  owner, and the order numbers keep them linked.
- **Who receives the genomic report is open.** It reaches the clinician only through pathology. Whether
  genomics should also report to the clinician directly, and to the shared care record, is still to be
  agreed: see [who receives the genomic report?](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md#who-receives-the-genomic-report)
- **The tumour block travels separately.** Its journey is the [specimen event tracking](#following-the-specimen-ihe-specimen-event-tracking)
  pattern: departed from pathology, arrived at genomics.
- **The germline test is not a reflex.** It needs consent and a new sample, so it is a new order by the
  clinician, and starts a new closed loop.

The NW Genomics Implementation Guide describes this process as a FHIR workflow definition:
[PlanDefinition: Pathology to Genomics Reflex](https://nw-gmsa.github.io/en/PlanDefinition-PathologyToGenomicsReflexLynch.html).

![Pathology to genomics reflex: BPMN view of the PlanDefinition](images/PlanDefinition-PathologyToGenomicsReflexLynch-bpmn.svg)

*Pathology to genomics reflex as BPMN, generated from the PlanDefinition. The BPMN 2.0 file,
[PlanDefinition-PathologyToGenomicsReflexLynch.bpmn](images/PlanDefinition-PathologyToGenomicsReflexLynch.bpmn), opens in BPMN tools such as Camunda Modeler, or [open it in the BPMN editor](https://kevinmayfield.github.io/HealthInteroperabilityHandbook/bpmn-viewer.html?diagram=PlanDefinition-PathologyToGenomicsReflexLynch&from=05-ProcessModels.html) to view and edit it in your browser.*

### Cancer MDT: imaging, pathology and genomic reports together

<div class="alert alert-warning" role="alert">
<b>Draft:</b> this use case is put together from the handbook's own material, not yet from a description
by the clinical teams. The steps need to be confirmed with an MDT.
</div>

Planning a patient's cancer treatment is usually done by a **Multi-Disciplinary Team (MDT)**. The MDT
needs the reports behind the diagnosis: the staging imaging from radiology, the histopathology from
pathology, and the genomic results. Each comes from its own closed loop, so the MDT is where the loops
meet.

![Cancer MDT: imaging, pathology and genomic reports brought together, draft as-is process](images/usecase-mdt.svg)

*Three closed loops, one episode. Each service persists the order it received and the report it created,
and the hospital EPR persists each order it sent and each report it received. The MDT didn't place any of the orders: it gathers the reports from the EPR.*

The as-is process, as far as the handbook describes it:

1. A suspected cancer leads the hospital to order staging imaging, pathology, and genomic testing, which
   is often a [reflex from pathology](#pathology-to-genomics-a-reflex-order).
2. Each service persists its order, performs its test, persists its report, and sends it back: the imaging report, the
   pathology report, and the genomic report (through pathology for a reflex).
3. Each report is persisted in the hospital EPR, linked to the patient.
4. The MDT coordinator lists the patient for discussion and gathers the reports. Today this is largely by
   hand: someone works out which reports belong to this episode and which to an unrelated one.
5. The MDT discusses the patient and records the outcome: diagnosis, stage, treatment intent and the
   recommended plan, which may become a care plan.
6. The outcome is sent to the GP and the treating team, today usually as a PDF in an HL7 v2 `MDM_T02`
   message.

**Mapped to IHE:**

| Step | Who | IHE profile and actors | Transaction |
|---|---|---|---|
| Imaging ordered and reported | Trust EPR, radiology RIS | IHE Radiology: Order Placer, Order Filler | RAD-2 order (`OMG_O19`); imaging report (`ORU_R01`) |
| Pathology ordered and reported | Trust EPR, pathology LIMS | IHE LTW: Order Placer, Order Filler | LAB-1, LAB-3 |
| Genomic test ordered and reported | Trust EPR or pathology, genomics LIMS | IHE LTW, or ILW for a reflex | LAB-1 and LAB-3, or LAB-35 and LAB-36 |
| Reports gathered for the MDT | MDT coordinator | None today: by hand | |
| MDT case and outcome | MDT system | IHE XTB-WD (the MDT as a workflow) and MHD (the outcome as a document) | Outcome document (`MDM_T02` today) |
{:.grid}

**What the process model shows:**

- **The MDT is a consumer, not an Order Placer.** It placed none of the orders, so no report is addressed
  to it. It needs to **find** the reports, not receive them.
- **The spell number ties the loops together.** Each loop closes with its own Order Placer Number. If each
  order and report also carries the same spell number, the reports can be gathered for the episode
  automatically: see [one spell, many orders](#one-spell-many-orders).
- **Gathering by hand is a missing query.** The reports are already persisted in the EPR. Finding them
  for the MDT is a query across repositories, the
  [API Composition](13-APIImplementationPatterns.md#3-api-composition-one-call-many-systems-one-result)
  pattern, or a document search in a shared care record
  ([Chapter 14](14-SharedCareRecordsAndSPR.md)).
- **The outcome references the reports.** The MDT outcome is a new record, persisted by the MDT system. It
  should refer to the imaging and laboratory reports, not copy them: see
  [Chapter 6: the MDT outcome](06-Delivery.md#worked-example-the-mdt-outcome).

The NW Genomics Implementation Guide describes this process as a draft FHIR workflow definition, to be
confirmed with an MDT:
[PlanDefinition: Cancer MDT (draft)](https://nw-gmsa.github.io/en/PlanDefinition-CancerMDT.html).

![Cancer MDT: BPMN view of the draft PlanDefinition](images/PlanDefinition-CancerMDT-bpmn.svg)

*Cancer MDT as BPMN, generated from the draft PlanDefinition. The imaging order has no MessageDefinition in
the Implementation Guide yet, but is still drawn as a message. The BPMN 2.0 file,
[PlanDefinition-CancerMDT.bpmn](images/PlanDefinition-CancerMDT.bpmn), opens in BPMN tools such as Camunda Modeler, or [open it in the BPMN editor](https://kevinmayfield.github.io/HealthInteroperabilityHandbook/bpmn-viewer.html?diagram=PlanDefinition-CancerMDT&from=05-ProcessModels.html) to view and edit it in your browser.*

## Next: delivery

The patterns in this chapter are the end of the analysis. [Chapter 6: Delivery](06-Delivery.md)
turns them into delivery: the split into software engineering, data engineering and health
informatics that Parts 2 to 5 follow, and why we recommend the IHE process to run it.

## Worked examples

Notebooks that work through this chapter's ideas, shown with their saved outputs:

- [Notebook 02: Work orders: a worked example with Task](notebooks/02-work-orders-worked-example.ipynb)

## Further reading

- [Chapter 8: Core Data Model](08-CoreDataModel.md): what each message carries, and the identifiers that close the loops
- [Chapter 29, 1.1 to 1.7](29-InformaticsIssues.md#11-the-closed-loop): the closed loop and each pathway identifier in detail
- [Order Hierarchy - ServiceRequest and Task](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/OrderHierarchyServiceRequestAndTask.md): parent and child orders
- [Pathology to Genomics Reflex](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md)

## References

1. [NHS North West Genomics Implementation Guide](https://nw-gmsa.github.io/en/index.html)
2. [IHE Laboratory Testing Workflow (LTW)](https://wiki.ihe.net/index.php/Laboratory_Testing_Workflow) and [IHE Radiology Technical Framework](https://profiles.ihe.net/RAD/) (Scheduled Workflow.b, Results Distribution)
3. [HL7 Europe Laboratory Report](https://hl7.eu/fhir/laboratory/)
4. [EU Health Data API](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/index.html)
5. [HL7 FHIR Workflow](https://hl7.org/fhir/R4/workflow.html) and [FHIR Workflow Management Communication Patterns](https://hl7.org/fhir/workflow-management.html), Options G and H
6. [FHIR Subscriptions R5 Backport](https://hl7.org/fhir/uv/subscriptions-backport/)
7. [HL7 Australia AU eRequesting Implementation Guide](https://build.fhir.org/ig/hl7au/au-fhir-erequesting/)
8. [HL7 FHIR Genomics Reporting](https://build.fhir.org/ig/HL7/genomics-reporting/index.html) and the [HL7 v2.5.1 Laboratory Results Interface (LRI)](http://www.hl7.org/implement/standards/product_brief.cfm?product_id=279)
9. [IHE Mobile access to Health Documents (MHD)](https://profiles.ihe.net/ITI/MHD/), and the IHE IT Infrastructure Technical Framework for [XDS.b and XCA](https://profiles.ihe.net/ITI/TF/Volume1/index.html), PIX, PDQ and PAM
10. Martin Fowler, [What do you mean by "Event-Driven"?](https://martinfowler.com/articles/201701-event-driven.html) (event-carried state transfer)
11. Gregor Hohpe and Bobby Woolf, *Enterprise Integration Patterns* (2003): [Wire Tap](https://www.enterpriseintegrationpatterns.com/patterns/messaging/WireTap.html) and [Aggregator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/Aggregator.html)
12. Microsoft Azure Architecture Center: [CQRS pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs) and [Materialized View pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/materialized-view)
13. Xebia, [Domain Driven Design, part 3: read models](https://xebia.com/blog/domain-driven-design-part-3-read-models/)
14. Eric Evans, *Domain-Driven Design* (2003), and Vaughn Vernon, *Implementing Domain-Driven Design* (2013)
15. Martin Fowler, *Analysis Patterns: Reusable Object Models* (1997)
16. Martin Fowler, [UbiquitousLanguage](https://martinfowler.com/bliki/UbiquitousLanguage.html) and [BoundedContext](https://martinfowler.com/bliki/BoundedContext.html)
17. Brian Foote and Joseph Yoder, [Big Ball of Mud](http://www.laputan.org/mud/) (1997)
18. [IHE Query for Existing Data for Mobile (QEDm)](https://profiles.ihe.net/PCC/QEDm/), [IHE mXDE](https://profiles.ihe.net/ITI/mXDE/), [HL7 International Patient Access (IPA)](https://hl7.org/fhir/uv/ipa/), and the IHE PCC supplements [Dynamic Care Planning (DCP)](https://www.ihe.net/uploadedFiles/Documents/PCC/IHE_PCC_Suppl_DCP.pdf), [Dynamic Care Team Management (DCTM)](https://www.ihe.net/uploadedFiles/Documents/PCC/IHE_PCC_Suppl_DCTM.pdf) and [360X Closed Loop Referral](https://www.ihe.net/uploadedFiles/Documents/PCC/IHE_PCC_Suppl_360X.pdf)
19. [IHE Process](https://www.ihe.net/about_ihe/ihe_process/), IHE International
