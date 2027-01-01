# Clinical Pathways

<div class="alert alert-danger" role="alert">
This is for information/analysis purposes only and is not a planned piece of work. It is not clinically validated, does not represent actual service behaviour, and is a draft for discussion.
</div>

*This chapter is written for business analysts and architects, and for anyone who turns
clinical guidance into requirements for systems.*

Before a railway writes its working timetable, someone decides which journeys passengers need
to make: from where, to where, how often, and how quickly. The timetable, the signalling and the
rolling stock all follow from that. Nobody builds a line and then waits to see who wants to
travel on it.

In healthcare, the journeys are **clinical pathways**: the agreed route a patient takes through
care, with its steps, decisions and target timings. [Chapter 3](03-ClinicalProcess.md) described
the practitioner's own cycle, the clinical process. A pathway joins those practitioners
together into a health system: the GP, the laboratory, the endoscopist, the MDT, each running
their own cycle, handing work to the next. This is the **one up** of the handbook. A pathway is the source material for
everything that follows in this handbook. A business analyst reads it and produces the usual
analysis outputs, using the [analysis patterns](05-ProcessModels.md) of Chapter 5.
[Chapter 6: Delivery](06-Delivery.md) then splits that work across Parts 2 to 5.

## Where pathways come from

In England, pathways come largely from two places:

