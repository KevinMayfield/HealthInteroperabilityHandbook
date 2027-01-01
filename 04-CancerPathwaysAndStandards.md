# Cancer Pathways and a Standards Delivery Chain

<div class="alert alert-danger" role="alert">
This is for information/analysis purposes only and is not a planned piece of work. It is not clinically validated, does not represent actual service behaviour, and is a draft for discussion.
</div>

[Chapter 3](03-ClinicalPathways.md) drew a diagnostic pathway, the 28-day
colorectal pathway, as a software architecture. This chapter gives that
architecture its **context**: one up, the clinical pathway it belongs to, and
two up, the patient and the practitioners caring for them. It is less about how software is delivered than about why each piece
exists, although the standards delivery chain in
[Part 2](#part-2-a-standards-delivery-chain-for-cancer-care) is kept: the
whole handbook rests on a delivery model, and this is where it is described.
It is the largest chapter in Part 1, and you can skim it on a first reading
and come back to it after Parts 2 and 3.

## Why such a big pathway, so early

Most of this handbook is about one part of the work: a diagnostic test
ordered, carried out and reported. So why describe a whole cancer pathway
before any of it?

The reason is the [second law](00-Introduction.md#second-law-why-is-more-important-than-how):
**why is more important than how**. A team that only sees its own piece of
work can build it well and still build the wrong thing. That is the
**out-of-context trap**: a design that looks right in isolation, built without
knowing what it is part of (see the
[discharge notification example](#an-example-the-discharge-notification) below).

Military orders deal with the same problem. In British Army and NATO
doctrine, orders give a unit the intent of the commanders **one up** and **two
up**: the two levels above it. The unit knows its own task, the purpose of
the task it is part of, and the wider fight, so it can act sensibly when
things don't go to plan. This chapter does the same for the handbook:

| Level | In military orders | In this handbook |
|---|---|---|
| **Own task** | What my unit must do | One loop: a genomic or pathology order, carried out and reported (Parts 2 and 3) |
| **One up** | The task of the formation above me | The **clinical pathway** the loop belongs to: here the cancer pathway, through Diagnosis, Treatment and After Treatment, across GPs, hospitals, laboratories, community services and national services |
| **Two up** | The wider operation | The **patient and the practitioners** caring for them. A patient is on several pathways at once, and a practitioner works across many patients and pathways, so what they need (identity, orders, reports, documents and care plans) is shared across every pathway, not built for one |
{:.grid}

### An example: the discharge notification

A development team is asked to deliver a **discharge notification**. It is a
simple, mostly solved problem: an HL7 v2 `ADT` event (`ADT_A03`, discharge)
saying that the patient has been discharged, or a pre-discharge event saying
that they are about to be.

Without context, the requirement grows. Clinicians ask for the discharge
notes to be added, then the diagnoses, then the medications. Gradually the
`ADT_A03` starts to describe the entire episode, and the notification turns
into a **discharge report**, carried in a message that was never designed
for it.

- **One up** shows the discharge process the notification belongs to. It
  includes a discharge report (a Transfer of Care document, or an HL7 Europe
  Hospital Discharge Report), so any clinician looking at the process can see
  that the notes they want are **in the report, not the notification**.
- **Two up** shows the patient and the practitioners. They receive
  laboratory and imaging reports on every pathway, not just this one, and
  those reports are delivered by their own loops, so nobody asks for them to
  be added to the discharge notification too.

With that context, the notification stays what it should be: a simple event
saying "the patient is about to be discharged" or "the patient has been
discharged". The report, and the results, travel in the messages and
documents designed for them.

### Context for non-engineers, too

The same context protects people who aren't engineers. A clinician, a
service manager or a project sponsor sees a requirement in clinical terms,
"we need the discharge information", and has no reason to know whether it
belongs in a notification, a report or a results feed. Many technical
managers are in a similar position: experienced in part of the engineering
space, but not all of it. Without the wider picture, a sensible clinical
request can turn into a confused engineering one, as it did with the
discharge notification.

A pathway they recognise, with the technical pieces placed on it, lets
everyone see what each piece is for. Clinicians can see where the
information they want already lives. Managers can see which team, message or
document is responsible for it, and which requests to push back to another
part of the pathway.

The wider pathway is described **briefly**, to give context, not as a
specification. The aim is that developers, analysts and integration engineers
know where their work fits, what the services either side of them are doing,
and why the network is built the way it is.

This chapter opens with [the same bricks, a bigger build](#the-same-bricks-a-bigger-build):
how the network described in Parts 2 and 3 scales to a complex pathway like
cancer. It then has two parts:

- [Part 1](#part-1-where-diagnostic-testing-fits-in-a-cancer-pathway) follows a patient's cancer journey through **Diagnosis**, **Treatment** and **After Treatment**, and shows where diagnostic and genomic testing fits, and how reports and results move between the people involved.
- [Part 2](#part-2-a-standards-delivery-chain-for-cancer-care) shows how that pathway could be standardised end to end, by joining up the UK standards groups that already exist.

## References

1. [Macmillan Cancer Support - Cancer information and support](https://www.macmillan.org.uk/cancer-information-and-support) - the Diagnosis / Treatment / After Treatment structure Part 1 follows
2. [Getting It Right First Time (GIRFT) Best Practice Timed Diagnostic Cancer pathways](https://gettingitrightfirsttime.co.uk/wp-content/uploads/2024/03/BestPracticeTimedDiagnosticCancerPathwayssummary-guide-March-24-V3.pdf)
3. [macmillan.org.uk - Genomic Tests on the bowel cancer cells](https://www.macmillan.org.uk/cancer-information-and-support/bowel-cancer/tests-on-the-bowel-cancer-cells)
4. [NICE DG27 Molecular testing strategies for Lynch syndrome in people with colorectal cancer](https://www.nice.org.uk/guidance/dg27)
5. [Inherited MMR deficiency (Lynch syndrome) - R210](https://nw-gmsa.github.io/en/Questionnaire-GenomicTestReport.html#inherited-mmr-deficiency-lynch-syndrome---r210)
6. [ctDNA NHS England Unified Genomic Record (UGR)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md) - the source of the After Treatment ctDNA monitoring pathway below
7. [PRSB Standards](https://theprsb.org/standards/) - clinical headings for records and documents
8. [openEHR Clinical Knowledge Manager](https://ckm.openehr.org/ckm/) - archetypes and templates
9. [HL7 UK Core](https://simplifier.net/hl7fhirukcorer4) - FHIR base profiles for England
10. [IHE Technical Frameworks](https://profiles.ihe.net/) - including XTB-WD (tumour board workflow), MHD, XDS, XDS-I, PDQm, IUA and ATNA
11. [European Health Data Space (EHDS)](https://health.ec.europa.eu/ehealth-digital-health-and-care/european-health-data-space-regulation-ehds_en) - priority categories of the European EHR Exchange Format
12. [Xt-EHR](https://www.xt-ehr.eu/) - EU Joint Action, logical models for the EHDS priority categories
13. HL7 Europe [Laboratory Report](https://build.fhir.org/ig/hl7-eu/laboratory/), [Hospital Discharge Report](https://build.fhir.org/ig/hl7-eu/hdr/) and [Imaging Report](https://build.fhir.org/ig/hl7-eu/imaging/) implementation guides
14. [How To Engineer Interoperability](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/HowToEngineerInteroperability.md) - the Use Case format and Base → Core → Specialty pattern Part 2 applies
15. [Clinical Document Display Guidance](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/ClinicalDocumentDisplayGuidance.md) - presentation of the reports described here
16. [BPMN 2.0](https://www.omg.org/spec/BPMN/2.0.2/) and [DMN](https://www.omg.org/dmn/) (OMG) - process and decision modelling notations
17. [IHE XDW](https://profiles.ihe.net/ITI/TF/Volume1/ch-30.html) and XTB-WD - IHE cross-enterprise workflow and workflow definitions
18. [BPMN for HODS](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/reference/NorthWestChildrensCancer/BPMN%20for%20HODS.xml) - an existing regional BPMN example (Haematology Oncology Diagnostics)
19. [HL7 Europe Health Data API 1.0.0-ballot](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/) - document and resource access for EHDS data
20. [FHIR Resource Access and FHIR Document Access](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/FHIRResourceAndDocumentAccess.md), [Narrative Reports and Discrete Results](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/proposals/NarrativeAndDiscreteResults.md) and [HL7 v2 Standardisation](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/HL7v2StandardisationArticle-Short.md) - related regional pages

## The same bricks, a bigger build

Parts 2 and 3 are built around one journey: an order goes out, a report
comes back to whoever asked for it, matched to the original order. A
hospital orders a genomic test, the lab reports, the loop closes. Along the
way they agree the gauge, standardised the wagons, built an integration
engine, a directory, the patient identifiers, the station announcements and
the yards where reports are kept.

A cancer pathway is not one journey. It is many journeys, running at the same
time, over months, across several organisations. It might look as if it needs
a new and much more complicated network. It doesn't. It needs the same
network, carrying more trains.

Think of it as Lego. If every brick had to be engineered for each model, a
complex model would mean a complex engineering problem, brick by brick. Lego
works because the bricks were standardised first: the studs are the same on
every brick, so any brick fits any other, and a bigger model is a matter of
assembly, not engineering. That is what Parts 2 and 3 do.
Standardising the HL7 v2 and FHIR wagons early on (the patient, the specimen,
the order, the result and the report) was standardising the bricks. A cancer
pathway is a more technical Lego model, built from the same bricks.

### Loops that run in parallel

The [Part 1](#part-1-where-diagnostic-testing-fits-in-a-cancer-pathway)
diagrams draw the cancer pathway as a line: Diagnosis, then Treatment, then
After Treatment. That is how a patient experiences it, but underneath, orders,
results and interventions run **in parallel**, and new ones are triggered
along the way:

- A **colorectal cancer diagnosis** triggers a staging CT, an MDT discussion
  and a genomic test, and at the same time a **dietetic referral** for
  nutrition and prehabilitation before surgery.
- A **genomic result** confirming Lynch syndrome triggers a referral for
  **genetic counselling**, and family letters to relatives in other regions.
- Each **cycle of chemotherapy** triggers pre-treatment blood tests, and the
  care plan may lead to **supportive medicines** prescribed by the GP.
- A **deterioration** during treatment, such as a fall or a rising frailty
  score, triggers a referral to a **community falls service**, outside the
  planned pathway altogether.
- **Follow-up** triggers ctDNA monitoring, which may trigger further imaging
  and a return to the MDT.

```mermaid
flowchart LR
    REF["GP referral"] --> DX["Diagnosis<br/>colonoscopy, pathology,<br/>genomics"]
    DX --> MDT["MDT outcome<br/>Care Plan"]
    MDT --> TX["Treatment<br/>surgery, SACT"]
    TX --> FU["After Treatment<br/>follow-up"]

    DX -.->|"referral"| DIET["Dietetics<br/>nutrition,<br/>prehabilitation"]
    DX -.->|"referral"| GC["Genetic<br/>counselling"]
    TX -.->|"lab order"| BLOODS["Pre-treatment<br/>bloods"]
    TX -.->|"prescription"| RX["Supportive<br/>medicines"]
    TX -.->|"deterioration<br/>event"| FALLS["Community<br/>falls service"]
    FU -.->|"lab order"| CT["ctDNA<br/>monitoring"]
    CT -.->|"result"| MDT

    classDef purple fill:#E1D5E7;
    classDef yellow fill:#FFF2CC;
    classDef pink fill:#F8CECC;
    classDef green fill:#D5E8D4;
    classDef blue fill:#DAE8FC;

    class REF pink
    class DX,BLOODS,CT purple
    class MDT green
    class TX,FU blue
    class DIET,GC,RX,FALLS yellow
```

Most of these are the **closed-loop referrals** described in
[chapter 7](07-CoreDataModel.md#closing-the-loop-identifiers)
and [chapter 26](26-InformaticsIssues.md#11-the-closed-loop): a request goes
out, it is accepted or rejected, and an outcome comes back to whoever made the
request. A blood test, a dietetic referral and a falls referral differ in
their content, not in their shape.

| Loop | Triggered by | Request | Outcome | Same brick as |
|---|---|---|---|---|
| Pathology and genomics | Referral, reflex from pathology | Laboratory order (`LAB-1`, `OML_O21`) | Laboratory report (`LAB-3`, `ORU_R01`) | IHE LTW and ILW ([chapter 7](07-CoreDataModel.md)) |
| Staging imaging | Diagnosis, MDT | Imaging order (`RAD-2`, `OMG_O19`) | Imaging report (`ORU_R01`) | IHE RAD, same order and report pattern |
| Dietetics | Diagnosis, planned surgery | Referral (`ServiceRequest`, `REF_I12`) | Clinic letter (Transfer of Care, `MDM_T02`) | IHE 360X closed-loop referral |
| Genetic counselling | Genomic result | Referral | Clinic letter, family letter | IHE 360X closed-loop referral |
| Pre-treatment bloods | Each SACT cycle | Laboratory order | Laboratory report | IHE LTW |
| Supportive medicines | Care plan | Prescription (EPS) | Dispense notification | EPS: prescription out, dispense back |
| Falls assessment | Deterioration event | Referral to community falls service | Assessment outcome | IHE 360X closed-loop referral |
| ctDNA monitoring | Follow-up schedule | Genomic order (GOMS) | Genomic report (UGR) | IHE LTW, via GOMS |

In FHIR terms every row is the same [FHIR Workflow](https://hl7.org/fhir/R4/workflow.html)
pattern: a request (`ServiceRequest` or `MedicationRequest`), a `Task` that
tracks it, and an event that records what was done (`DiagnosticReport`,
`Observation`, `Procedure`, `MedicationDispense`). In HL7 v2 terms it is an
order message out and a result or document message back.

### National ticket offices

[Chapter 1](01-DiagnosticRailNetwork.md#whats-already-on-our-network) called
the Genomic Order Management Service (GOMS) a **national ticket office**: a
national place to book a through ticket for a genomic test. A cancer pathway
uses several ticket offices, and they all work the same way.

| Ticket office | What it issues | Where the journey runs | What comes back |
|---|---|---|---|
| **NHS e-Referral Service (eRS)** | A referral and outpatient booking | GP to hospital clinic | Clinic letter, via MESH or Transfer of Care |
| **Electronic Prescription Service (EPS)** | A prescription | Prescriber to any community pharmacy | Dispense notification |
| **Genomic Order Management Service (GOMS)** | A genomic test order | NHS Trust to Genomic Laboratory Hub | Genomic report, copied to the UGR |

A ticket office issues the ticket. It doesn't run the trains. The work still
happens on the lines: the clinic, the pharmacy and the laboratory each do
their part, and the outcome still has to make its way back to the person who
asked. So each ticket office is a **closed loop with a national booking step
in the middle**, not a different kind of journey.

That has two consequences for the network:

- **Connect to each ticket office once.** A Trust shouldn't build a separate
  connection to eRS, EPS and GOMS, each in its own style
  ([chapter 26, 2.1](26-InformaticsIssues.md#21-one-cancer-pathway-many-national-services)).
  The regional integration engine's
  [Messaging Gateway](06-ImplementationPatterns.md#4-messaging-gateway-one-way-to-reach-every-external-api)
  can do it once for everyone, and translate to the same wagons.
- **Not every journey has a ticket office.** eRS is only available to GPs, so
  a hospital-to-hospital referral, such as genomics to genetic counselling, or
  an acute team to a community falls service, has no national booking step.
  These loops still need to close, and the network carries them directly.

### Same principles, wider scope

As the scope widens, from a single diagnostic test to a whole cancer pathway,
the principles of Parts 2 and 3 still apply:

| Principle | Chapter | On a cancer pathway |
|---|---|---|
| **Agree the gauge**, standard wagons | [7](07-CoreDataModel.md) | Every loop uses the same order and report shape. Only the content changes: TNM staging and synoptic pathology are new cargo in standard wagons |
| **One engine per region**, connected as a mesh | [6](06-ImplementationPatterns.md) | Loops cross Trusts, community services, GLHs and regions without a new connection for each |
| **Directory and routing** | [9](09-DirectoryServicesAndRouting.md) | Which dietetic or falls service covers this patient's address, as well as which lab takes which test |
| **Identify the patient**, NHS Number and MRN | [7](07-CoreDataModel.md#the-patient-wagon) | The same patient, matched in every organisation the pathway touches |
| **Station announcements** | [8](08-EventNotifications.md) | Pathway events as well as test events: diagnosis communicated, MDT outcome agreed, deterioration flagged. One event model, several carriers |
| **Depots and yards**: shared care records, NRL, UGR | [13](13-SharedCareRecordsAndSPR.md) | Each loop only shares its report between two parties. The yards are where every loop's reports become visible to the whole care team |
| **The telegraph** | [23](23-MonitoringNetworkPerformance.md) | Cancer Waiting Times and the Faster Diagnosis Standard measured from the same events, not re-keyed |
| **Tracking the wagons** | [10](10-TrackingTheWagons.md) | Biopsies and blood samples followed from collection to the lab |

The one thing the pathway adds is a way of **linking the loops together**. A
single loop is held together by its order numbers. A pathway needs an
identifier above the order: which period of care, which pathway, which care
plan each loop belongs to, so the MDT can see all of them together. In FHIR,
each request can point to the care plan it fulfils (`basedOn` a `CarePlan`,
or an `EpisodeOfCare`). HL7 v2 has the spell number and the order group
number, but nothing that spans a whole cancer pathway. See
[chapter 26, 1.2: pathway identifiers](26-InformaticsIssues.md#12-pathway-identifiers)
and the
[executive summary on pathway identifiers](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/NHSEnglandChangeRequest-ExecutiveSummary.md).

### Assembly, not engineering

Because the bricks are standard, adding a new loop to the pathway is assembly.
A dietetic referral or a falls referral needs its content agreed (what the
dietitian or the falls team needs to know, captured as a
[data requirements model](07-CoreDataModel.md#the-data-contract)),
but it reuses the same order and report shape, the same identifiers, the same
announcements, the same engine and the same yards. Nothing new has to be
built underneath it.

What the pathway does need is the instructions: which loops run when, what
triggers them and who must be told. That is the process model in
[Part 2](#part-2-a-standards-delivery-chain-for-cancer-care), the BPMN
diagrams and DMN decision tables. In Lego terms it is the instruction booklet;
in railway terms it is the timetable, with connecting trains, some running at
the same time. Either way, it is written against bricks and rolling stock that
already exist.

It also explains the pitfall
[Part 2 warns about](#pitfalls): **over-specialising**. If cancer work builds
its own bricks, the next complex pathway (heart failure, frailty, maternity)
has to build them again. If it strengthens the shared ones, the next pathway
gets them for free.

> **Railway analogy:** [Chapter 1: From a genomic network to a diagnostic network](01-DiagnosticRailNetwork.md#from-a-genomic-network-to-a-diagnostic-network) · [Chapter 1: What's already on our network](01-DiagnosticRailNetwork.md#whats-already-on-our-network)

## Part 1: Where diagnostic testing fits in a cancer pathway

This part pulls
together several of this IG's other diagnostic testing and
treatment-monitoring use cases - a genomics test following on from a
pathology test order can often
occur around cancer, and cancer referrals bring their own notification
patterns. Rather than a single pathway, it follows the same simple
three-stage structure Macmillan Cancer Support uses on
[macmillan.org.uk/cancer-information-and-support](https://www.macmillan.org.uk/cancer-information-and-support) -
**Diagnosis**, **Treatment**, and **After Treatment** - and shows where
genomic/genetic testing fits within each, using worked examples from the
[Pathology to Genomics Reflex](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md) and
[Haemato-Oncology Diagnostic Pathway](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/HaematoOncologyPathway.md#haematological-malignancy-diagnostic-services)
use cases.

### Clinical Pathway Overview

This part illustrates three separate clinical pathways, each showing where
genomic/genetic testing fits within a patient's wider cancer journey - see
[Current Process](#current-process) below for the full Diagnosis/Treatment/After
Treatment breakdown of each:

- **Diagnosis** - the Colorectal Cancer diagnostic pathway, where a genomic test on the tumour sample can confirm the diagnosis and identify an inherited condition (Lynch syndrome).
- **Treatment** - the NHS North West Children Cancer example, illustrating how laboratory results (genomic tests follow a similar pattern) reach everyone who needs to act on them during ongoing treatment.
- **After Treatment** - a ctDNA monitoring pathway, using a follow-up blood test to look for early signs the cancer may be returning.

### Actors

| IHE Actor                                                                                                                   | Role                                    |
|----------------------------------------------------------------------------------------------------------------------------------|------------------------------------------|
| [Order Placer](https://nw-gmsa.github.io/en/ActorDefinition-OrderPlacer.html) / [Order Result Tracker](https://nw-gmsa.github.io/en/ActorDefinition-OrderResultTracker.html) | Primary Treatment Centre (PTC) - requests testing, acts on results |
| *(no IHE actor defined for this role yet)*                                                                                          | Community Nurse / POSCU - specimen collection, notification relay |
| [Order Filler](https://nw-gmsa.github.io/en/ActorDefinition-OrderFiller.html)                                                                                     | Laboratory - performs testing, writes laboratory report |
{:.grid}

### Transactions

This part is cross-cutting narrative rather than its own transaction set - see the
`LAB-1`/`LAB-3`/`LAB-35`/`LAB-36` transactions on
[Pathology to Genomics Reflex](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/PathologyToGenomicsReflex.md) and
[Haemato-Oncology Diagnostic Pathway](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/HaematoOncologyPathway.md) for the
underlying genomics ordering transactions these cancer pathways occur within.

### Current Process

Genomic and genetic testing does not happen at just one point in a cancer
pathway - it can help confirm a diagnosis, choose or adjust treatment, and
watch for the cancer coming back afterwards. The three sections below follow
Macmillan's own structure for
[cancer information and support](https://www.macmillan.org.uk/cancer-information-and-support),
so a family carer or patient reading this alongside a Macmillan guide can see
where the genomic/genetic testing fits in the wider picture.

```mermaid
flowchart LR
    D["Diagnosis"] --> T["Treatment"] --> A["After Treatment"]
    D -.-> D1["Colorectal Cancer<br/>diagnostic pathway"]
    T -.-> T1["NHS North West<br/>Children Cancer"]
    A -.-> A1["ctDNA monitoring<br/>pathway"]

    classDef blue fill:#DAE8FC;
    class T,A blue
```

#### Diagnosis

[Macmillan - Diagnosis](https://www.macmillan.org.uk/cancer-information-and-support/diagnosis)
covers what happens when cancer is suspected and how a diagnosis is
confirmed. Genomic testing at this stage usually looks at the tumour sample
itself, to help confirm the diagnosis and check for an inherited condition
that could run in the family.

##### Diagnostic Cancer Pathways

<!--
<img style="padding:3px;width:20%;" src="cancer-diagnostics.png" alt="Cancer Diagnostics"/>
<br clear="all">
<p class="figureTitle">Cancer Diagnostics</p> 
<br clear="all">
-->

###### Colorectal Cancer—Diagnostic Pathways Example

The details of this are beyond the scope of this guide, for more details see [Getting It Right First Time (GIRFT) Best Practice Timed Diagnostic Cancer pathways ](https://gettingitrightfirsttime.co.uk/wp-content/uploads/2024/03/BestPracticeTimedDiagnosticCancerPathwayssummary-guide-March-24-V3.pdf). The diagram below is a simplified view of the same journey, in the style of a [Macmillan cancer information](https://www.macmillan.org.uk/cancer-information-and-support/bowel-cancer/tests-on-the-bowel-cancer-cells) guide:

```mermaid
flowchart LR
    A["Symptoms or a<br/>screening result"] --> B["GP referral"]
    B --> C["Colonoscopy<br/>and biopsy"]
    C --> D["Pathology confirms<br/>colorectal cancer"]
    D --> E["Genomic test on the<br/>tumour sample<br/>e.g. Lynch syndrome screening"]
    E -->|"Inherited pattern found"| F["Genetic counselling for<br/>patient and family"]
    E --> G["Result helps plan<br/>treatment"]
```

Underneath that simplified view, each step is really a **closed-loop referral** -
a request goes out, and a report or result comes back to whoever made the
request, before the next step begins:

- The **GP referral** is most likely made via the [NHS e-Referral Service (eRS)](https://digital.nhs.uk/services/e-referral-service) - referrals like this are generally linked to IHE 360X and HL7 v2 `REF_I12`. The resulting hospital outpatient/clinic report is returned to the GP via [MESH](https://digital.nhs.uk/services/message-exchange-for-social-care-and-health-mesh) (in the "Kettering" EDT/XML format many GP systems still expect) or, increasingly, the NHS England Transfer of Care standard. Discharge summaries and hospital reports sent this way often use HL7 v2 `MDM_T02` or `ORU_R01`.
- The **colonoscopy** itself may also generate a separate Imaging Report, alongside the biopsy specimen sent for pathology - following the equivalent IHE Radiology transactions, Imaging Order (`RAD-2`, `OMG^O19`) and Imaging Report (`RAD-128`, `ORU_R01`).
- **Colonoscopy to Pathology** follows this IG's own pattern: a Laboratory Order (`LAB-1`) is placed with the pathology lab, and a Laboratory Report (`LAB-3`) is returned.
- **Pathology to Genomics** follows the same pattern again: a Laboratory Order (`LAB-1`) is placed with the genomics lab, and a Laboratory Report (`LAB-3`) is returned.
- The link between **Genomics Testing and Genetic Counselling** is itself another referral (again potentially IHE 360X / HL7 v2 `REF_I12`), and may include orders for other family members (consultands), not just the patient (proband), as described in [Distributed WGS (dWGS)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/dWGS.md)'s Family Structure/Participant Type pattern. This referral cannot use eRS in the same way the initial GP referral does - eRS is only available to GPs, so a referral from Genomics/Genetic Counselling (a hospital-based service) to arrange counselling has to use a different mechanism.
- Planning and monitoring of treatment is often coordinated by a **Multi-Disciplinary Team (MDT)**, drawing on the pathology and genomics reports above, who may produce a **Care Plan**.


This still follows the generic clinical process (Assessment, Diagnosis, Plan,
Implement, Evaluate - "ADPIE") described in [LTW - Clinical
Process](https://nw-gmsa.github.io/en/LTW.html#clinical-process), with diagnostic testing (colonoscopy,
imaging, pathology, genomics) as the embedded supporting workflow each time
more evidence is needed. The diagram below uses the same colour scheme as
that ADPIE diagram, so the two can be read side by side:

```mermaid
flowchart LR
    GP["GP"] -->|"Referral via NHS eRS<br/>(IHE 360X / REF_I12)"| Hosp["Hospital<br/>outpatient clinic"]
    Hosp -->|"Hospital report<br/>(MESH/Kettering XML or<br/>NHS Transfer of Care -<br/>MDM_T02 / ORU_R01)"| GP
    Hosp --> Colo["Colonoscopy"]
    Colo -->|"Imaging Order (RAD-2)<br/>OMG^O19"| Img["Imaging"]
    Img -->|"Imaging Report (RAD-128)<br/>ORU_R01"| Colo
    Colo -->|"Laboratory Order (LAB-1)"| Path["Pathology"]
    Path -->|"Laboratory Report (LAB-3)"| Colo
    Path -->|"Laboratory Order (LAB-1)"| Gen["Genomics"]
    Gen -->|"Laboratory Report (LAB-3)"| Path
    Gen -->|"Referral, not via eRS<br/>(IHE 360X / REF_I12) -<br/>may include family/<br/>consultand orders"| Couns["Genetic Counselling"]
    Path --> MDT["Multi-Disciplinary<br/>Team (MDT)"]
    Gen --> MDT
    MDT --> Plan["Care Plan"]

    Hosp -.->|"ITI-105"| SCR["Shared Care Record<br/>e.g. GMCR, Lancashire<br/>and South Cumbria"]
    Img -.->|"ITI-105"| SCR
    Path -.->|"ITI-105"| SCR
    Gen -.->|"ITI-105"| SCR
    Couns -.->|"ITI-105"| SCR

    classDef purple fill:#E1D5E7;
    classDef yellow fill:#FFF2CC;
    classDef pink fill:#F8CECC;
    classDef green fill:#D5E8D4;
    classDef blue fill:#DAE8FC;
    classDef orange fill:#FFE6CC;

    class GP,Hosp pink
    class Colo,Img,Path,Gen purple
    class Couns yellow
    class MDT,Plan green
```

Each closed-loop referral above only shares its report with the two parties
involved. Ideally, every report on this pathway - hospital/discharge reports,
the report from genetic counselling, laboratory reports, and imaging reports -
would instead be visible to all clinicians currently involved in the
patient's care, and to any consultant who sees the patient in future. This is
best achieved via shared care record systems, such as the [Lancashire and
South Cumbria Genomic Reports](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/RegionalSharedCareRecords.md#lancashire-and-south-cumbria)
and [Regional Shared Care Records](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/RegionalSharedCareRecords.md)
feeds, and the [National Record Locator (NRL)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md) service - this
group of shared care record systems is associated with the IHE XDS, MHD and
MHDS profiles (see [Health Data API (EURDICE)](https://nw-gmsa.github.io/en/HIE.html)).

This elaboration also relates to [Inherited MMR deficiency (Lynch syndrome) -
R210](https://nw-gmsa.github.io/en/Questionnaire-GenomicTestReport.html#inherited-mmr-deficiency-lynch-syndrome---r210), a
genomic test that can be requested on this pathway - see that section for the
full set of Genomics, Patient Care and Genetic Counseling examples (Diagnostic
Implication, Condition, FamilyMemberHistory, etc.) built around it.

For information on `Genomic Tests on the bowel cancer cells`, see [macmillan.org.uk](https://www.macmillan.org.uk/cancer-information-and-support/bowel-cancer/tests-on-the-bowel-cancer-cells) and [NICE DG27 Molecular testing strategies for Lynch syndrome in people with colorectal cancer](https://www.nice.org.uk/guidance/dg27)

<!--
<img style="padding:3px;width:90%;" src="ERIC.drawio.png" alt="Colorectal Cancer Diagnostics and Patient Referrals"/>
<br clear="all">
<p class="figureTitle">Colorectal Cancer Diagnostics and Patient Referrals</p> 
<br clear="all">
-->

###### Genetic Counselling Referral Across Regions

The genetic counselling referral above assumes the patient and their at-risk
relatives (consultands) all live in the same catchment as the diagnosing
genomics/genetics service. In practice a relative may live under a different
regional clinical genetics service - for example, a patient diagnosed in
Liverpool whose relatives live in Nottingham and Leeds. There is no national
system linking clinical genetics services across regions for this, so the
diagnosing service instead sends a **family letter** - a clinical letter
summarising the variant, the inheritance pattern and the relatives thought to
be at risk - to each relative's GP or directly to the regional genetics
service covering them, inviting a local referral for [cascade (predictive)
testing](https://www.macmillan.org.uk/cancer-information-and-support/worried-about-cancer/causes-and-risk-factors/what-is-genetic-counselling).
A relative within the diagnosing service's own catchment (e.g. another
relative living locally in Liverpool) is typically seen directly by that
service instead.

```mermaid
flowchart LR
    LivG["Liverpool Clinical<br/>Genetics (diagnosing service)"] -->|"Family letter"| NottG["Nottingham Regional<br/>Genetics Service"]
    NottG -->|"Cascade/predictive<br/>test arranged locally"| RelN["Mother<br/>(Nottingham)"]
    LivG -->|"Family letter"| LeedsG["Leeds Regional<br/>Genetics Service"]
    LeedsG -->|"Cascade/predictive<br/>test arranged locally"| RelL["Son<br/>(Leeds)"]
    LivG -->|"Seen directly -<br/>same catchment"| RelLiv["Other relative<br/>(Liverpool)"]
```

This inter-service handoff is an informal clinical convention rather than a
defined referral pathway or transaction: the family letter travels by
NHS.net secure email or dictated hospital correspondence (the same generic
mechanisms as any inter-trust referral), not via eRS or a genetics-specific
message type, and it does not carry structured/coded variant data - the
receiving service re-keys the details to order the relative's targeted
single-variant test. It also falls outside the shared care record feeds
described below, since those are regional/ICB-scoped and won't bridge two
different clinical genetics services. See [Genetic
Referrals](https://nw-gmsa.github.io/en/GeneticReferrals.html) for an information/analysis-only look
at what a more structured, closed-loop version of this referral (and its report
back) could look like.

<div class="alert alert-info" role="alert">
<b>User Story:</b> As the clinical genetics team following up a Lynch
syndrome diagnosis, we want the patient's family member history to identify
relatives living under different regional genetics services, so we can send
each one a family letter inviting local cascade testing - even though no
shared system links the two services' records.
</div>

This is already the scenario modelled by the [Inherited MMR deficiency (Lynch
syndrome) - R210](https://nw-gmsa.github.io/en/Questionnaire-GenomicTestReport.html#inherited-mmr-deficiency-lynch-syndrome---r210)
worked example: [Patient LIVERPOOL](https://nw-gmsa.github.io/en/Patient-Patient-Liverpool.html) is
diagnosed with Lynch syndrome from a [genomic
study](https://nw-gmsa.github.io/en/Procedure-f0036554-cd1a-463c-ac8a-d891ca409af9.html), a [diagnostic
implication](https://nw-gmsa.github.io/en/Observation-6beb613f-d303-42af-b025-86e8e0872061.html) and an
[NTHL1 variant](https://nw-gmsa.github.io/en/Observation-8385c2fd-313d-4fd5-b98e-d5ea4bae6f99.html),
recorded as a [Condition](https://nw-gmsa.github.io/en/Condition-c8f82825-e4cb-4e1f-b728-3fd2808e93db.html).
The same example already includes two FamilyMemberHistory resources for
consultands under different regional genetics services - a [mother in
Nottingham](https://nw-gmsa.github.io/en/FamilyMemberHistory-c76b8bc2-ec36-4ce1-a2ea-8c57215115e2.html) and
a [son in Leeds](https://nw-gmsa.github.io/en/FamilyMemberHistory-074ea905-8d91-452c-af3c-15b5b860fdb2.html)
- which is exactly the geographically-dispersed-family scenario the
  cross-region referral above describes.

###### Ongoing Clinical Process (ADPIE)

What happens after the genetic counselling referral (and any cascade testing)
is not a separate genomics-specific process - it is the same generic clinical
process described in [LTW - Clinical Process](https://nw-gmsa.github.io/en/LTW.html#clinical-process):
Assessment, Diagnosis, Plan, Implement/Interventions, Evaluate ("ADPIE"),
cycling round again as needed. Diagnostic testing - including the
colonoscopy, imaging, pathology and genomics steps above - is the supporting
workflow embedded within that cycle whenever the clinical team needs more
evidence.

```mermaid
graph TD;

    A[Assessment]-->|Creates Observations| B;
    A--> |"Orders (LAB-1)"| T;
    T[Diagnostic Testing<br/>colonoscopy, imaging,<br/>pathology, genomics] --> |"Diagnostic Report (LAB-3)"| A
    B[Diagnosis<br/>e.g. Lynch syndrome confirmed]-->|Creates Condition| C;
    C[Plan<br/>MDT / Care Plan]-->|Creates Goals and Tasks| D;
    D[Implement/Interventions<br/>e.g. surveillance, surgery]-->|Actions Tasks| E;
    D --> |"Monitoring<br/>Orders (LAB-1)"| T;
    T --> |"Monitoring<br/>Diagnostic Report (LAB-3)"| D
    E[Evaluate]--> |Reviews Care| A;

    classDef purple fill:#E1D5E7;
    classDef yellow fill:#FFF2CC;
    classDef pink fill:#F8CECC;
    classDef green fill:#D5E8D4;
    classDef blue fill:#DAE8FC;
    classDef orange fill:#FFE6CC;

    class A pink
    class B yellow
    class C green
    class D blue
    class E orange
    class T purple
```

#### Treatment

[Macmillan - Treatment](https://www.macmillan.org.uk/cancer-information-and-support/treatment)
covers the different types of cancer treatment and what to expect. During
treatment, blood tests and other laboratory results are used regularly to
check how a patient is responding and to guide medicine doses - keeping
results flowing quickly and accurately between the hospital, community teams
and the laboratory matters just as much as the test itself.

##### NHS North West Children Cancer Example

> **Note:** This example is a pathology (blood test) example, not necessarily
> a genomic one - it is included as background information to illustrate the
> wider testing and notification processes a child on a cancer pathway goes
> through. The blood testing processes used for adults may not be as
> distributed as this example. The blood test itself may also link into ctDNA
> testing, which likewise starts with a blood sample - see the
> [ctDNA Monitoring Pathway](#ctdna-monitoring-pathway) under After Treatment
> below.

<!--
<img style="padding:3px;width:95%;" src="OrderCommunicationAndNotifications.drawio.png" alt="Order Communication and Notifications"/>
<br clear="all">
<p class="figureTitle">Genomic Order Notifications - Use Case 4</p> 
<br clear="all">
-->

The diagram below is a simplified view of the same as-is process, showing how a
blood test result reaches everyone who needs to see it and act on it:

```mermaid
flowchart LR
    PTC["Hospital treatment team<br/>(PTC)"] -->|"Requests blood test"| Nurse["Community nurse or<br/>POSCU"]
    Nurse -->|"Takes blood sample"| Lab["Laboratory"]
    Lab -->|"Sends result"| Nurse
    Lab -->|"Sends result"| PTC
    Nurse -->|"Confirms result received"| PTC
    PTC -->|"May adjust<br/>treatment plan"| Child(("Child and family"))
    PTC -->|"Tells local team about<br/>any change"| Nurse
```

###### As is Process

(From North West Children Cancer. This is centred around laboratory tests, genomic tests will have similar notification systems)

- Blood test requested by Primary Treatment Centre (PTC)
- Blood sample taken by Community Nurse or Paediatric Oncology Shared Care Unit (POSCU) and the specimen details are documented
- Blood Laboratory Order is created and a laboratory order request is sent to the laboratory
- Blood test performed by laboratory
- Laboratory writes up a blood results report (laboratory report)
- Laboratory report sent to Community Nurse or POSCU
- Laboratory report then sent to PTC
- Community Nurse or POSCU calls PTC by phone to notify that the results have been sent and to confirm that they have been received
- If results cannot be understood, PTC will call Community Nurse or POSCU to inform them. This is usually due to a defective message
    - Community Nurse or POSCU sends results in a different format (via telephone or re-writes the results out)
- PTC may edit a child's prescription on regimen in light of blood results and may need to recall a patient into hospital for additional tests
- If prescription is amended then PTC must notify POSCU

> **Railway analogy:** [Chapter 1: Station announcements](01-DiagnosticRailNetwork.md#station-announcements)

#### After Treatment

[Macmillan - After Treatment](https://www.macmillan.org.uk/cancer-information-and-support/after-treatment)
covers [follow-up care](https://www.macmillan.org.uk/cancer-information-and-support/after-treatment/follow-up-care-after-treatment)
once treatment finishes, including watching for signs the cancer may be
coming back. One newer approach is testing a blood sample for tiny traces of
tumour DNA circulating in the blood - often called "ctDNA" or a "liquid
biopsy" - which can pick up early warning signs without needing a further
scan or biopsy of the tumour itself.

##### ctDNA Monitoring Pathway

This is a simplified view of the [ctDNA NHS England Unified Genomic Record
(UGR)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md) use case, framed as a patient follow-up pathway rather
than a system integration:

This follows the same [ADPIE clinical process](https://nw-gmsa.github.io/en/LTW.html#clinical-process) as
the colorectal pathway above, using the same colour scheme:

```mermaid
flowchart LR
    A["Treatment finishes"] --> B["Follow-up blood test<br/>('liquid biopsy')"]
    B --> C["ctDNA test looks for<br/>trace tumour DNA"]
    C -->|"None found"| D["Continue routine<br/>follow-up care"]
    C -->|"Found"| E["Specialist review -<br/>possible early sign<br/>cancer is returning"]
    E --> F["Further scans or<br/>tests arranged"]
    E --> MDT["Multi-Disciplinary<br/>Team (MDT)"]
    MDT --> Plan["Care Plan"]

    classDef purple fill:#E1D5E7;
    classDef pink fill:#F8CECC;
    classDef green fill:#D5E8D4;
    classDef orange fill:#FFE6CC;

    class B,C,F purple
    class E pink
    class D orange
    class MDT,Plan green
```

As with the colorectal pathway above, planning and monitoring of ongoing or
follow-up treatment is often coordinated by a Multi-Disciplinary Team (MDT),
who may produce a Care Plan in response to the ctDNA result.

The underlying test result is a genomic report produced by NW Genomics and
shared nationally via the [ctDNA NHS England Unified Genomic Record
(UGR)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md) use case, drawing on the discrete result values (variant
Observations) described in [OMICS DSS Result Integration](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/reportable-variants.md).

### Future Process

No distinct future-state changes are currently defined for the Diagnosis or
Treatment pathways above. The After Treatment ctDNA monitoring pathway is
itself a future integration - see [ctDNA NHS England Unified Genomic Record
(UGR)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md) for its planned phases.

### Data Models

- [Inherited MMR deficiency (Lynch syndrome) - R210](https://nw-gmsa.github.io/en/Questionnaire-GenomicTestReport.html#inherited-mmr-deficiency-lynch-syndrome---r210) - Genomics, Patient Care and Genetic Counseling examples (Diagnostic Implication, Condition, FamilyMemberHistory)

### Examples

<div class="alert alert-info" role="alert">
<b>Example Scenario:</b> <a href="https://nw-gmsa.github.io/en/ExampleScenario-BiopsyProcedure.html">Collect Specimen - Biopsy Procedure</a>
</div>

[ExampleScenario-BiopsyProcedure](https://nw-gmsa.github.io/en/ExampleScenario-BiopsyProcedure.html) documents
the specimen collection process (day case admission, biopsy procedure) for a real
patient on this Colorectal Cancer pathway in the North Midlands - background
information on how the specimen behind a genomic test order is actually obtained,
not itself part of this genomic specification.

### Security Considerations

Includes:

- OAuth2 Standard for [Authorisation](https://nw-gmsa.github.io/en/api-security.html#authorisation---oauth2)
  - including use of JWT access tokens and future support for [SMART-on-FHIR Scopes](https://nw-gmsa.github.io/en/api-security.html#scopes)
- FHIR AuditEvent/IHE BALP for [Audit Logging](https://nw-gmsa.github.io/en/api-security.html#audit-logging)
- TLS for [Transport Security/Encryption](https://nw-gmsa.github.io/en/api-security.html#encryption)

### Developer Guides

No [Developer Guides](https://nw-gmsa.github.io/en/DeveloperGuides.html) notebook covers this use case yet.

> **Railway analogy:** [Chapter 1: From a genomic network to a diagnostic network](01-DiagnosticRailNetwork.md#from-a-genomic-network-to-a-diagnostic-network)

## Part 2: A standards delivery chain for cancer care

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

Data models alone don't tell an implementer *when* information is created,
*who* is responsible for it, or *what happens next*. A technically correct
FHIR exchange can still fail clinically if the workflow it supports was
never agreed. So the process lane runs **alongside** the information lane,
not after it, both starting from the same clinical pathway.

This is IHE **Volume 1** (analysis and design) work, carried out with
clinicians and business analysts. IHE UK owns it, but it is not limited to
re-using published IHE profiles: for a new pathway it produces the business
analysis products first, then looks for existing profiles that fit.

**Business analysis products**

| Product | Purpose | Cancer example |
|---|---|---|
| Current and future process narrative | What happens today, including workarounds, and what will change | MDT lists compiled by hand from several PAS and LIMS sources |
| **BPMN** collaboration / process diagrams | Tasks, hand-offs and responsibilities across organisations (swimlanes per organisation or role) | Referral → triage → diagnostics → MDT → treatment decision → GP notification |
| **DMN** decision tables | Business rules kept separate from the process | Faster Diagnosis Standard triage, reflex testing rules, who must be notified of an MDT outcome |
| Actor / transaction diagrams | Which systems take which roles, mapped to IHE actors | MDT system as XTB-WD Workflow Manager; EPR as Document Source; shared care record as Document Repository |
| Sequence diagrams | Order and timing of interactions | MDT outcome published, notification sent, GP retrieves document |
| Task / state models | Lifecycle of the work item | MDT case: requested → scheduled → discussed → outcome agreed → patient informed |
| Use case narratives and user stories | Testable statements for each actor | "As a GP, I receive the MDT outcome within 24 hours of the meeting" |

The process model then selects or defines IHE **Volume 2** transactions, and
the information lane supplies **Volume 3** content. Where an existing IHE or
regional Volume 1 pattern fits, such as XDW / XTB-WD for tumour boards or
the regional [Laboratory Testing Workflow](https://nw-gmsa.github.io/en/LTW.html)
and [Inter Laboratory Workflow](https://nw-gmsa.github.io/en/ILW.html), it is
reused rather than redrawn. BPMN models can also become executable, for
example through FHIR `Task` and `PlanDefinition`, or IHE XDW workflow
documents.

**The lanes inform each other.** The process model shows which information is
needed at each step, which often adds or removes PRSB headings. The data model
shows which states and identifiers the workflow must carry. They are
reconciled formally in the **interoperability model**, the step most likely
to surface genuine disagreements, so the joint board should expect and plan
for them rather than assume they will resolve themselves.

### Practicalities: what each stage adds

The chain rarely starts from a blank sheet. Each stage adds a different kind
of value on top of what is already running, and each is worth having on its
own.

| Stage | What it usually looks like in practice | What it adds | Limits |
|---|---|---|---|
| **Process lane** (workflow) | Often **already delivered**: HL7 v2 orders and results (`OML`/`ORM`, `ORU_R01`) and **PDF reports** sent as `MDM_T02`, point to point through trust and regional integration engines | Writes down the workflow that already works, then standardises the actors, triggers, routing and identifiers, and closes the order-to-report loop | Content is mostly narrative or PDF, every sender does it slightly differently, and messages only go to recipients known in advance |
| **Information lane** (content) | **Structured, coded data**: SNOMED CT, LOINC, TNM staging, synoptic pathology | Data can be used for MDT preparation, decision support, COSD and research rather than only read. It can often be carried in the existing HL7 v2 messages as coded `OBX` segments, so it adds value without changing the transport (see [Narrative Reports and Discrete Results](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/proposals/NarrativeAndDiscreteResults.md)) | Still messaging: the sender decides who receives the data, and each recipient keeps its own copy |
| **FHIR + IHE** (interoperability model) | **Data sharing** through the [HL7 Europe Health Data API](https://hl7.eu/fhir/health-data-api/1.0.0-ballot/en/): document access (IHE MHD ITI-67 / ITI-68, publication via ITI-105), resource access (IPA, IHE QEDm), patient lookup (PDQm) and authorisation (IUA, SMART Backend Services) | Any authorised consumer, such as the MDT, the treating trust, the GP, a shared care record or the patient, can **find and retrieve** data when they need it. Reports are available as documents (Patient Summary, Laboratory Report, Hospital Discharge Report, Imaging Report, found by LOINC document type) or as individual resources (`DiagnosticReport`, `Observation`, `Condition`). See [FHIR Resource Access and FHIR Document Access](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/FHIRResourceAndDocumentAccess.md) | Needs a FHIR repository or API and authorisation infrastructure in place |

**Why HL7 v2 can't solve data sharing.** HL7 v2 is messaging: when an event
happens, the sender decides who receives the data. It has no standard way
for a consumer to search for a patient's records, find documents or
retrieve them later, and no standard authorisation model. Sharing across
organisations and regions, and cross-border exchange under EHDS, needs that
find-and-retrieve model, which is what the Health Data API provides.

**The practical route is to build on HL7 v2, not replace it.**

1. Keep HL7 v2 messaging for the workflow that already works.
2. Enrich those messages with coded data from the information lane.
3. Build a FHIR repository from the same messages and expose it through the Health Data API.

This gives data sharing without changing every sending system. See
[HL7 v2 Standardisation](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/HL7v2StandardisationArticle-Short.md) for how
this has been done for North West genomics.

**Cancer example**

- *Today:* the MDT outcome is a PDF sent to the GP as an `MDM_T02` message.
- *With the information lane:* diagnosis, stage and treatment intent travel as coded data in the same message.
- *With FHIR + IHE:* the MDT outcome and the laboratory and imaging reports behind it are available through the Health Data API. The treating trust, the GP and the shared care record can each retrieve the current version when they need it, rather than relying on whatever copy was sent to them.

**The Single Patient Record is heading the same way.** The internals of
NHS England's Single Patient Record (SPR) are starting to look similar to the
EU Health Data API, with the same split between documents and data:

| EU Health Data API | SPR building block | What it provides |
|---|---|---|
| **Document access** (Document Access Provider, IHE MHD ITI-67 / ITI-68) | **National Record Locator (NRL)**, with documents held in a national store or by the provider | A Document API: find and retrieve a patient's reports and letters, such as PDFs and FHIR Documents |
| **Resource access** (Resource Access Provider, IPA / IHE QEDm) | **Patient Data Manager (PDM)** | A Data API: structured, coded results and other clinical data held nationally, for example from the Pathology FHIR API and UGR Phase 2 |

So the FHIR + IHE stage of this chain is not only about EHDS alignment. A
service built to the Health Data API patterns, offering both document access
and resource access, should fit the national SPR as well. For the cancer
pathway, the MDT outcome and the laboratory and imaging reports would be found
through the NRL as documents, while the coded diagnosis, stage and results
would come from PDM as data. See
[Informatics Issues - 2.5 National services are designed service by service](26-InformaticsIssues.md#25-national-services-are-designed-service-by-service),
the EU Health Data API
[EHR System Composition Patterns](https://build.fhir.org/ig/euridice-org/eu-health-data-api/en/ehr-system-composition.html)
and [Document Sharing Options](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/research/DocumentSharingXDSXCAMHD.md) for more detail.

The Health Data API is a ballot version (1.0.0-ballot, STU1) and may change
before publication. The SPR design is also still developing.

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
national standards directly. Integrated Care Systems, Cancer Alliances,
pathology and imaging networks, regional integration engines and shared care
records sit between them. They turn the national standards into regional
implementation guidance and integration (as this IG does for North West
genomics). They also feed what they learn from deployment back up the chain.

Manufacturers carry out DCB0129 clinical safety assessment for their
products. The deploying trusts and diagnostic services carry out DCB0160, so
both need to be involved before go-live, not only at the end.

### Worked example: the MDT outcome

The two lanes run at the same time:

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

These reports are **not cancer-specific work**. A cancer pathway uses them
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
5. **Named European liaisons** - HL7 UK with HL7 Europe, IHE UK with IHE Europe, openEHR UK with the international archetype community, PRSB giving clinical sign-off on any divergence.
6. **Secondary uses** - NDRS maps COSD, Cancer Waiting Times and the SACT dataset to the same models, so direct-care data feeds national datasets without re-keying.

> **Railway analogy:** [Chapter 1: How the railways fixed it](01-DiagnosticRailNetwork.md#how-the-railways-fixed-it)

### Pitfalls

- **Starting at FHIR** - without the clinical content and models, the profiles encode one vendor's view.
- **Modelling data without the workflow** - the exchange is technically correct but doesn't match how the work is done, so the information arrives at the wrong time or to the wrong person.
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
