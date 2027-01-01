# The Clinical Process (ADPIE)

<div class="alert alert-danger" role="alert">
Draft chapter. This is currently being elaborated and subject to change.
</div>

*This chapter is written for business analysts and developers: background on how a practitioner
works, before any pathway, process model or message.*

Before a railway writes a timetable, there are passengers, each making a journey of their own,
and staff who look after them on the way. Every timetable, junction and connection exists to
serve those journeys.

In healthcare the passengers are **patients**, and the staff are **practitioners**: a GP, a
nurse, a clinical scientist, a surgeon. Whatever their profession, a practitioner caring for a
patient follows the same basic cycle, the **clinical process**. It comes from nursing
informatics, where it is the nursing process, and is usually remembered as **ADPIE**:
Assessment, Diagnosis, Plan, Implement, Evaluate. It is generic: it describes a GP's
consultation, an oncologist's treatment plan and a dietitian's review equally well.

This is the **two up** of this handbook: the patient and the practitioners caring for them.
[Chapter 4](04-ClinicalPathways.md) is one up, the clinical pathways that join practitioners
into a health system. [Chapter 5](05-ProcessModels.md) is our own task, the software and data
architecture that supports them.

## Own task, one up, two up

Most of this handbook is about one part of the work: a diagnostic test
ordered, carried out and reported. So why start with the practitioner and the
patient, and then a whole pathway, before any of it?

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
things don't go to plan. Part 1 of this handbook does the same:

| Level | In military orders | In this handbook |
|---|---|---|
| **Own task** | What my unit must do | One loop: a genomic or pathology order, carried out and reported. The software and data architecture for it starts in [Chapter 5](05-ProcessModels.md); [Chapter 6](06-Delivery.md) splits the work across Parts 2 to 5 |
| **One up** | The task of the formation above me | The **clinical pathway** the loop belongs to ([Chapter 4](04-ClinicalPathways.md)): here the cancer pathway, through Diagnosis, Treatment and After Treatment, across GPs, hospitals, laboratories, community services and national services |
| **Two up** | The wider operation | The **patient and the practitioners** caring for them (this chapter). A patient is on several pathways at once, and a practitioner works across many patients and pathways, so what they need (identity, orders and reports, documents, data and care plans) is shared across every pathway, not built for one |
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

## The clinical process: ADPIE

