# Delivery

<div class="alert alert-danger" role="alert">
Draft chapter. This is currently being elaborated and subject to change.
</div>

*This chapter is written for anyone planning, funding or running health interoperability work:
how the analysis in Chapters 3 to 5 becomes delivery, and why we recommend the IHE process.*

Before a railway company lays a mile of track, it surveys the route, agrees the gauge with the
companies it will join, and knows which trains will run on it. Chapters 3 to 5 were that survey.
This chapter is about building the line.

## Prepare before building

Chapters 3, 4 and 5 took their time, following
[own task, one up, two up](03-ClinicalProcess.md#own-task-one-up-two-up) from Chapter 3. They
looked two up, at the patient and the practitioner ([Chapter 3](03-ClinicalProcess.md)), one up,
at the pathway ([Chapter 4](04-ClinicalPathways.md)), and only then at our own task, the
reusable patterns ([Chapter 5](05-ProcessModels.md)). No
message, API or product has been chosen yet. That is deliberate.

- **In military terms** it is **battle procedure**: the sequence between receiving a task and
  carrying it out, which includes **mission analysis** and **reconnaissance** before any orders
  are given.
- **In software terms** it is the front of a traditional waterfall life cycle: **preliminary
  analysis**, then **systems analysis and requirements definition**, before design and build.
  IHE works the same way: analysis first (use cases, actors and process flows, Volume 1), then
  the transactions and content that implement them (Volumes 2 and 3).

Agile delivery across the whole NHS would be difficult: a pathway crosses many organisations,
each with its own suppliers, procurement and timelines, and the agreement between them has to
come before the build. Within one organisation or one link, agile works well.

```mermaid
flowchart LR
    P["Clinical pathway<br/>NICE, GIRFT, screening<br/>Chapter 4<br/><i>why</i>"] --> M["Analysis patterns<br/>BPMN, DMN<br/>Chapter 5<br/><i>what</i>"]
    M --> T["Software engineering<br/>Parts 2 and 3"]
    M --> D["Data engineering<br/>Part 4"]
    M --> I["Health informatics<br/>Part 5"]
```

### Why not go straight to the technology?

Preparation stops a project jumping straight to a technical answer and falling into the
[out-of-context trap](03-ClinicalProcess.md#own-task-one-up-two-up): a design that looks right
in isolation and is hard to undo later. Chapter 3's example is a
[discharge notification](03-ClinicalProcess.md#an-example-the-discharge-notification) that grew
into a report. FIT is the same trap at pathway scale.

Screening FIT illustrates the point, and it is not a criticism of the team that built it. The
programme result is designed around what the patient is told, "no further tests needed" or
"further tests needed", so it travels as a SNOMED CT concept. Within the screening programme's
own bounded context that is the right answer. An application team can't
[boil the ocean](05-ProcessModels.md#anti-pattern-boil-the-ocean): the faecal haemoglobin
value, and the practitioner's need to reinterpret it when the screening threshold changes, come
from other contexts, the laboratory and the symptomatic pathway
([Chapter 4: step 1](04-ClinicalPathways.md#step-1-fit-one-test-in-two-pathways)). Only
analysis one up and two up brings those contexts together, and that is the analysis no single
application team is asked, or funded, to do.

The same lesson applies at national scale: a new standard on top of an undefined model gives
new variations ([Chapter 2: the core data model isn't defined](02-DistributedIntegrationPatterns.md#the-consequence-the-core-data-model-isnt-defined)).

### Record the why

An interface specification records **how**: the segments, the codes, the transport. The
[second law](00-Introduction.md#second-law-why-is-more-important-than-how) says that isn't
enough. The why usually exists, in a NICE guideline, a programme's requirements or somebody's
head, but it rarely reaches the design, and it is the first thing lost in a reorganisation.

Software teams already have a light way to keep it: the **architecture decision record**
(Michael Nygard, 2011), a page per decision kept with the specification. We suggest five
headings. The last two are the ones that let a later team notice the reason has gone.

| Heading | Question it answers | Example: the screening FIT result |
|---|---|---|
| **Decision** | What did we choose? | Send the GP a coded outcome, without the value |
| **Why** | Which pathway step or need does it serve? | The programme acts on the result; the GP is told for information |
| **Who else uses it** | Which other pathways or contexts need the same data? | The symptomatic pathway, which needs the value |
| **Assumes** | What has to stay true? | The test has no number to send; there is one threshold |
| **Revisit when** | What change should reopen it? | The test or the threshold changes |
{:.grid}

The example is our reconstruction, not a record from the programme. Had one been written, two
events would have reopened the decision: FIT replacing the older test in 2019, and the
threshold moving from 120 to 80 µg Hb/g from 2026
([Chapter 4](04-ClinicalPathways.md#an-example-the-test-changed-the-message-didnt)).

## Three disciplines

The analysis splits into three kinds of delivery work, and the rest of the handbook follows the
same split:

| Discipline | Parts | What it delivers | Who |
|---|---|---|---|
| **Software engineering** | [Part 2: Workflow / Enterprise Integration](07-ImplementationPatterns.md) and [Part 3: Data and document sharing](13-APIImplementationPatterns.md) | The exchanges: orders, reports, events, directories, APIs, document and data sharing, and the infrastructure that carries them | Integration engineers, software engineers, system suppliers |
| **Data engineering** | [Part 4: Data engineering](19-DataEngineering.md) | Data for analytics, registries and research: domains, contracts, pipelines, terminology and monitoring | Data engineers, analysts, data platform teams |
| **Health informatics** | [Part 5: Informatics](25-InformaticsModels.md) | The clinical content: information models, archetypes, templates, order entry forms, terminology, and the issues to resolve nationally | Clinical informaticians, clinicians, business analysts |
{:.grid}

All three start from the same analysis. A pathway step becomes an exchange for software
engineering, a data product for data engineering, and a form and a model for health
informatics. When each starts from its own end instead, the three drift apart.

## Recommendation: follow the IHE process

Chapters 3 to 5 used cancer pathway examples to get here, but the conclusion
is not about cancer. Every subdomain in Chapter 5 was analysed the same way:
start from the pathway, find the actors and the hand-offs, reuse a published
language, and test that it works. That is the **IHE process**, and we
recommend following it for every health interoperability problem.

It is recommended for a simple reason: it has the same shape as the split
[above](#three-disciplines). Use cases come from health informatics and
business analysis, profiles are written by informatics and engineering
together, products are built by software and data engineers, and testing
proves they work together.

IHE describes it as an annually recurring four-step process
([IHE Process](https://www.ihe.net/about_ihe/ihe_process/)):

| Step | Who | In this handbook |
|---|---|---|
| 1. Clinical and technical experts **define the use cases** for sharing information | Clinicians, business analysts, technical experts | [Chapter 3: the clinical process](03-ClinicalProcess.md), [Chapter 4: clinical pathways](04-ClinicalPathways.md), and the [strategic patterns](05-ProcessModels.md#strategic-patterns) of Chapter 5 |
| 2. Technical experts **write the specifications**, selecting and constraining established standards: IHE Profiles, compiled into the Technical Frameworks | Standards and informatics teams | The [five subdomains](05-ProcessModels.md#five-subdomains-standardised-by-ihe-and-hl7) of Chapter 5, and [Chapter 8: Core Data Model](08-CoreDataModel.md) |
| 3. Industry **implements** the specifications in its products | Suppliers | Parts 2, 3 and 4 (software and data engineering) |
| 4. IHE **tests** the products at supervised **Connectathons**; suppliers publish Integration Statements | Suppliers, with independent monitors | [Chapter 24: Monitoring Network Performance](24-MonitoringNetworkPerformance.md) covers the live network; conformance is tested before it |
{:.grid}

The cycle repeats each year: what is learnt in testing and deployment becomes
the next year's use cases. That is [Gall's law](02-DistributedIntegrationPatterns.md#the-journey-evolved-not-designed)
again: a working system evolved from a simpler working system.

## Delivery in the NHS: a Big Ball of Mud

Delivery in the NHS often becomes a
[Big Ball of Mud](05-ProcessModels.md#anti-pattern-big-ball-of-mud): many projects, each
reasonable on its own, joined by pairwise interfaces and local variants, with no structure
anyone can see. One reason is that nobody owns the whole. Without an owner, each organisation,
programme or standards group retreats to its own corner and builds its own piece, to its own
timeline, and the pieces don't fit.

The IHE process works because someone convenes it:
IHE's domain committees bring users and suppliers together every year. In the
NHS, the pathways and subdomains of Chapters 4 and 5 cross organisations (GP practices,
Trusts, pathology networks, Genomic Laboratory Hubs, national services), so
the owner has to be an **NHS cross-organisation owner**. At present there
isn't one: what that gap costs, with examples, is in
[Chapter 27: no cross-service owner of the pathway model](27-InformaticsIssues.md#no-cross-service-owner-of-the-pathway-model).

Until there is one, the same process can be followed at a smaller scale, by
what [Chapter 1 calls a clearing house](01-DiagnosticRailNetwork.md#who-forms-the-clearing-house):
NHS organisations that agree their use cases and the standards they use, then
ask their suppliers to build and test to them together.
The [standards delivery chain](#a-standards-delivery-chain-for-cancer-care)
below shows what that could look like for cancer, with the UK standards groups
(PRSB, openEHR UK, HL7 UK and IHE UK) each owning one link, and
[Chapter 27: recommendations](27-InformaticsIssues.md#recommendations) sets out
what we ask of NHS England.

> **Railway analogy:** [Chapter 1: How the railways fixed it](01-DiagnosticRailNetwork.md#how-the-railways-fixed-it): the operators agreed the shared rules first, and legislation followed

## A standards delivery chain for cancer care

> This section is one worked example of the
> [IHE process](#recommendation-follow-the-ihe-process), for cancer, with the UK
> standards groups each owning one link. It is what a group of NHS organisations
> could do while there is no NHS cross-organisation owner.

How a cancer pathway could be standardised end to end by joining up the UK
groups that already exist: **PRSB**, **openEHR UK**, **HL7 UK** and **IHE UK**.
Each organisation owns one link in a delivery chain, and each link ends in a
named artefact that becomes the input to the next. **Process** (workflow) and
**information** (content) are modelled in parallel lanes and reconciled in a
single interoperability model, following the pattern in
[How To Engineer Interoperability](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/HowToEngineerInteroperability.md). It
also shows where the European **Laboratory**, **Hospital Discharge** and
**Imaging Reports** fit.

![A standards delivery chain for UK cancer care](images/cancer-standards-chain.svg)

### The principle: one link, one owner, one artefact

Interoperability rarely fails because the standards don't exist. It fails
because the people who define *what* information matters, *how* it is
structured, *how* it moves and *how* systems coordinate work on separate
timelines with separate backlogs, and their outputs drift apart. Typical
examples are clinical headings that drift away from the FHIR profiles meant
to carry them, and openEHR templates and FHIR logical models that end up
competing.

### The chain

| Link | Lead | Question answered | Artefact handed on | Cancer example |
|---|---|---|---|---|
| **Need and scope** | NHS England cancer programme, Cancer Alliances, NDRS | Which problem are we solving, and for whom? | Clinical pathway, use cases, outcome measures | "The MDT outcome isn't reliably available to the GP and the treating trust within 24 hours" |
| *Process lane:* **Workflow requirements** | Clinicians and business analysts (Cancer Alliances, trusts) | How does the work actually happen today, and how should it happen? | Current and future process, actors, user stories | Who prepares the MDT list, who records the decision, who must be told and by when |
| *Process lane:* **Process model** | **IHE UK** (Volume 1, analysis and design) | Which actors, tasks, decisions and hand-offs make up the workflow? | BPMN, DMN, actor/transaction and sequence diagrams, task state models | MDT preparation → discussion → outcome → notification, as BPMN; referral triage rules as DMN |
| *Information lane:* **Information requirements** | **PRSB** | What do clinicians and patients need, in their own words? | Clinically endorsed headings, definitions and cardinality | MDT outcome, cancer referral, care plan / end-of-treatment summary, aligned with COSD and RCPath datasets |
| *Information lane:* **Data model** | **openEHR UK** | How exactly is each concept structured and coded? | Archetypes and templates in CKM, SNOMED CT bindings | TNM staging, histopathology synoptic, MDT decision, SACT regimen, performance status |
| **Interoperability model** (lanes rejoin) | **HL7 UK** (with NHS England for UK Core) and **IHE UK** (Volumes 2 and 3) | How do the workflow and the content travel between systems? | FHIR IG on UK Core, HL7 v2 where needed, IHE transactions and content mapping, UK national extensions, openEHR ↔ FHIR mapping | Condition, Observation (stage, biomarkers), CarePlan, DiagnosticReport, Task; XTB-WD, MHD / XDS, PIXm / PDQm, IUA / ATNA; mCODE as an international reference |
| **Test and assure** | IHE UK Connectathons, HL7 UK FHIR events, NHS England conformance | Does it work across vendors? | Test scripts, reference implementations, integration statements | Multi-vendor MDT scenario: PAS → MDT system → EPR → GP → shared care record |
| **Approve and adopt** | NHS England / DAPB, Cancer Alliances, techUK | Is it mandated, funded and procured? | Information standard notice, procurement clauses, rollout plan | MDT outcome exchange written into Cancer Alliance and ICS procurement |

```mermaid
flowchart LR
    N[Need and scope<br/>NHSE, Cancer Alliances, NDRS]
    subgraph PL [Process lane]
        W[Workflow requirements<br/>Clinicians, BAs] --> PM[Process model<br/>IHE UK Volume 1<br/>BPMN, DMN, actors]
    end
    subgraph IL [Information lane]
        P[Information requirements<br/>PRSB] --> O[Data model<br/>openEHR UK]
    end
    N --> W
    N --> P
    PM -. inform each other .- O
    PM --> IM[Interoperability model<br/>HL7 UK + IHE UK Vol 2/3]
    O --> IM
    IM --> T[Test and assure<br/>Connectathons, conformance]
    T --> A[Approve and adopt<br/>NHSE / DAPB, techUK]
    T -. defects return to the owning link .-> PM
    T -. defects return to the owning link .-> P
    EU[EU references<br/>Xt-EHR, HL7 Europe, IHE Europe] -. align, don't copy .-> IM
```

### Process modelling, in parallel with the information path

The two lanes are the two branches of
[Chapter 5: process and data](05-ProcessModels.md#process-and-data-two-branches): workflow and
information requirements, both starting from the same clinical pathway, reconciled in one
model. The business analysis products of the process lane, BPMN, DMN, actor and sequence
diagrams, task state models and user stories, are listed in
[Chapter 4: reading a pathway as a business analyst](04-ClinicalPathways.md#reading-a-pathway-as-a-business-analyst).

What the delivery chain adds is **who owns each lane**:

- The process lane is IHE **Volume 1** (analysis and design) work, carried out with clinicians
  and business analysts. IHE UK owns it, but it is not limited to re-using published IHE
  profiles: for a new pathway it produces the business analysis products first, then looks for
  existing profiles that fit, such as XDW / XTB-WD for tumour boards or the regional
  [Laboratory Testing Workflow](https://nw-gmsa.github.io/en/LTW.html). It then selects or
  defines IHE **Volume 2** transactions.
- The information lane is owned by PRSB (headings) and openEHR UK (archetypes and templates),
  and supplies IHE **Volume 3** content.
- The lanes are reconciled in the **interoperability model**, the step most likely to surface
  genuine disagreements. The joint board should expect and plan for them rather than assume
  they will resolve themselves.

### Practicalities: what each stage adds

The chain rarely starts from a blank sheet. Each stage adds a different kind
of value on top of what is already running, and each is worth having on its
own.

| Stage | What it usually looks like in practice | What it adds | Limits |
|---|---|---|---|
| **Process lane** (workflow) | Often **already delivered**: HL7 v2 orders and results (`OML`/`ORM`, `ORU_R01`) and **PDF reports** sent as `MDM_T02`, point to point through trust and regional integration engines | Writes down the workflow that already works, then standardises the actors, triggers, routing and identifiers, and closes the order-to-report loop | Content is mostly narrative or PDF, every sender does it slightly differently, and messages only go to recipients known in advance |
| **Information lane** (content) | **Structured, coded data**: SNOMED CT, LOINC, TNM staging, synoptic pathology | Data can be used for MDT preparation, decision support, COSD and research rather than only read. It can often be carried in the existing HL7 v2 messages as coded `OBX` segments, so it adds value without changing the transport (see [Narrative Reports and Discrete Results](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/proposals/NarrativeAndDiscreteResults.md)) | Still messaging: the sender decides who receives the data, and each recipient keeps its own copy |
| **FHIR + IHE** (interoperability model) | **Data sharing** through the [HL7 Europe Health Data API](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/): document access (IHE MHD ITI-67 / ITI-68, publication via ITI-105), resource access (IPA, IHE QEDm), patient lookup (PDQm) and authorisation (IUA, SMART Backend Services) | Any authorised consumer, such as the MDT, the treating trust, the GP, a shared care record or the patient, can **find and retrieve** data when they need it. Reports are available as documents (Patient Summary, Laboratory Report, Hospital Discharge Report, Imaging Report, found by LOINC document type) or as individual resources (`DiagnosticReport`, `Observation`, `Condition`). See [FHIR Resource Access and FHIR Document Access](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/FHIRResourceAndDocumentAccess.md) | Needs a FHIR repository or API and authorisation infrastructure in place |

**Why HL7 v2 can't solve data sharing.** HL7 v2 is messaging: the sender decides who receives
the data. Sharing needs a find-and-retrieve model, which is what the Health Data API provides
(see [Chapter 14: messages move, depots keep](14-SharedCareRecordsAndSPR.md#messages-move-depots-keep)).

**The practical route is to build on HL7 v2, not replace it.**

1. Keep HL7 v2 messaging for the workflow that already works.
2. Enrich those messages with coded data from the information lane.
3. Build a FHIR repository from the same messages and expose it through the Health Data API.

This gives data sharing without changing every sending system. See
[HL7 v2 Standardisation](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/HL7v2StandardisationArticle-Short.md) for how
this has been done for North West genomics, and
[Chapter 16: structured data in HL7 v2](16-EUReportsAndSPR.md#structured-data-in-hl7-v2-results-alongside-the-narrative).

**Cancer example**

- *Today:* the MDT outcome is a PDF sent to the GP as an `MDM_T02` message.
- *With the information lane:* diagnosis, stage and treatment intent travel as coded data in the same message.
- *With FHIR + IHE:* the MDT outcome and the laboratory and imaging reports behind it are available through the Health Data API. The treating trust, the GP and the shared care record can each retrieve the current version when they need it, rather than relying on whatever copy was sent to them.

**The Single Patient Record is heading the same way.** NHS England's Single Patient Record has
the same split between documents (the National Record Locator) and data (the Patient Data
Manager), so a service built to the Health Data API patterns should fit it as well: see
[Chapter 16: EU Reports and the NHS England Single Patient Record](16-EUReportsAndSPR.md) and
[Chapter 27, 2.5: national services are designed service by service](27-InformaticsIssues.md#25-national-services-are-designed-service-by-service).
The Health Data API is a ballot version (1.0.0-ballot, STU1), and the SPR design is still
developing.

### Where NHS Trusts and diagnostic services fit

The standards bodies own the links of the chain, but they don't deliver
care or run the systems. **NHS Trusts** and **diagnostic services**
(pathology networks, imaging networks, Community Diagnostic Centres and
Genomic Laboratory Hubs) take part at every link. They are the source of the
requirements, the experts who check the models, the producers and consumers
of the reports, and in the end the organisations that deploy the standard.

| Link | NHS Trusts | Diagnostic services |
|---|---|---|
| **Need and scope** | Cancer managers, MDT coordinators and clinical leads raise the problem and help set priorities with the Cancer Alliance | Pathology and imaging network leads raise turnaround, requesting and reporting problems |
| **Workflow requirements** (process lane) | Clinical and business analyst staff describe today's process, including manual steps and workarounds, and test the future process | Laboratory and radiology staff describe requesting, specimen and image handling, reporting and result routing |
| **Process model** (process lane) | CCIOs and clinical informaticians review the BPMN and DMN models | Laboratory and imaging informaticians check that the actors and transactions match their LIMS, RIS and PACS |
| **Information requirements** (information lane) | Clinicians take part in PRSB consultations | Pathologists and radiologists bring the RCPath and RCR dataset requirements |
| **Data model** (information lane) | Clinical informaticians review archetypes and templates in CKM | Domain experts review laboratory and imaging archetypes |
| **Interoperability model** | Integration teams and regional integration engines check the specs can be built; EPR suppliers comment on profiles | LIMS, RIS and PACS suppliers comment on profiles and transactions |
| **Test and assure** | Pilot sites; trusts and their suppliers take part in Connectathons | Pilot networks; LIMS, RIS and PACS suppliers take part in Connectathons |
| **Approve and adopt** | Deploy and configure, carry out DCB0160 clinical safety assessment, collect benefits evidence, add the standard to procurement | Deploy in LIMS, RIS and PACS, carry out DCB0160, report on turnaround and completeness |

**Producers and consumers of the shared reports**

| Report | Produced by | Consumed by |
|---|---|---|
| Laboratory Report | Pathology networks and GLHs (LIMS) | Requesting clinician, MDT, GP, shared care record |
| Hospital Discharge Report | Trusts (EPR) | GP, community services, treating trust, shared care record |
| Imaging Report | Imaging networks and CDCs (RIS / PACS) | Requesting clinician, MDT, treating trust, shared care record |

**The regional layer.** Trusts and diagnostic services rarely meet the
national standards directly. For diagnostics, a division of roles is already emerging: NHS
England Genomics assures content, in the way HL7 does, and NW Genomics adapts IHE LTW for
regional workflow, in the way an IHE national deployment committee does (see
[Chapter 27, 3.4: a natural division of standards work](27-InformaticsIssues.md#a-natural-division-of-standards-work)). Integrated Care Systems, Cancer Alliances,
pathology and imaging networks, regional integration engines and shared care
records sit between them. They turn the national standards into regional
implementation guidance and integration (as this IG does for North West
genomics). They also feed what they learn from deployment back up the chain.

Manufacturers carry out DCB0129 clinical safety assessment for their
products. The deploying trusts and diagnostic services carry out DCB0160, so
both need to be involved before go-live, not only at the end.

### Worked example: the MDT outcome

This picks up the
[Cancer MDT use case in Chapter 5](05-ProcessModels.md#cancer-mdt-imaging-pathology-and-genomic-reports-together),
which maps today's MDT onto IHE actors, and asks who would standardise it. The two lanes run at
the same time:

**Process lane**

1. **Clinicians and business analysts** map how MDTs run today across the trusts in scope: how cases are listed, who prepares imaging and pathology, how the decision is recorded and who is told.
2. **IHE UK** turns this into a BPMN model of MDT preparation → discussion → outcome → notification, DMN tables for who must be notified, a task state model for the MDT case, and an actor/transaction diagram that maps the systems onto XTB-WD and MHD actors.

**Information lane**

1. **PRSB** brings together oncologists, clinical nurse specialists, pathologists, GPs and patients to agree the MDT outcome headings: diagnosis, stage, performance status, treatment intent, recommended plan, key worker, and whether the patient has been informed.
2. **openEHR UK** models each heading, reusing international archetypes such as TNM staging and Problem/Diagnosis, specialising only where the UK needs to, and publishes an *MDT Outcome* template.

**Lanes rejoin**

1. **HL7 UK and IHE UK** produce the interoperability model: FHIR profiles built on UK Core for the content and the MDT case `Task`, IHE transactions for the workflow (XTB-WD, MHD, PDQm, IUA/ATNA), and the published template-to-FHIR mapping. Conflicts between the lanes, for example a "patient informed" heading with no step in the process that captures it, are resolved here.
2. **Connectathon**: MDT system vendors, EPR suppliers, GP systems and shared care record platforms test the workflow and the content together, end to end. Each defect goes back to the link that owns it.

The same pattern repeats for the rest of the pathway: referral and the
Faster Diagnosis Standard, diagnostics, treatment (SACT, radiotherapy,
surgery) and personalised stratified follow-up.

### Shared report layer: Laboratory, Discharge and Imaging Reports

The EHDS sets out priority categories for the European EHR Exchange Format:
the **Patient Summary** and **ePrescription/eDispensation**, followed by the
**Laboratory Report**, **Hospital Discharge Report** and **Imaging Report**.
The UK is not bound by EHDS, but vendors sell into both markets, cross-border
care (Northern Ireland and Ireland) and research need it, and aligning now
costs far less than retrofitting later. See also
[Data Security - EHDS](https://nw-gmsa.github.io/en/DataSecurity.html#european-health-data-space-ehds).

What each report contains, and how it travels today, is in
[Chapter 16](16-EUReportsAndSPR.md). These reports are **not cancer-specific work**. A cancer pathway uses them
heavily, but so does every other pathway, so they are built once through the
same chain and reused everywhere.

| | **Laboratory Report** | **Hospital Discharge Report** | **Imaging Report** |
|---|---|---|---|
| **Use in cancer care** | Histopathology and cytology, tumour markers, genomics, SACT pre-treatment bloods | Surgical admissions, acute oncology, end-of-life care | Staging CT, MRI and PET-CT, response assessment, surveillance |
| **PRSB** | Diagnostic report headings aligned to the European sections | Start from the existing eDischarge / Transfer of Care standard; gap analysis against the European headings | Report headings (indication, technique, findings, impression, recommendation) plus cancer staging elements |
| **openEHR UK** | International laboratory archetypes; RCPath cancer synoptic templates as specialisations | Discharge template from existing archetypes (problems, procedures, medications, follow-up) | Imaging archetypes; TNM, response criteria and lesion measurements for cancer |
| **HL7 UK** | UK Core-derived profiles checked against HL7 Europe Laboratory; aligned with NHS pathology FHIR and terminology (SNOMED CT, LOINC, PaLM) | Composition conformant with both UK Core and HL7 Europe HDR | DiagnosticReport / ImagingStudy aligned to HL7 Europe Imaging; decide the FHIR ↔ DICOM SR relationship |
| **IHE UK** | IHE Laboratory / PaLM workflow; sharing via MHD or XDS | MHD / XDS, PDQm / PIXm, IUA / ATNA | XDS-I / MADO so the report links to the images; IHE Radiology workflow |
| **Testing focus** | Results reaching requester, GP and MDT | Trust to GP and community, shared care record | Report and images reaching the MDT and treating trust |

For each report, a gap analysis against Xt-EHR and HL7 Europe leads to one
of three recorded decisions: **adopt as-is**, **adopt with a UK extension**,
or **deliberately differ** (with the reason).

Suggested order: Laboratory first (highest volume, feeds everything else),
Imaging next (critical for staging, most complex image linkage), Discharge
last (the UK starting point is strongest).

The cancer pathway then only adds what is genuinely cancer-specific:
synoptic pathology, TNM staging and response assessment. The MDT outcome
*references* the same laboratory and imaging report instances rather than
modelling them again.

> **Railway analogy:** [Chapter 1: The Channel Tunnel](01-DiagnosticRailNetwork.md#the-channel-tunnel)

### Making it work

1. **A joint pathway board** - one named lead per organisation, a clinical lead and a Cancer Alliance sponsor, owning **one prioritised backlog, not four**.
2. **Agree early where each model lives** - PRSB owns *meaning*, openEHR owns *detailed structure and terminology binding*, IHE Volume 1 owns *process*, FHIR owns *exchange shape*, IHE Volumes 2 and 3 own *interaction*.
3. **Traceability** - every FHIR element traces back to a clinical heading and an openEHR path, and every IHE transaction traces back to a BPMN task or hand-off, held in a shared repository so the impact of a change is visible downstream.
4. **One shared calendar** - process modelling workshops, PRSB consultation, CKM review, HL7 UK ballot and IHE UK Connectathon timed so each output lands just before the next link needs it, with both lanes reaching the interoperability model together.
5. **Use the groups that already exist** - which issues HL7 UK, IHE UK and PRSB could each take on is set out in [Chapter 27: could existing groups be used?](27-InformaticsIssues.md#question-for-nhs-england).
6. **Named European liaisons** - HL7 UK with HL7 Europe, IHE UK with IHE Europe, openEHR UK with the international archetype community, PRSB giving clinical sign-off on any divergence.
7. **Secondary uses** - NDRS maps COSD, Cancer Waiting Times and the SACT dataset to the same models, so direct-care data feeds national datasets without re-keying.

> **Railway analogy:** [Chapter 1: How the railways fixed it](01-DiagnosticRailNetwork.md#how-the-railways-fixed-it)

### Pitfalls

The modelling pitfalls, such as modelling the data without the workflow or starting straight at
FHIR, are in
[Chapter 5: process and data](05-ProcessModels.md#process-and-data-two-branches). The delivery
pitfalls are:

- **Bringing IHE in late** - process, identity, consent and transport decisions often force changes to the content model.
- **No conformance test or procurement hook** - the standard won't be adopted.
- **Over-specialising** - cancer work should strengthen the shared core, not fork it.

### Start small

Take **one step, the MDT outcome**, through both lanes with a small number
of pilot trusts and diagnostic services: a BPMN process model alongside PRSB
headings and an openEHR template, reconciled into FHIR profiles and IHE
transactions, and tested at a multi-vendor Connectathon. A three-to-six-month pilot shows whether the governance model
works before it is scaled to the whole pathway.

> **Railway analogy:** [Chapter 1: Who forms the clearing house?](01-DiagnosticRailNetwork.md#who-forms-the-clearing-house)

## Summary

- Chapters 3 to 5 are preparation: two up, one up, then our own task. In military terms, battle
  procedure; in software terms, the preliminary analysis and requirements definition of
  waterfall. It stops a project jumping straight to technology, without asking any one team to
  boil the ocean.
- Delivery splits into three disciplines: software engineering (Parts 2 and 3), data
  engineering (Part 4) and health informatics (Part 5), all starting from the same analysis.
- We recommend the IHE process, because it has the same shape: use cases, profiles,
  implementation and testing, repeated each year.
- NHS delivery often becomes a Big Ball of Mud because nobody owns the whole. The IHE process
  needs an NHS cross-organisation owner, and at present there isn't one.
- Until there is, a group of NHS organisations can follow the same process: the standards
  delivery chain for cancer is one example.

## Further reading

- [Chapter 5: Analysis Patterns](05-ProcessModels.md): the patterns delivery starts from, and the Big Ball of Mud
- [Chapter 27: recommendations](27-InformaticsIssues.md#recommendations): what we ask of NHS England
- [Chapter 1: who forms the clearing house?](01-DiagnosticRailNetwork.md#who-forms-the-clearing-house)

## References

1. [IHE Process](https://www.ihe.net/about_ihe/ihe_process/), IHE International
2. [How To Engineer Interoperability](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/HowToEngineerInteroperability.md): the use case format and Base, Core and Specialty pattern the delivery chain applies
3. [PRSB Standards](https://theprsb.org/standards/), [openEHR Clinical Knowledge Manager](https://ckm.openehr.org/ckm/), [HL7 UK Core](https://simplifier.net/hl7fhirukcorer4) and [IHE Technical Frameworks](https://profiles.ihe.net/)
4. [BPMN 2.0](https://www.omg.org/spec/BPMN/2.0.2/) and [DMN](https://www.omg.org/dmn/) (OMG)
5. Brian Foote and Joseph Yoder, [Big Ball of Mud](http://www.laputan.org/mud/) (1997)
6. Michael Nygard, [Documenting Architecture Decisions](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions) (2011)