- **[NICE guidelines](https://www.nice.org.uk/guidance)**: what should be done, for whom and
  when. For example, [NICE DG27](https://www.nice.org.uk/guidance/dg27) recommends molecular
  testing for Lynch syndrome in people with colorectal cancer.
- **[Getting It Right First Time (GIRFT)](https://gettingitrightfirsttime.co.uk/)**: how services
  should be organised. For example, the
  [Best Practice Timed Diagnostic Cancer Pathways](https://gettingitrightfirsttime.co.uk/wp-content/uploads/2024/03/BestPracticeTimedDiagnosticCancerPathwayssummary-guide-March-24-V3.pdf)
  set out the steps from referral to diagnosis, and when each should happen.

- **National screening programmes**: who is invited, how often, and what happens after the
  test. The [UK National Screening Committee](https://www.gov.uk/government/organisations/uk-national-screening-committee)
  recommends programmes, and NHS England runs them to published pathway requirements. For
  example, the NHS offers bowel cancer screening every 2 years to people aged 50 to 74
  ([bowel cancer screening pathway requirements](https://www.gov.uk/government/publications/bowel-cancer-screening-pathway-requirements-specification/bowel-cancer-screening-pathway-requirements-specification)).

Regions, networks and Trusts then adapt these into local pathways, naming the services and
organisations that carry out each step.

## Reading a pathway as a business analyst

A pathway is written in clinical language: steps, decisions, timings. A process model turns it
into **actors, tasks and hand-offs**: who places the order, who accepts it, who does the work,
who receives the report, and who acts on it. That translation is the work of clinicians and
business analysts. In our experience it is a weak point of digital implementations: the pathway
sits in a guideline, the systems are procured and integrated, and the step between them is
rarely modelled.

Each part of a pathway points to a typical analysis output:

| In the pathway | Ask | Typical output | Covered in |
|---|---|---|---|
| Steps, in order | What happens, and what triggers each step? | Current and future process narrative; **BPMN** process diagrams | [Chapter 5](05-ProcessModels.md) |
| Roles and services | Who does each step, and in which organisation? | Swimlanes per organisation or role; actor and transaction diagrams | [Chapter 5](05-ProcessModels.md#a-process-model-mapped-to-ihe-ltw) |
| Hand-offs between organisations | Where does work or information pass to someone else? | The exchanges between systems: orders, reports, notifications | [Chapter 7](07-ImplementationPatterns.md) |
| Decisions and rules | Which criteria choose the next step? | **DMN** decision tables, such as reflex testing rules | [Chapter 5: reflex orders](05-ProcessModels.md#orders-the-laboratory-raises-reflex-orders) |
| Target timings | How quickly must each step happen, and who is told when it doesn't? | Task and state models; event notifications and alerts | [Chapter 9](09-EventNotifications.md), [Chapter 10](10-DirectoryServicesAndRouting.md#subscriptions-the-receiver-decides) |
| Information needed at each step | What must the next person know to act? | Information requirements, then a data model | [Chapter 8](08-CoreDataModel.md) |
| Outcomes | How do we know the pathway worked? | Use case narratives and user stories, with testable statements | [Chapter 5](05-ProcessModels.md#use-case-examples) |
{:.grid}

These outputs fall into two branches, workflow and information, described in
[Chapter 5: process and data](05-ProcessModels.md#process-and-data-two-branches).

## A bowel cancer pathway, one step at a time

The rest of this chapter follows one pathway, bowel cancer, and builds it up one step at a time.
It starts with a single test and ends with loops running in parallel for months. Each step adds
one new thing, and each new thing turns out to be a reusable pattern, which is where
[Chapter 5](05-ProcessModels.md) picks up. The patient's and carer's view of the same journey is in
[Chapter 3: a cancer journey](03-ClinicalProcess.md#an-example-a-cancer-journey).

The pathway is described **briefly**, to give context, not as a specification. The aim is that
developers, analysts and integration engineers know where their work fits, what the services
either side of them are doing, and why the network is built the way it is.

### Step 1: FIT, one test in two pathways

The faecal immunochemical test (FIT) measures blood in a stool sample. The same test sits in
**two different pathways**, and each pathway gives a different
process and different data. It shows why a business analyst starts from the pathway, not from
the test.

```mermaid
flowchart LR
    subgraph SCR["Screening pathway<br/>UK NSC and NHS bowel cancer screening programme"]
        direction TB
        I["Programme invites<br/>people aged 50 to 74"] --> K["Home FIT kit<br/>tested by the<br/>programme hub"]
        K --> O["Programme outcome<br/>threshold set by<br/>the programme"]
        O -. "for information" .-> G1["GP"]
        O -- "further tests needed" --> C["Screening centre<br/>SSP clinic and<br/>colonoscopy"]
    end
    subgraph SYM["Symptomatic pathway<br/>NICE NG12 and GIRFT timed colorectal pathway"]
        direction TB
        P["Patient with symptoms<br/>sees the GP"] --> R["GP orders FIT<br/>through order comms"]
        R --> V["Laboratory result<br/>µg Hb/g"]
        V -- "at least 10 µg Hb/g" --> U["Urgent suspected<br/>cancer referral,<br/>FIT on the referral"]
        V -- "below 10" --> N["Safety netting<br/>in primary care"]
    end
    C --> H["Histopathology<br/>Cancer Pathology Report"]
    U --> H
```

Read as a business analyst:

| | Screening FIT | Symptomatic FIT |
|---|---|---|
| **Pathway source** | UK NSC; NHS bowel cancer screening programme pathway requirements | [NICE NG12](https://www.nice.org.uk/guidance/ng12/chapter/Recommendations-organised-by-site-of-cancer#colorectal-cancer) 1.3.1 to 1.3.4, adapted from NICE HealthTech guidance HTG690 (formerly DG56); GIRFT and NHS England timed colorectal pathway |
| **Who orders** | The programme, by invitation. No clinician places an order. | The GP, as a normal pathology order |
| **The decision** | The programme's threshold turns the value into a category: "no further tests needed" or "further tests needed". The threshold is changing, from 120 to 80 µg Hb/g. | NICE NG12: refer on a suspected cancer pathway if the result is at least 10 µg Hb/g; safety net if below 10 or the sample is not returned |
| **Who receives the result** | The GP, for information only. The programme, not the GP, acts on it. | The GP, who acts on it |
| **The hand-off** | Programme hub refers to a screening centre (SSP clinic, then colonoscopy) | GP refers to the lower GI urgent cancer pathway, with the FIT and full blood count results on the referral form |
| **The data** | A coded programme outcome | A quantitative laboratory result with units |
| **Target timings** | Programme standards | 28-day Faster Diagnosis Standard: FIT on day 0, triage, straight to test |
{:.grid}

Each difference becomes a requirement:

- **Who orders** decides the process pattern. A screening FIT has no order comms and no
  requester in the Trust: the programme's own system (BCSS) manages it. A symptomatic FIT is an
  ordinary order and report, as in [Chapter 5](05-ProcessModels.md).
- **The decision** decides the data. A screening result that says only "abnormal" means "at or
  above this programme's threshold at the time". Once the threshold changes, older results can
  no longer be compared. A value with units and a reference range can be reinterpreted later.
- **Who receives the result** decides what the receiver must do. A GP told "for information" has
  no task to close; a GP receiving a symptomatic result has a decision to make and a referral to
  send.
- **The hand-off** decides the content. The timed pathway asks for a minimum dataset on the
  urgent referral, including the FIT result, so that triage can send the patient straight to
  test. The screening centre's request to histopathology must say that the specimen comes from
  screening endoscopy, so that an accredited pathologist reports it.
- NICE says FIT should be offered to a symptomatic patient even after a negative screening FIT.
  The two results must not be confused.

#### An example: the test changed, the message didn't

This is a screening result from January 2025, as the patient sees it in the NHS App (the author's own record):

| On the screen | What it says |
|---|---|
| **Tests** | Bowel cancer screening programme: faecal occult blood result |
| **Result** | Unknown |
| **Follow up action** | Other |
| **Text underneath** | "BCSP faecal occult blood test normal (XaPkd); FOBT Normal. Sent following an overall negative result" |
{:.grid}

The result was normal, but only the text says so. There is no value, no threshold, and the test named isn't the one that
was done: England replaced the faecal occult blood test (FOBT) with FIT in June 2019.

**The missing threshold matters.** In January 2025 a reading of 100 µg Hb/g was negative in England (threshold 120) and
positive in Scotland (80, since FIT was introduced there in 2017). While England moves from 120 to 80, the same reading
can be either. "Normal" can't be reinterpreted without the value and the threshold it was compared with.

**A likely reason.** The older test gave a positive or negative answer and had no number to send. The NHS004 message
specification dates from 2014, before FIT: it codes the result as a faecal occult blood result, and has measurement value
and unit elements but doesn't use them ([FIT Result](https://kevinmayfield.github.io/CancerPathway/en/Screening.html#fit-result)). So an outcome on its own was the right design for
the original test. We haven't found a record of why it stayed the same when the test changed. One patient's record isn't
proof of what is sent nationally, but it is consistent with the older codes still being in use.

**What a laboratory result would carry:** a code for the test, the value and unit, the threshold applied as the reference
range, and the category alongside them. Candidate codes are SNOMED CT `1049361000000101` Quantitative faecal
immunochemical test and LOINC `27396-1` Hemoglobin [Mass/mass] in Stool from gastrointestinal. The LOINC code doesn't
state the method, so neither should be used until a laboratory has confirmed it
([Chapter 23: observation codes and units](23-TerminologyPatterns.md#observation-codes-and-units)).

This is the [second law](00-Introduction.md#second-law-why-is-more-important-than-how) at work: the how outlived the why.
[Chapter 6](06-Delivery.md#record-the-why) suggests what to write down so that it can be noticed.

Both pathways meet at histopathology, and from there follow the
[diagnostic pathway](#step-2-the-diagnostic-pathway-a-chain-of-closed-loops) in the next step,
including the Lynch syndrome reflex order in [step 3](#step-3-nice-dg27-the-laboratory-raises-a-reflex-order).

**Where this ends up.** The [Screening](https://kevinmayfield.github.io/CancerPathway/en/Screening.html) page of the Cancer Pathway Interoperability proof of
concept follows the screening pathway through to its exchanges:

| Pathway point | On the Screening page |
|---|---|
| The programme orders, the GP is told | The result to the GP as EDIFACT NHS004 over MESH |
| The decision is a programme category | [FIT Result](https://kevinmayfield.github.io/CancerPathway/en/Screening.html#fit-result): programme outcome codes, and the measurement lost on the way |
| Screening and symptomatic FIT | [Screening FIT and symptomatic FIT](https://kevinmayfield.github.io/CancerPathway/en/Screening.html#screening-fit-and-symptomatic-fit) |
| The hand-off to the screening centre and histopathology | [Who Orders the Histopathology?](https://kevinmayfield.github.io/CancerPathway/en/Screening.html#who-orders-the-histopathology) |
| Where the pathways meet | [Where Screening Meets the Cancer Pathology Report](https://kevinmayfield.github.io/CancerPathway/en/Screening.html#where-screening-meets-the-cancer-pathology-report) |
{:.grid}

None of these exchanges makes sense on its own. Each exists because a step in one of the two
pathways hands work or information to someone else.

### Step 2: the diagnostic pathway, a chain of closed loops

A symptomatic patient with a positive FIT is referred on the urgent suspected cancer pathway.
From here the pathway is no longer one test: it is a chain of hand-offs between organisations,
each a closed loop. The GIRFT and NHS England 28-day timed pathway sets the steps and timings;
[Chapter 5](05-ProcessModels.md#putting-it-together-the-28-day-colorectal-pathway-as-an-architecture)
draws the same pathway as a software architecture.

The clinical detail is in the [GIRFT Best Practice Timed Diagnostic Cancer pathways](https://gettingitrightfirsttime.co.uk/wp-content/uploads/2024/03/BestPracticeTimedDiagnosticCancerPathwayssummary-guide-March-24-V3.pdf). The patient's and carer's view of this journey, in the style of a
[Macmillan cancer information](https://www.macmillan.org.uk/cancer-information-and-support/bowel-cancer/tests-on-the-bowel-cancer-cells)
guide, is in [Chapter 3: a cancer journey](03-ClinicalProcess.md#an-example-a-cancer-journey).

Underneath that view, each step is really a **closed-loop referral** -
a request goes out, and a report or result comes back to whoever made the
request, before the next step begins:

- The **GP referral** is most likely made via the [NHS e-Referral Service (eRS)](https://digital.nhs.uk/services/e-referral-service) - referrals like this are generally linked to IHE 360X and HL7 v2 `REF_I12`. The resulting hospital outpatient/clinic report is returned to the GP via [MESH](https://digital.nhs.uk/services/message-exchange-for-social-care-and-health-mesh) (in the "Kettering" EDT/XML format many GP systems still expect) or, increasingly, the NHS England Transfer of Care standard. Discharge summaries and hospital reports sent this way often use HL7 v2 `MDM_T02` or `ORU_R01`.
- The **colonoscopy** itself may also generate a separate Imaging Report, alongside the biopsy specimen sent for pathology - following the equivalent IHE Radiology transactions, Imaging Order (`RAD-2`, `OMG^O19`) and Imaging Report (`RAD-128`, `ORU_R01`).
- **Colonoscopy to Pathology** follows this IG's own pattern: a Laboratory Order (`LAB-1`) is placed with the pathology lab, and a Laboratory Report (`LAB-3`) is returned.
- **Pathology to Genomics** follows the same pattern again: a Laboratory Order (`LAB-1`) is placed with the genomics lab, and a Laboratory Report (`LAB-3`) is returned.
- The link between **Genomics Testing and Genetic Counselling** is itself another referral (again potentially IHE 360X / HL7 v2 `REF_I12`), and may include orders for other family members (consultands), not just the patient (proband), as described in [Distributed WGS (dWGS)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/dWGS.md)'s Family Structure/Participant Type pattern. This referral cannot use eRS in the same way the initial GP referral does - eRS is only available to GPs, so a referral from Genomics/Genetic Counselling (a hospital-based service) to arrange counselling has to use a different mechanism.
- Planning and monitoring of treatment is often coordinated by a **Multi-Disciplinary Team (MDT)**, drawing on the pathology and genomics reports above, who may produce a **Care Plan**.


This still follows the [clinical process](03-ClinicalProcess.md#the-clinical-process-adpie)
(Assessment, Diagnosis, Plan, Implement, Evaluate - "ADPIE") of Chapter 3, with diagnostic testing (colonoscopy,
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

The genomic test on the tumour is the next step, driven by NICE DG27; for the patient's view see [Macmillan: tests on the bowel cancer cells](https://www.macmillan.org.uk/cancer-information-and-support/bowel-cancer/tests-on-the-bowel-cancer-cells).

**Where the specimen comes from.** [ExampleScenario-BiopsyProcedure](https://nw-gmsa.github.io/en/ExampleScenario-BiopsyProcedure.html) documents
the specimen collection process (day case admission, biopsy procedure) for a real
patient on this Colorectal Cancer pathway in the North Midlands - background
information on how the specimen behind a genomic test order is actually obtained,
not itself part of this genomic specification.

### Step 3: NICE DG27, the laboratory raises a reflex order

Once pathology confirms colorectal cancer, a national guideline adds a step that no clinician
orders. NICE DG27 says that people with colorectal cancer should be tested for Lynch syndrome.
Read as a business analyst:

- **The step:** a test on the tumour, after the pathology result.
- **The decision:** if the tumour test suggests Lynch syndrome, refer onwards for genomic
  testing.
- **The hand-off:** from pathology to the genomic laboratory, and to clinical genetics.
- **The process pattern:** the pathology laboratory raises a new order itself, a **reflex
  order**, which [Chapter 5](05-ProcessModels.md#orders-the-laboratory-raises-reflex-orders)
  models. The rule that triggers it is a DMN decision.

The new thing in this step: the **laboratory**, not the clinician, becomes the Order Placer.

### Step 4: genetic counselling across regions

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

### Step 5: the MDT, evaluation and a new plan

The pathology and genomic reports, and the imaging, come together at the **MDT**: reports from
several closed loops, about one patient, reviewed together, and a plan agreed and shared with
everyone involved. In the [clinical process](03-ClinicalProcess.md#an-example-a-cancer-journey)
of Chapter 3, the MDT is where evaluation leads into a new plan.

What happens after the genetic counselling referral (and any cascade testing)
is not a separate genomics-specific process - it is the same
[clinical process](03-ClinicalProcess.md#the-clinical-process-adpie) described
in Chapter 3, cycling round again as needed: here, Lynch syndrome confirmed as
the Diagnosis, an MDT care plan as the Plan, and surveillance or surgery as
the intervention. Diagnostic testing - including the colonoscopy, imaging,
pathology and genomics steps above - is the supporting workflow embedded
within that cycle whenever the clinical team needs more evidence.

### Step 6: treatment and after treatment, loops in parallel

After the plan, the pathway stops being a line. Treatment and follow-up run for months, and
orders, results and referrals run **in parallel**, each to several people.

[Macmillan - Treatment](https://www.macmillan.org.uk/cancer-information-and-support/treatment)
covers the different types of cancer treatment and what to expect. During
treatment, blood tests and other laboratory results are used regularly to
check how a patient is responding and to guide medicine doses - keeping
results flowing quickly and accurately between the hospital, community teams
and the laboratory matters just as much as the test itself.

#### NHS North West Children Cancer Example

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

**Actors.**

| IHE Actor                                                                                                                   | Role                                    |
|----------------------------------------------------------------------------------------------------------------------------------|------------------------------------------|
| [Order Placer](https://nw-gmsa.github.io/en/ActorDefinition-OrderPlacer.html) / [Order Result Tracker](https://nw-gmsa.github.io/en/ActorDefinition-OrderResultTracker.html) | Primary Treatment Centre (PTC) - requests testing, acts on results |
| *(no IHE actor defined for this role yet)*                                                                                          | Community Nurse / POSCU - specimen collection, notification relay |
| [Order Filler](https://nw-gmsa.github.io/en/ActorDefinition-OrderFiller.html)                                                                                     | Laboratory - performs testing, writes laboratory report |
{:.grid}

##### As is Process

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

[Macmillan - After Treatment](https://www.macmillan.org.uk/cancer-information-and-support/after-treatment)
covers [follow-up care](https://www.macmillan.org.uk/cancer-information-and-support/after-treatment/follow-up-care-after-treatment)
once treatment finishes, including watching for signs the cancer may be
coming back. One newer approach is testing a blood sample for tiny traces of
tumour DNA circulating in the blood - often called "ctDNA" or a "liquid
biopsy" - which can pick up early warning signs without needing a further
scan or biopsy of the tumour itself.

#### ctDNA Monitoring Pathway

This is a simplified view of the [ctDNA NHS England Unified Genomic Record
(UGR)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md) use case, framed as a patient follow-up pathway rather
than a system integration:

This follows the same [clinical process](03-ClinicalProcess.md#the-clinical-process-adpie) as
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

The ctDNA monitoring pathway is itself a future integration - see [ctDNA NHS England Unified Genomic Record
(UGR)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/ctDNAUGR.md) for its planned phases.

### What repeats: from pathway to patterns

Each step added one new thing. None of them is specific to bowel cancer: each is a pattern that
recurs on any pathway, which [Chapter 5](05-ProcessModels.md) describes as a reusable
**analysis pattern**.

| Step | What it adds | Reusable pattern in Chapter 5 |
|---|---|---|
| [1. FIT](#step-1-fit-one-test-in-two-pathways) | One test, one closed loop; the same test in two pathways means different data | [Closed loop](05-ProcessModels.md#the-closed-loop); [Ubiquitous Language](05-ProcessModels.md#ubiquitous-language) |
| [2. Diagnostic pathway](#step-2-the-diagnostic-pathway-a-chain-of-closed-loops) | A chain of loops across organisations: referral, imaging, pathology | [Orders and reports](05-ProcessModels.md#orders-and-reports-ihe-ltw-ilw-set-and-rad-scheduled-workflow), including referral (360X); [Bounded Context](05-ProcessModels.md#bounded-context) |
| [3. DG27](#step-3-nice-dg27-the-laboratory-raises-a-reflex-order) | The laboratory raises an order itself | [Reflex order](05-ProcessModels.md#orders-the-laboratory-raises-reflex-orders), [order types](05-ProcessModels.md#who-raises-the-order-order-types) |
| [4. Genetic counselling](#step-4-genetic-counselling-across-regions) | A referral with no national booking service; relatives in other regions | Referral; [patient administration](05-ProcessModels.md#patient-administration-ihe-pix-pdq-and-pam) across regions |
| [5. MDT](#step-5-the-mdt-evaluation-and-a-new-plan) | Reports from several loops brought together; one plan | [Several related loops](05-ProcessModels.md#several-closed-related-loops); [document sharing](05-ProcessModels.md#cross-enterprise-document-sharing-ihe-xds-xca-and-mhd); [care plan coordination](05-ProcessModels.md#care-plan-coordination-ihe-dcp-and-dctm) |
| [6. Treatment and after](#step-6-treatment-and-after-treatment-loops-in-parallel) | Loops in parallel over months, each result to several people | [Data access](05-ProcessModels.md#cross-enterprise-data-access-ihe-qedm-ihe-mxde-and-hl7-ipa); [care plan coordination](05-ProcessModels.md#care-plan-coordination-ihe-dcp-and-dctm); [events](09-EventNotifications.md) |
{:.grid}

## The same bricks, a bigger build

The six steps above are one pathway. This section steps back to ask what that means for the
network as a whole.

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

The [steps above](#a-bowel-cancer-pathway-one-step-at-a-time)
draw the cancer pathway as a line: Diagnosis, then Treatment, then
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
[chapter 8](08-CoreDataModel.md#closing-the-loop-identifiers)
and [chapter 29](29-InformaticsIssues.md#11-the-closed-loop): a request goes
out, it is accepted or rejected, and an outcome comes back to whoever made the
request. A blood test, a dietetic referral and a falls referral differ in
their content, not in their shape.

| Loop | Triggered by | Request | Outcome | Same brick as |
|---|---|---|---|---|
| Pathology and genomics | Referral, reflex from pathology | Laboratory order (`LAB-1`, `OML_O21`) | Laboratory report (`LAB-3`, `ORU_R01`) | IHE LTW and ILW ([chapter 8](08-CoreDataModel.md)) |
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
  ([chapter 29, 2.1](29-InformaticsIssues.md#21-one-cancer-pathway-many-national-services)).
  The regional integration engine's
  [Messaging Gateway](07-ImplementationPatterns.md#4-messaging-gateway-one-way-to-reach-every-external-api)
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
| **Agree the gauge**, standard wagons | [7](08-CoreDataModel.md) | Every loop uses the same order and report shape. Only the content changes: TNM staging and synoptic pathology are new cargo in standard wagons |
| **One engine per region**, connected as a mesh | [6](07-ImplementationPatterns.md) | Loops cross Trusts, community services, GLHs and regions without a new connection for each |
| **Directory and routing** | [9](10-DirectoryServicesAndRouting.md) | Which dietetic or falls service covers this patient's address, as well as which lab takes which test |
| **Identify the patient**, NHS Number and MRN | [7](08-CoreDataModel.md#the-patient-wagon) | The same patient, matched in every organisation the pathway touches |
| **Station announcements** | [8](09-EventNotifications.md) | Pathway events as well as test events: diagnosis communicated, MDT outcome agreed, deterioration flagged. One event model, several carriers |
| **Depots and yards**: shared care records, NRL, UGR | [13](14-SharedCareRecordsAndSPR.md) | Each loop only shares its report between two parties. The yards are where every loop's reports become visible to the whole care team |
| **The telegraph** | [23](24-MonitoringNetworkPerformance.md) | Cancer Waiting Times and the Faster Diagnosis Standard measured from the same events, not re-keyed |
| **Tracking the wagons** | [10](11-TrackingTheWagons.md) | Biopsies and blood samples followed from collection to the lab |

The one thing the pathway adds is a way of **linking the loops together**. A
single loop is held together by its order numbers. A pathway needs an
identifier above the order: which period of care, which pathway, which care
plan each loop belongs to, so the MDT can see all of them together. In FHIR,
each request can point to the care plan it fulfils (`basedOn` a `CarePlan`,
or an `EpisodeOfCare`). HL7 v2 has the spell number and the order group
number, but nothing that spans a whole cancer pathway. See
[chapter 29, 1.2: pathway identifiers](29-InformaticsIssues.md#12-pathway-identifiers)
and the
[executive summary on pathway identifiers](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/NHSEnglandChangeRequest-ExecutiveSummary.md).

### Assembly, not engineering

Because the bricks are standard, adding a new loop to the pathway is assembly.
A dietetic referral or a falls referral needs its content agreed (what the
dietitian or the falls team needs to know, captured as a
[data requirements model](08-CoreDataModel.md#the-data-contract)),
but it reuses the same order and report shape, the same identifiers, the same
announcements, the same engine and the same yards. Nothing new has to be
built underneath it.

What the pathway does need is the instructions: which loops run when, what
triggers them and who must be told. That is the process model in
[the standards delivery chain](06-Delivery.md#a-standards-delivery-chain-for-cancer-care), the BPMN
diagrams and DMN decision tables. In Lego terms it is the instruction booklet;
in railway terms it is the timetable, with connecting trains, some running at
the same time. Either way, it is written against bricks and rolling stock that
already exist.

It also explains the pitfall
[the delivery chain warns about](06-Delivery.md#pitfalls): **over-specialising**. If cancer work builds
its own bricks, the next complex pathway (heart failure, frailty, maternity)
has to build them again. If it strengthens the shared ones, the next pathway
gets them for free.

> **Railway analogy:** [Chapter 1: From a genomic network to a diagnostic network](01-DiagnosticRailNetwork.md#from-a-genomic-network-to-a-diagnostic-network) · [Chapter 1: What's already on our network](01-DiagnosticRailNetwork.md#whats-already-on-our-network)

## Pathways first, data exchanges second

A rule of thumb: **software engineering supports pathways.** Each exchange between systems
exists because a step in a pathway hands work or information to someone else. An exchange
designed without a pathway behind it, "send the data and someone will use it", is often an
anti-pattern: the data arrives with no process to act on it, no one responsible for it, and no
loop to close (see [Chapter 5: The closed loop](05-ProcessModels.md#the-closed-loop)).

## Summary

- A clinical pathway is the source material: the steps, decisions and target timings of care,
  largely from NICE guidelines, GIRFT and the national screening programmes, adapted locally.
  It joins practitioners' clinical processes into a health system: the one up of this handbook.
- The same test can sit in different pathways. FIT in screening and FIT for symptoms differ in
  who orders, who decides, who receives the result and what data is sent.
- Business analysts turn a pathway into actors, tasks and hand-offs, with the usual outputs:
  process narratives, BPMN, DMN, actor diagrams and user stories.
- Software engineering supports pathways. A data exchange with no pathway behind it is often an
  anti-pattern.
- A bowel cancer pathway, built up one step at a time from a single FIT test to loops running in
  parallel, shows each new thing a pathway adds: a chain of closed loops, a reflex order, a
  referral across regions, an MDT bringing reports together. Each is a reusable pattern,
  described in Chapter 5.
- A cancer pathway is many closed loops running in parallel, built from the same bricks. How it
  could be standardised end to end, with one owner per link, is in
  [Chapter 6: Delivery](06-Delivery.md#a-standards-delivery-chain-for-cancer-care).

## Further reading

- [Chapter 3: The Clinical Process (ADPIE)](03-ClinicalProcess.md): two up, the patient and the practitioner
- [Chapter 5: Analysis Patterns](05-ProcessModels.md): our own task; includes the 28-day colorectal pathway drawn as an architecture
- [Screening](https://kevinmayfield.github.io/CancerPathway/en/Screening.html): the bowel cancer screening exchanges, in the Cancer Pathway
  Interoperability proof of concept

## References

1. [Macmillan Cancer Support - Cancer information and support](https://www.macmillan.org.uk/cancer-information-and-support) - the Diagnosis / Treatment / After Treatment structure (see Chapter 3)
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
21. [NICE guidance](https://www.nice.org.uk/guidance)
22. [Getting It Right First Time (GIRFT)](https://gettingitrightfirsttime.co.uk/)
23. [NICE NG12 Suspected cancer: recognition and referral, recommendations 1.3.1 to 1.3.4](https://www.nice.org.uk/guidance/ng12/chapter/Recommendations-organised-by-site-of-cancer#colorectal-cancer)
24. [NICE HTG690 (formerly DG56) Quantitative faecal immunochemical testing to guide colorectal cancer pathway referral in primary care](https://www.nice.org.uk/guidance/htg690), published 24 August 2023
25. [NHS England: more sensitive bowel cancer screening](https://www.england.nhs.uk/2026/01/nhs-detect-prevent-thousands-more-bowel-cancers-more-sensitive-screening/), 26 January 2026 - the change from 120 to 80 µg Hb/g, by March 2028
26. [RCGP Learning: FIT thresholds in the four nations](https://elearning.rcgp.org.uk/blog/index.php?entryid=81) - Scotland has always used 80 µg Hb/g
25. [NHS England: Implementing a timed colorectal cancer diagnostic pathway](https://www.england.nhs.uk/wp-content/uploads/2018/04/B2119-implementing-timed-colorectal-cancer-diagnostic-pathway-2.pdf), version 3.2, April 2023
26. [UK National Screening Committee](https://www.gov.uk/government/organisations/uk-national-screening-committee)
27. [Bowel cancer screening: pathway requirements specification](https://www.gov.uk/government/publications/bowel-cancer-screening-pathway-requirements-specification/bowel-cancer-screening-pathway-requirements-specification), GOV.UK
28. [More sensitive bowel cancer screening test implemented in line with UK NSC recommendation](https://nationalscreening.blog.gov.uk/2026/01/26/more-sensitive-bowel-cancer-screening-test-implemented-in-line-with-uk-nsc-recommendation), UK NSC blog, January 2026