The nursing process has five steps. The American Nurses Association names them Assessment,
Diagnosis, Outcomes / Planning, Implementation and Evaluation
([the nursing process](https://www.nursingworld.org/practice-policy/workforce/what-is-nursing/the-nursing-process/)).
This handbook calls the cycle the **clinical process**, because every practitioner follows it,
not only nurses. The NW Genomics Implementation Guide describes it as
[LTW - Clinical Process](https://nw-gmsa.github.io/en/LTW.html#clinical-process).

```mermaid
graph TD;

    A[Assessment]-->|Creates Observations| B;
    A--> |"Orders"| T;
    T[Diagnostic Testing<br/>pathology, imaging,<br/>genomics] --> |"Diagnostic Report"| A
    B[Diagnosis]-->|Creates Condition| C;
    C[Plan]-->|Creates Goals and Tasks| D;
    D[Implement / Interventions]-->|Actions Tasks| E;
    D --> |"Monitoring<br/>Orders"| T;
    T --> |"Monitoring<br/>Diagnostic Report"| D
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

*The clinical process as a cycle. Diagnostic testing (purple) is the supporting workflow,
entered from Assessment when more evidence is needed and from Implement when treatment is
monitored. The same colours are used for the cancer pathway diagrams in
[Chapter 4](04-ClinicalPathways.md#a-bowel-cancer-pathway-one-step-at-a-time).*

| Step | What the practitioner does | What it records (FHIR) | Typical exchange |
|---|---|---|---|
| **Assessment** | Takes a history, examines, gathers evidence | `Observation` | Orders a test; receives the report |
| **Diagnosis** | Decides what the problem is | `Condition` | A diagnosis shared in a letter or record |
| **Plan** | Agrees goals and actions with the patient, often at an MDT | `CarePlan`, `Goal`, `Task` | A care plan; referrals to others |
| **Implement** | Carries out the plan: treatment, medicines, referrals | `Procedure`, `MedicationRequest`, `ServiceRequest` | Prescriptions, referrals, monitoring orders |
| **Evaluate** | Reviews whether the goals were met, and starts again | `Observation`, updated `CarePlan` | A review, a discharge, a new assessment |
{:.grid}

## An example: a cancer journey

Macmillan Cancer Support organises its
[cancer information and support](https://www.macmillan.org.uk/cancer-information-and-support)
around three stages: **Diagnosis**, **Treatment** and **After Treatment**. It
is written for patients and carers, and it is in effect a patient and carer
focused version of the clinical process. As a carer it is the clearest
breakdown of what is happening; as a developer it shows where each piece of
software fits.

| Macmillan stage | What the patient and carer see | Clinical process | Who is involved |
|---|---|---|---|
| [Diagnosis](https://www.macmillan.org.uk/cancer-information-and-support/diagnosis) | Symptoms or a screening result, a GP appointment, tests such as a colonoscopy and biopsy, waiting for results, being told | **Assessment** and **Diagnosis**, with diagnostic testing inside them | GP, endoscopist, pathologist, genomic scientist |
| [Treatment](https://www.macmillan.org.uk/cancer-information-and-support/treatment) | The team discusses the results and agrees a plan; surgery, chemotherapy or radiotherapy; regular blood tests | **Plan** (the MDT and a care plan) and **Implement**, with monitoring tests | Oncologist, surgeon, specialist nurse, community nurse, pharmacist |
| [After Treatment](https://www.macmillan.org.uk/cancer-information-and-support/after-treatment) | [Follow-up care](https://www.macmillan.org.uk/cancer-information-and-support/after-treatment/follow-up-care-after-treatment), and tests to watch for the cancer coming back | **Evaluate**, and back to **Assessment** if something is found | The treating team, the GP |
{:.grid}

```mermaid
flowchart LR
    subgraph DX["Diagnosis"]
        A["Assessment"] --> D["Diagnosis"]
    end
    subgraph TX["Treatment"]
        P["Plan<br/>MDT, care plan"] --> I["Implement<br/>surgery, SACT"]
    end
    subgraph AT["After Treatment"]
        E["Evaluate<br/>follow-up"]
    end
    D --> P
    I --> E
    E -->|"cancer returns"| A
    E -.->|"MDT review"| P

    classDef yellow fill:#FFF2CC;
    classDef pink fill:#F8CECC;
    classDef green fill:#D5E8D4;
    classDef blue fill:#DAE8FC;
    classDef orange fill:#FFE6CC;
    class A pink
    class D yellow
    class P green
    class I blue
    class E orange
```

*Macmillan's three stages (boxes) over the clinical process, in the colours of the cycle
above.*

**The MDT is where evaluation happens.** A multidisciplinary team meeting
reviews the evidence, the reports from several laboratories and the response
to treatment, and agrees the next plan. It happens at diagnosis, after surgery
and if the cancer comes back, so each MDT is an **Evaluate** leading into a new
**Plan**.

**Diagnosis, seen by the patient.** For colorectal cancer the Diagnosis stage
looks like this
([Macmillan: tests on the bowel cancer cells](https://www.macmillan.org.uk/cancer-information-and-support/bowel-cancer/tests-on-the-bowel-cancer-cells)):

```mermaid
flowchart LR
    A["Symptoms or a<br/>screening result"] --> B["GP referral"]
    B --> C["Colonoscopy<br/>and biopsy"]
    C --> D["Pathology confirms<br/>colorectal cancer"]
    D --> E["Genomic test on the<br/>tumour sample<br/>e.g. Lynch syndrome screening"]
    E -->|"Inherited pattern found"| F["Genetic counselling for<br/>patient and family"]
    E --> G["Result helps plan<br/>treatment"]
```

Each arrow is a hand-off from one practitioner's cycle to the next: a
referral, or an order and its report. [Chapter 4](04-ClinicalPathways.md#a-bowel-cancer-pathway-one-step-at-a-time)
follows the same journey one up, with the orders, reports and referrals
underneath, and the NICE and GIRFT pathways behind them.

## Diagnostic testing inside the cycle

Most of this handbook is about the purple box. A diagnostic test is not a process of its own:
it is a **supporting workflow** inside the clinical process. The practitioner orders it because
Assessment needs more evidence, or because Implement needs monitoring, and the report comes
back into the same step. That is why an order and its report form a
[closed loop](05-ProcessModels.md#the-closed-loop): the practitioner who asked is waiting for
the answer to carry on.

The requirement "send the result" only makes sense inside the cycle: who is waiting for it, at
which step, and what they will do next. Without the cycle, the result is data with no one to act
on it.

## Handing on: referral

No practitioner does it all. At Plan or Implement the practitioner often hands part of the care
to someone else: a GP refers to a hospital clinic, a clinic to endoscopy, a pathologist to a
genomic laboratory, a geneticist to genetic counselling. Each referral starts **another cycle**,
run by another practitioner, and its outcome has to come back: a clinic letter, a report, a
discharge summary. A referral is a closed loop between two clinical processes, with the same
shape as a test order.

## One patient, many practitioners

A patient is rarely in one cycle. A patient with colorectal cancer may be in their GP's cycle,
the surgeon's, the oncologist's, the dietitian's and the clinical geneticist's at the same time,
in different organisations, each with its own system. A practitioner, in turn, runs cycles for
many patients on many pathways.

That gives the two up view its practical point. What every one of those practitioners needs is
the same, whatever the pathway:

- **who the patient is**: identity and demographics, the same patient in every system;
- **orders and reports**: the tests and referrals they asked for, and the answers;
- **documents**: letters, reports and summaries written by the others;
- **data**: the patient's conditions, medicines, allergies and results, whoever recorded them;
- **the plan**: what has been agreed, and who is doing what.

These needs are shared across every pathway, so they are built once and reused, not rebuilt for
each pathway. [Chapter 5](05-ProcessModels.md#strategic-patterns) treats each as a subdomain.
[Chapter 4](04-ClinicalPathways.md) shows how pathways join the practitioners' cycles together
into a health system.

## Summary

- Every practitioner follows the same cycle, the clinical process: Assessment, Diagnosis, Plan,
  Implement, Evaluate (ADPIE), from the nursing process.
- This is the two up of the handbook: the patient and the practitioners. Chapter 4 is one up,
  the pathway; Chapter 5 is our own task.
- Macmillan's Diagnosis, Treatment and After Treatment is a patient and carer focused version
  of the same cycle; the MDT is where evaluation leads into a new plan.
- Diagnostic testing is a supporting workflow inside the cycle. A referral hands part of the
  care to another practitioner's cycle. Both are closed loops.
- A patient is in many practitioners' cycles at once, so identity, orders and reports,
  documents, data and the plan are shared across pathways, not built for one.
- Context protects against the out-of-context trap, as in the discharge notification example.

## Further reading

- [Chapter 4: Clinical Pathways](04-ClinicalPathways.md): one up, the pathways that join practitioners into a health system
- [Chapter 5: Analysis Patterns](05-ProcessModels.md): our own task, the software and data architecture
- [Chapter 6: Delivery](06-Delivery.md): own task, delivered
- [LTW - Clinical Process](https://nw-gmsa.github.io/en/LTW.html#clinical-process), NW Genomics Implementation Guide

## References

1. American Nurses Association, [The nursing process](https://www.nursingworld.org/practice-policy/workforce/what-is-nursing/the-nursing-process/)
2. [Macmillan Cancer Support - Cancer information and support](https://www.macmillan.org.uk/cancer-information-and-support): the Diagnosis, Treatment and After Treatment structure
3. [LTW - Clinical Process](https://nw-gmsa.github.io/en/LTW.html#clinical-process), NHS North West Genomics Implementation Guide
4. [HL7 FHIR Workflow](https://hl7.org/fhir/R4/workflow.html): requests, events and `Task`
