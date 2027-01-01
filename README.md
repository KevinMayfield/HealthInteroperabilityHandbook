# Health Interoperability Handbook

How diagnostic orders, specimens, reports and results can move between NHS
Trusts, laboratories, regional services and national services, drawn from the
work of NW Genomics. The chapters start with an analogy that anyone can
follow, then move into the integration engine, the standards and the issues
behind it.

The [notebooks](notebooks/README.md) are worked examples that build and check the messages, documents
and resources the chapters describe.

## Contents

The chapters are grouped into parts by the type of interoperability they cover (see
[Types of interoperability](00-Introduction.md#types-of-interoperability)), as each tends to be aimed at a
different reader. The [introduction](00-Introduction.md#where-to-start-by-role) suggests where to start, by role.

### Part 1: Foundations

*For: Everyone, and especially business analysts: read these first.*

| Chapter | Title | What it covers |
|---|---|---|
| 0 | [Introduction: Interoperability, the Hard Parts](00-Introduction.md) | The NHS as a system of systems: four levels of scope, the system types in each care setting, organisations joined by communication that is often not defined, and the types of interoperability (software engineering, data engineering, EHR standards). Then avoiding snake oil and evangelism: why the golden record (openEHR or FHIR, profiles or Compositions) quickly fails and tends to be an analytic data platform rather than an operational record (as is FDP), and the three patterns real architectures are built from: pipes and filters with queues, topics and publish-subscribe, and APIs, with openEHR and FHIR profiles as the data contracts for every exchange. The Composition comes last |
| 1 | [Building a Diagnostic Rail Network](01-DiagnosticRailNetwork.md) | The rail network analogy used throughout the handbook: track gauge, locomotives and wagons, station announcements, depots and yards |
| 2 | [Health Infrastructure / Distributed Software](02-DistributedIntegrationPatterns.md) | Draft. The hidden infrastructure, the journey from one infrastructure pattern to the next (Gall's law), and which shared care records adopted which pattern. Follows on from the introduction: inside each level NHS systems are distributed across: care settings (GP practice, NHS Trust), the Integrated Care System (shared care records, and shared RIS, PACS and LIMS as an emerging structure), the region (genomics), and national NHS England services (care directory services, e-RS and EPS). The health standards at each level: HL7 v2 and FHIR APIs, then IHE XDS and LTW, then IHE XCA and mCSD |
| 3 | [The Clinical Process (ADPIE)](03-ClinicalProcess.md) | Two up: the patient and the practitioner. For business analysts and developers: own task, one up, two up (and the discharge notification example); the clinical process every practitioner follows (Assessment, Diagnosis, Plan, Implement, Evaluate, from the nursing process); a cancer journey (Macmillan's Diagnosis, Treatment and After Treatment) as a patient and carer focused example; diagnostic testing as a supporting workflow inside it; referral; and what is shared when a patient is in many practitioners' cycles |
| 4 | [Clinical Pathways](04-ClinicalPathways.md) | One up: pathways join practitioners into a health system. Clinical pathways from NICE, GIRFT and the national screening programmes as source material; reading a pathway into actors, hand-offs, decisions and timings; a bowel cancer pathway built up one step at a time (FIT, the diagnostic pathway, a NICE DG27 reflex order, genetic counselling across regions, the MDT, treatment and after treatment), ending in the reusable patterns it reveals; the same bricks at scale; why software supports pathways rather than data exchanges; a standards delivery chain |
| 5 | [Analysis Patterns](05-ProcessModels.md) | Our own task: the software and data architecture. Recurring shapes in the analysis of diagnostic testing. Ubiquitous Language, Subdomain and Bounded Context, and the Big Ball of Mud anti-pattern; five subdomains standardised by IHE and HL7 (orders and reports, patient administration, document sharing, data access, care plan coordination); the 28-day colorectal pathway drawn as an architecture; a recommendation to follow the IHE process, which needs an NHS cross-organisation owner; then orders and reports: who orders, who accepts, who reports, and how each report finds its way back. IHE LTW loops, order types, reflex orders, tests ordered together, unsolicited reports, the aggregate, national services and FHIR Workflow |

### Part 2: Workflow / Enterprise Integration: orders, reports and closed loops

*For: Integration engineers, LIMS and EPR suppliers, laboratory and service managers.*

| Chapter | Title | What it covers |
|---|---|---|
| 6 | [Health Enterprise Integration Patterns](06-ImplementationPatterns.md) | One exchange for regional diagnostics, the Regional Orchestration Exchange (ROX): connect each system once, then reach every partner. The ROX as an intermediary, its Order Switch and Results Switch, its own patterns (channel, translator, gateway, enrichment, wire tap) and its use cases, with a list of all fifteen patterns |
| 7 | [Core Data Model](07-CoreDataModel.md) | What each message carries: the Patient (`PID`), Encounter (`PV1`), Service Request (`ORC`, `OBR`) and Diagnostic Report (`OBR`, `OBX`) wagons in HL7 v2 and FHIR, the data contract, the canonical model, and back- and forward porting |
| 8 | [Events and Message Patterns: Station Announcements](08-EventNotifications.md) | Three kinds of message (command, event, document); refactoring document messages into events and FHIR REST APIs; what NHS England is doing, and whether regions could go first; agreed workflow events (accepted, received, cancelled, final); the Event Message and Publish-Subscribe patterns; MNS; one event model carried several ways |
| 9 | [Directory Services, Routing and Subscriptions: Which Station Takes Which Train](09-DirectoryServicesAndRouting.md) | A directory of which lab accepts which test, and routing that uses it to send each order to the right lab automatically: the Content-Based Router, Message Dispatcher, Message Filter, System of Systems, Messaging Bridge, Dynamic Discovery and Gossip patterns, and the integration adaptor (a micro ROX in a Trust). Then topic-based subscriptions, where the receiver chooses what it hears (journey alerts), with specimen tracking and regional management information examples |
| 10 | [Specimen Tracking with GS1: Tracking the Wagons](10-TrackingTheWagons.md) | Following physical specimens from hospital to hub to lab with GS1 barcodes, location numbers and EPCIS tracking events |
| 11 | [Enterprise Integration Infrastructure](11-EnterpriseIntegrationInfrastructure.md) | The workflow infrastructure the NHS builds, buys and runs: the Trust Integration Engine (Message Broker), the Topics Broker (Pub/Sub) and the Regional Orchestration Exchange, each as a hexagonal architecture |

### Part 3: Data and document sharing

*For: Shared care record and HIE teams, ICS and national architects, and anyone securing APIs.*

| Chapter | Title | What it covers |
|---|---|---|
| 12 | [API Implementation Patterns](12-APIImplementationPatterns.md) | Sharing persisted data and documents through APIs: the REST API (EU Health Data API, IHE MHD), the API Gateway and API Composition, with the National Imaging Registry and radiology consumer use cases |
| 13 | [Regional Shared Care Records and the Single Patient Record: Reports at the Depot](13-SharedCareRecordsAndSPR.md) | Sending diagnostic reports to regional shared care records and the NHS Single Patient Record, including the Unified Genomic Record: message trains marshalled into document trains (PDF, HTML, structured), and the Composition wagon |
| 14 | [A Genomic Clinical Repository: The Rail Yard](14-GenomicClinicalRepository.md) | The FHIR Repository every order and report is copied into, message enrichment of attested reports with stored results, REST access following the EU Health Data API, how it goes deeper than the SPR's Patient Data Manager, and why it is operational, not analytical |
| 15 | [EU Reports and the NHS England Single Patient Record](15-EUReportsAndSPR.md) | An executive view of imaging (NIR), pathology (NHS Pathology) and genomic (UGR) reports sent to the SPR as FHIR Documents following the HL7 Europe Imaging and Laboratory Report standards. Part 1 covers the report as narrative: the sections of each Composition, and the narrative in HL7 v2 coded by section. Part 2 adds structured data: archetypes on each section, and pathology discrete results. The same patterns are then shown in the EU Hospital Discharge Report and the International Patient Summary |
| 16 | [Security Considerations](16-SecurityConsiderations.md) | Encryption, authentication, OAuth2 authorisation (IHE IUA), scopes, audit logging (IHE BALP) and consent |
| 17 | [Document and Data Sharing Infrastructure](17-DocumentAndDataSharingInfrastructure.md) | The sharing infrastructure: Enterprise Document Sharing (IHE XDS, MHD), Cross-Community Document Sharing (XCA, Scatter-Gather) and the Health Information Exchange (the EHR, a Master Patient Index, federated or a Centralised Clinical Repository) |

### Part 4: Data engineering: from messages to data

*For: Data engineers, analysts, performance and commissioning teams, researchers, and the software engineers whose systems feed them.*

Where software engineering hands over to data engineering: the data mesh patterns (domains, data products and contracts), loading files onto the network, coding and translating the data so it can be counted, and the registries and platforms that reuse it.

| Chapter | Title | What it covers |
|---|---|---|
| 18 | [Data Engineering: Domains, Contracts and APIs on the Railway](18-DataEngineering.md) | For data engineers: the earlier parts' messages, events and APIs in ETL terms; Domain Driven Design and data mesh as the same domain approach; FHIR profiles as data contracts; the NHS Data Dictionary as the common root; data and document APIs as the main link |
| 19 | [Data Engineering Patterns: Domains, Products and Contracts](19-DataEngineeringPatterns.md) | The four data mesh principles as patterns, and their link to Domain Driven Design: Domain Ownership; Data as a Product, with FHIR profiles as openly published data contracts; Self-Serve Data Platform (the ROX, repositories, terminology services and the IG toolchain); Federated Computational Governance (UK Core, the NHS Data Dictionary and regional IGs, enforced by validation) |
| 20 | [Data Pipelines from Files to FHIR: Loading the Wagons](20-DataPipelines.md) | CSVs, VCFs and spreadsheets loaded onto the network's wagons: extract, map, validate against the profile, load. Worked examples: an order from a CSV, test results from a VCF, and the Test Directory CodeSystems |
| 21 | [From Free Text to Coded Data: Labelling the Wagons](21-StructuredData.md) | Why coded data is where the two sides depend on each other: structuring free-text cytogenetics, SNOMED CT to HPO, and a coded genomic outcome back onto the EPR problem list |
| 22 | [Terminology Patterns: Translating Codes and Units](22-TerminologyPatterns.md) | Six patterns, simplest first: Lookup Table (local codes to SNOMED CT, LOINC and UCUM); Value Set (which standard codes a field may carry); Concept Map (shared maps, such as standard codes to the MDS); Terminology Service (IHE SVCM `ITI-101`); External Terminology Service (`ITI-99`); and AI-Assisted Mapping for building the maps. Use cases: NPEx and SNOMED CT PaLM, GM Pathology and Snoflake; and where national bodies can reduce technical debt. A specimen type, a tumour cell content Observation and its UCUM unit as examples, simplest pattern first |
| 23 | [Monitoring Network Performance: Data Engineering with NDRS, FDP and OMOP](23-MonitoringNetworkPerformance.md) | Monitoring turnaround from copies of the network's traffic, and the downstream registries and data platforms that reuse its data |

### Part 5: Informatics: EHR standards and issues for NHS England

*For: Clinical informaticians, business analysts, application developers, architects and NHS England.*

| Chapter | Title | What it covers |
|---|---|---|
| 24 | [Informatics Models](24-InformaticsModels.md) | Two kinds of model for the same data: informatics models (compositions, archetypes and templates, logical models, and the spreadsheets BAs and project staff use) and implementation models (HL7 v2, FHIR profiles, Questionnaires, APIs), joined by a logical model mapped to each |
| 25 | [The Order Entry Form](25-OrderEntryForm.md) | Where the order starts: paper request forms that travel with the specimen, electronic forms defined once as FHIR Questionnaires or openEHR templates, pre-population from the EPR (SDC `$populate`), and extraction into the wagons (`$extract`, `OML_O21`) |
| 26 | [Informatics Issues for NHS England](26-InformaticsIssues.md) | Issues found along the clinical pathway and across NHS England services, with recommendations, written for discussion with NHS England |

### Annexes

*Reference material.*

| Annex | Title | What it covers |
|---|---|---|
| A | [Identifiers and Codes, the Links Between the Models](AnnexA-IdentifiersAndCodes.md) | How HL7 v2, the NW Genomics and Interweave FHIR IGs, GP Connect and the NHS FDP Canonical Data Model hold the key identifiers (NHS Number, MRN, spell, placer and filler, accession, UBRN, PPID, ODS) and national code systems: the join keys between operational and analytic models |
| B | [The NHS FDP Canonical Data Model and the Upstream Operational Models](AnnexB-FDPCanonicalDataModel.md) | Which Canonical Data Model (the FDP CDM and NHS England's DAPB4121), the operational and data engineering models beneath a national standard, and a comparison of the NW Genomics and Interweave (YHCR) FHIR IGs, GP Connect and the FDP CDM by FHIR module |

## Chapter outlines

### 0. [Introduction: Interoperability, the Hard Parts](00-Introduction.md)

- [The NHS: distributed systems of distributed systems](00-Introduction.md#the-nhs-distributed-systems-of-distributed-systems): five characteristics, and four levels of scope (the pyramid)
- [Organisations are distributed systems too](00-Introduction.md#organisations-are-distributed-systems-too): an index of system types, the systems in each care setting, HIE; organisations are decoupled, and the communication between them is often not defined
- [Types of interoperability](00-Introduction.md#types-of-interoperability): software engineering (workflow, data and document sharing), data engineering (analytics), and EHR standards, which sit with applications
- [Where to start, by role](00-Introduction.md#where-to-start-by-role): which chapters to read first for each type of reader
- [Interoperability, the hard parts](00-Introduction.md#interoperability-the-hard-parts): the first law (everything is a trade-off), the second law (why is more important than how, the out-of-context trap, avoiding snake oil and evangelism), and a third rule (grow the trees, and manage the garden): the open standards the NHS needs mostly don't exist for diagnostics, or are too weak
- [openEHR versus FHIR: the golden record](00-Introduction.md#openehr-versus-fhir-the-golden-record)
- [Operational or analytical?](00-Introduction.md#operational-or-analytical): software engineering and data engineering, why the Single Source of Truth EHR is an analytic data platform, and FDP as analytical, not operational
- [Pipes and filters, plus queues](00-Introduction.md#pipes-and-filters-plus-queues)
- [Topics and publish-subscribe](00-Introduction.md#topics-and-publish-subscribe)
- [Sharing data and documents through APIs](00-Introduction.md#sharing-data-and-documents-through-apis)
- [The Composition comes last](00-Introduction.md#the-composition-comes-last)
- [Bringing it together](00-Introduction.md#bringing-it-together): openEHR and FHIR profiles as the data contracts for every exchange
- [Summary: avoiding snake oil and evangelism](00-Introduction.md#summary-avoiding-snake-oil-and-evangelism): the NHS is large, so interoperability has to be modular; the Single Patient Record and analytics stores don't cover clinical workflow; two canonical data models; an architecture gap between Trusts, ICSs and regions and NHS England and primary care; the right standard in the wrong context (Transfer of Care, BaRS); and evangelism around FHIR and REST, with two views of an event message

### 1. [Building a Diagnostic Rail Network](01-DiagnosticRailNetwork.md)

- [Why a railway?](01-DiagnosticRailNetwork.md#why-a-railway)
- [The gauge problem](01-DiagnosticRailNetwork.md#the-gauge-problem) and [how the railways fixed it](01-DiagnosticRailNetwork.md#how-the-railways-fixed-it)
- [Steam, diesel and electric](01-DiagnosticRailNetwork.md#steam-diesel-and-electric): CSV, HL7 v2 and FHIR
- [One line, or a network?](01-DiagnosticRailNetwork.md#one-line-or-a-network): why network-level standards (IHE LTW and RAD) are needed on top of HL7 v2 and FHIR
- [Which station takes which train](01-DiagnosticRailNetwork.md#which-station-takes-which-train): directory services and automatic routing
- [A new station, or a train that no longer stops](01-DiagnosticRailNetwork.md#a-new-station-or-a-train-that-no-longer-stops): keeping every hub's handbook of stations up to date by gossip, with no central register
- [Tracking the wagons](01-DiagnosticRailNetwork.md#tracking-the-wagons) and [station announcements](01-DiagnosticRailNetwork.md#station-announcements)
- [Private owners, public rules](01-DiagnosticRailNetwork.md#private-owners-public-rules)
- [Depots and yards: where the UGR fits](01-DiagnosticRailNetwork.md#depots-and-yards-where-the-ugr-fits)
- [Emergency nationalisation of the network: COVID-19](01-DiagnosticRailNetwork.md#emergency-nationalisation-of-the-network-covid-19): COVID-19 test results and vaccinations, and the NHS COVID Pass through the Channel Tunnel
- [The analogy at a glance](01-DiagnosticRailNetwork.md#the-analogy-at-a-glance)

### 2. [Health Infrastructure / Distributed Software](02-DistributedIntegrationPatterns.md)

- [The hidden infrastructure](02-DistributedIntegrationPatterns.md#the-hidden-infrastructure): projects describe products; the infrastructure patterns sit below the waterline
- [Level 1: care settings](02-DistributedIntegrationPatterns.md#level-1-care-settings): the [GP practice](02-DistributedIntegrationPatterns.md#gp-practice) and the [NHS Trust](02-DistributedIntegrationPatterns.md#nhs-trust)
- [Level 2: Integrated Care System (ICS)](02-DistributedIntegrationPatterns.md#level-2-integrated-care-system-ics): shared care records, and shared RIS, PACS and LIMS (emerging)
- [Level 3: region](02-DistributedIntegrationPatterns.md#level-3-region): genomics
- [Level 4: national](02-DistributedIntegrationPatterns.md#level-4-national): care directory services, and helper services (e-RS, EPS)
- [Infrastructure products at each level](02-DistributedIntegrationPatterns.md#infrastructure-products-at-each-level), [the journey](02-DistributedIntegrationPatterns.md#the-journey-evolved-not-designed) (Gall's law) and [which shared care records adopted which pattern](02-DistributedIntegrationPatterns.md#which-shared-care-records-adopted-which-pattern)
- [Health standards at each level](02-DistributedIntegrationPatterns.md#health-standards-at-each-level): HL7 v2 and FHIR APIs connect systems, IHE XDS and LTW connect organisations, IHE XCA and mCSD connect communities

### 3. [The Clinical Process (ADPIE)](03-ClinicalProcess.md)

- [Own task, one up, two up](03-ClinicalProcess.md#own-task-one-up-two-up): [the discharge notification example](03-ClinicalProcess.md#an-example-the-discharge-notification), [context for non-engineers](03-ClinicalProcess.md#context-for-non-engineers-too)
- [The clinical process: ADPIE](03-ClinicalProcess.md#the-clinical-process-adpie)
- [An example: a cancer journey](03-ClinicalProcess.md#an-example-a-cancer-journey): Macmillan's Diagnosis, Treatment and After Treatment as a patient and carer focused version of the clinical process; the MDT as evaluation
- [Diagnostic testing inside the cycle](03-ClinicalProcess.md#diagnostic-testing-inside-the-cycle)
- [Handing on: referral](03-ClinicalProcess.md#handing-on-referral)
- [One patient, many practitioners](03-ClinicalProcess.md#one-patient-many-practitioners)

### 4. [Clinical Pathways](04-ClinicalPathways.md)

- [Where pathways come from](04-ClinicalPathways.md#where-pathways-come-from)
- [Reading a pathway as a business analyst](04-ClinicalPathways.md#reading-a-pathway-as-a-business-analyst)
- [A bowel cancer pathway, one step at a time](04-ClinicalPathways.md#a-bowel-cancer-pathway-one-step-at-a-time): [1. FIT, one test in two pathways](04-ClinicalPathways.md#step-1-fit-one-test-in-two-pathways), [2. the diagnostic pathway, a chain of closed loops](04-ClinicalPathways.md#step-2-the-diagnostic-pathway-a-chain-of-closed-loops), [3. NICE DG27, a reflex order](04-ClinicalPathways.md#step-3-nice-dg27-the-laboratory-raises-a-reflex-order), [4. genetic counselling across regions](04-ClinicalPathways.md#step-4-genetic-counselling-across-regions), [5. the MDT](04-ClinicalPathways.md#step-5-the-mdt-evaluation-and-a-new-plan), [6. treatment and after treatment](04-ClinicalPathways.md#step-6-treatment-and-after-treatment-loops-in-parallel), and [what repeats: from pathway to patterns](04-ClinicalPathways.md#what-repeats-from-pathway-to-patterns)
- [The same bricks, a bigger build](04-ClinicalPathways.md#the-same-bricks-a-bigger-build): parallel loops, national ticket offices (eRS, EPS, GOMS), and the earlier chapters' principles applied to a whole pathway
- [Pathways first, data exchanges second](04-ClinicalPathways.md#pathways-first-data-exchanges-second)
- [From pathway to technical patterns](04-ClinicalPathways.md#from-pathway-to-technical-patterns)
- [A standards delivery chain for cancer care](04-ClinicalPathways.md#a-standards-delivery-chain-for-cancer-care)

### 5. [Analysis Patterns](05-ProcessModels.md)

- [The patterns in this chapter](05-ProcessModels.md#the-patterns-in-this-chapter)
- [Background](05-ProcessModels.md#background)
- [Strategic patterns](05-ProcessModels.md#strategic-patterns): [Ubiquitous Language](05-ProcessModels.md#ubiquitous-language), [Subdomain](05-ProcessModels.md#subdomain), [Bounded Context](05-ProcessModels.md#bounded-context), and the anti-pattern [Big Ball of Mud](05-ProcessModels.md#anti-pattern-big-ball-of-mud)
- [Five subdomains, standardised by IHE and HL7](05-ProcessModels.md#five-subdomains-standardised-by-ihe-and-hl7)
- [Orders and reports: IHE LTW, ILW, SET and RAD Scheduled Workflow](05-ProcessModels.md#orders-and-reports-ihe-ltw-ilw-set-and-rad-scheduled-workflow): [the closed loop](05-ProcessModels.md#the-closed-loop), [a process model mapped to IHE LTW](05-ProcessModels.md#a-process-model-mapped-to-ihe-ltw), [imaging](05-ProcessModels.md#imaging-where-ihe-rad-overlaps-with-ihe-ltw)
    - [Several closed, related loops](05-ProcessModels.md#several-closed-related-loops): [order types](05-ProcessModels.md#who-raises-the-order-order-types), [reflex orders](05-ProcessModels.md#orders-the-laboratory-raises-reflex-orders), [sub-contracted orders (IHE ILW)](05-ProcessModels.md#work-sent-to-another-laboratory-sub-contracted-orders), [specimen event tracking (IHE SET)](05-ProcessModels.md#following-the-specimen-ihe-specimen-event-tracking), [tests ordered together](05-ProcessModels.md#tests-ordered-together-the-placer-group-number), [one spell, many orders](05-ProcessModels.md#one-spell-many-orders), [unsolicited reports](05-ProcessModels.md#reports-nobody-ordered-unsolicited-reports), [each loop is a bounded context](05-ProcessModels.md#each-loop-is-a-bounded-context)
- [Patient administration: IHE PIX, PDQ and PAM](05-ProcessModels.md#patient-administration-ihe-pix-pdq-and-pam): [demographics (IHE PIX)](05-ProcessModels.md#patient-demographics-ihe-pix), [admissions, transfers and discharges (IHE PAM)](05-ProcessModels.md#admissions-transfers-and-discharges-ihe-pam)
- [Cross-enterprise document sharing: IHE XDS, XCA and MHD](05-ProcessModels.md#cross-enterprise-document-sharing-ihe-xds-xca-and-mhd): [publish once, find and retrieve](05-ProcessModels.md#publish-once-find-and-retrieve)
- [Cross-enterprise data access: IHE QEDm, IHE mXDE and HL7 IPA](05-ProcessModels.md#cross-enterprise-data-access-ihe-qedm-ihe-mxde-and-hl7-ipa): [query for existing data](05-ProcessModels.md#query-for-existing-data)
- [Care plan coordination: IHE DCP and DCTM](05-ProcessModels.md#care-plan-coordination-ihe-dcp-and-dctm): [one plan, one team](05-ProcessModels.md#one-plan-one-team)
- [Putting it together: the 28-day colorectal pathway as an architecture](05-ProcessModels.md#putting-it-together-the-28-day-colorectal-pathway-as-an-architecture)
- [Process and data: two branches](05-ProcessModels.md#process-and-data-two-branches)
- [Use case examples](05-ProcessModels.md#use-case-examples): [NW Children's Cancer](05-ProcessModels.md#nw-childrens-cancer-blood-tests-during-treatment), [pathology to genomics reflex](05-ProcessModels.md#pathology-to-genomics-a-reflex-order), [cancer MDT (draft)](05-ProcessModels.md#cancer-mdt-imaging-pathology-and-genomic-reports-together)
- [Recommendation: follow the IHE process](05-ProcessModels.md#recommendation-follow-the-ihe-process): the four steps, and the NHS cross-organisation owner it needs

### 6. [Health Enterprise Integration Patterns](06-ImplementationPatterns.md)

- [Why it matters](06-ImplementationPatterns.md#why-it-matters)
- [The ROX is an intermediary](06-ImplementationPatterns.md#the-rox-is-an-intermediary)
- [How it works: fifteen proven patterns](06-ImplementationPatterns.md#how-it-works-fifteen-proven-patterns), with the list of all fifteen and where each is described, [the general pattern](06-ImplementationPatterns.md#the-general-pattern) and [the Order Switch and the Results Switch](06-ImplementationPatterns.md#inside-the-rox-the-order-switch-and-the-results-switch)
- [Message enrichment](06-ImplementationPatterns.md#5-message-enrichment-narrative-and-structured-results-in-one-report) of attested reports with stored Cepheid results and Omics DSS variants and [Wire Tap](06-ImplementationPatterns.md#12-wire-tap-an-audit-record-of-every-exchange)
- [Use cases](06-ImplementationPatterns.md#use-cases)
- [Summary](06-ImplementationPatterns.md#summary)

### 7. [Core Data Model](07-CoreDataModel.md)

- [The data contract](07-CoreDataModel.md#the-data-contract) and [use what is available](07-CoreDataModel.md#use-what-is-available)
- [A core data model, built use case by use case](07-CoreDataModel.md#a-core-data-model-built-use-case-by-use-case): [the integration pattern](07-CoreDataModel.md#the-integration-pattern-why-the-other-patterns-stay-simple), [backporting from FHIR to HL7 v2](07-CoreDataModel.md#backporting-from-fhir-to-hl7-v2), [forward porting IHE LTW identifiers into FHIR](07-CoreDataModel.md#forward-porting-ihe-ltw-identifiers-into-fhir)
- [The patient wagon](07-CoreDataModel.md#the-patient-wagon) (`PID`): [is the NHS Number enough?](07-CoreDataModel.md#is-the-nhs-number-enough), [why "NHS Number only" is an anti-pattern](07-CoreDataModel.md#why-nhs-number-only-is-an-anti-pattern), [when an identifier is misused](07-CoreDataModel.md#when-an-identifier-is-misused), [what to send](07-CoreDataModel.md#what-to-send)
- [The encounter wagon](07-CoreDataModel.md#the-encounter-wagon) (`PV1`)
- [The service request wagon](07-CoreDataModel.md#the-service-request-wagon) (`ORC`, `OBR`): [test codes](07-CoreDataModel.md#the-test-test-codes), [the requester](07-CoreDataModel.md#who-asked-the-requester)
- [The diagnostic report wagon](07-CoreDataModel.md#the-diagnostic-report-wagon) (`OBR`, `OBX`)
- [Closing the loop: identifiers](07-CoreDataModel.md#closing-the-loop-identifiers), [putting it together](07-CoreDataModel.md#putting-it-together) and [what goes wrong](07-CoreDataModel.md#what-goes-wrong)
- [Different groups, different languages](07-CoreDataModel.md#different-groups-different-languages) and [from a local standard to a shared one](07-CoreDataModel.md#from-a-local-standard-to-a-shared-one)
- [Summary](07-CoreDataModel.md#summary) and [lessons](07-CoreDataModel.md#lessons)

### 8. [Events and Message Patterns: Station Announcements](08-EventNotifications.md)

- [Three kinds of message: command, event and document](08-EventNotifications.md#three-kinds-of-message-command-event-and-document), [refactoring from document messages to events and FHIR REST APIs](08-EventNotifications.md#refactoring-from-document-messages-to-events-and-fhir-rest-apis), with HL7 FHIR Clinical Order Workflows, and [what replaces what](08-EventNotifications.md#messaging-rest-and-fhir-what-replaces-what) between messaging, REST and FHIR
- [What NHS England is doing](08-EventNotifications.md#what-nhs-england-is-doing), [could regions go first?](08-EventNotifications.md#could-regions-go-first) and [does event messaging replace HL7 v2?](08-EventNotifications.md#so-does-event-messaging-replace-hl7-v2)
- [The same words at every station](08-EventNotifications.md#the-same-words-at-every-station)
- [Signals: when events are emitted](08-EventNotifications.md#signals-when-events-are-emitted)
- [Existing events, and who triggers them](08-EventNotifications.md#existing-events-and-who-triggers-them): patient, order, specimen (IHE SET), report and document events, with MNS equivalents
- [Three kinds of announcement: anemic event, event message and full payload](08-EventNotifications.md#three-kinds-of-announcement-anemic-event-event-message-and-full-payload)
- [Example: the request is complete](08-EventNotifications.md#example-the-request-is-complete): a `Task` event for a Placer Group Number
- [Event patterns](08-EventNotifications.md#event-patterns): [Event Message](08-EventNotifications.md#10-event-message-notify-dont-send-the-document) and [Publish-Subscribe Channel](08-EventNotifications.md#11-publish-subscribe-channel-every-subscriber-gets-the-event)
- [The national public address system: MNS](08-EventNotifications.md#the-national-public-address-system-mns), with [push the notification, pull the data](08-EventNotifications.md#mns-push-the-notification-pull-the-data)
- [Use case: from an MNS anemic event to an HL7 v2 ADT Event Message](08-EventNotifications.md#use-case-from-an-mns-anemic-event-to-an-hl7-v2-adt-event-message)
- [One event model, several carriers](08-EventNotifications.md#one-event-model-several-carriers)
- [Future: FHIR Workflow alongside IHE LTW](08-EventNotifications.md#future-fhir-workflow-alongside-ihe-ltw), including [forward porting the process into FHIR](08-EventNotifications.md#forward-porting-the-process-into-fhir)

### 9. [Directory Services, Routing and Subscriptions: Which Station Takes Which Train](09-DirectoryServicesAndRouting.md)

- [Why a directory is needed](09-DirectoryServicesAndRouting.md#why-a-directory-is-needed)
- [What the directory records](09-DirectoryServicesAndRouting.md#what-the-directory-records)
- [Routing: the signal box](09-DirectoryServicesAndRouting.md#routing-the-signal-box)
- [Routing patterns](09-DirectoryServicesAndRouting.md#routing-patterns): [Content-Based Router](09-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations), [Message Dispatcher](09-DirectoryServicesAndRouting.md#7-message-dispatcher-one-message-many-systems), [Message Filter](09-DirectoryServicesAndRouting.md#13-message-filter-only-what-each-recipient-should-receive), [System of Systems](09-DirectoryServicesAndRouting.md#8-system-of-systems-systems-built-from-systems), [Messaging Bridge](09-DirectoryServicesAndRouting.md#9-messaging-bridge-joining-two-integration-engines), [Dynamic Discovery](09-DirectoryServicesAndRouting.md#14-dynamic-discovery-find-each-destination-when-it-is-needed) and [Gossip](09-DirectoryServicesAndRouting.md#15-gossip-every-engine-learns-every-route)
- [Integration adaptor: a micro ROX](09-DirectoryServicesAndRouting.md#integration-adaptor-a-micro-rox)
- [When the route changes](09-DirectoryServicesAndRouting.md#when-the-route-changes)
- [Subscriptions: the receiver decides](09-DirectoryServicesAndRouting.md#subscriptions-the-receiver-decides): [publish-subscribe](09-DirectoryServicesAndRouting.md#publish-subscribe-the-receiver-asks), [the ROX as a Dynamic Router](09-DirectoryServicesAndRouting.md#the-rox-as-a-dynamic-router), examples for [specimen tracking](09-DirectoryServicesAndRouting.md#example-specimen-tracking) and [regional management information](09-DirectoryServicesAndRouting.md#example-regional-management-information), and [what needs agreeing](09-DirectoryServicesAndRouting.md#what-needs-agreeing)

### 10. [Specimen Tracking with GS1: Tracking the Wagons](10-TrackingTheWagons.md)

- [Two different jobs](10-TrackingTheWagons.md#two-different-jobs)
- [Use what logistics already uses](10-TrackingTheWagons.md#use-what-logistics-already-uses)
- [Which GS1 identifier for which wagon](10-TrackingTheWagons.md#which-gs1-identifier-for-which-wagon): GIAI, SSCC, GSRN, SRIN and GLN, from the NW Genomics IG
- [The specimen wagon](10-TrackingTheWagons.md#the-specimen-wagon)
- [One specimen, many forms](10-TrackingTheWagons.md#one-specimen-many-forms)
- [From scan to announcement](10-TrackingTheWagons.md#from-scan-to-announcement)

### 11. [Enterprise Integration Infrastructure](11-EnterpriseIntegrationInfrastructure.md)

- [Trust Integration Engine (Message Broker)](11-EnterpriseIntegrationInfrastructure.md#trust-integration-engine-message-broker)
- [Topics Broker (Pub/Sub)](11-EnterpriseIntegrationInfrastructure.md#topics-broker-pubsub)
- [Regional Orchestration Exchange](11-EnterpriseIntegrationInfrastructure.md#regional-orchestration-exchange), and [a mesh of ROXes](11-EnterpriseIntegrationInfrastructure.md#a-mesh-of-roxes)

### 12. [API Implementation Patterns](12-APIImplementationPatterns.md)

- [How it works: three API patterns](12-APIImplementationPatterns.md#how-it-works-three-api-patterns): [REST API](12-APIImplementationPatterns.md#1-rest-api-share-persisted-data-as-resources), [API Gateway](12-APIImplementationPatterns.md#2-api-gateway-one-front-door-for-the-apis-behind-it) and [API Composition](12-APIImplementationPatterns.md#3-api-composition-one-call-many-systems-one-result)
- [Use cases](12-APIImplementationPatterns.md#use-cases): the National Imaging Registry, and a radiology consumer
- [Summary](12-APIImplementationPatterns.md#summary)

### 13. [Regional Shared Care Records and the Single Patient Record: Reports at the Depot](13-SharedCareRecordsAndSPR.md)

- [From running line to depot](13-SharedCareRecordsAndSPR.md#from-running-line-to-depot), including [marshalling the document train](13-SharedCareRecordsAndSPR.md#marshalling-the-document-train) and [the Composition wagon](13-SharedCareRecordsAndSPR.md#the-composition-wagon), [assembling the document from the wagons](13-SharedCareRecordsAndSPR.md#assembling-the-document-from-the-wagons)
- [Diagnostic Reports for Single Patient Record](13-SharedCareRecordsAndSPR.md#diagnostic-reports-for-single-patient-record)
- [The three questions, in railway terms](13-SharedCareRecordsAndSPR.md#the-three-questions-in-railway-terms)
- [The analogy at a glance](13-SharedCareRecordsAndSPR.md#the-analogy-at-a-glance)

### 14. [A Genomic Clinical Repository: The Rail Yard](14-GenomicClinicalRepository.md)

- [Every train leaves a copy in the yard](14-GenomicClinicalRepository.md#every-train-leaves-a-copy-in-the-yard)
- [Picking up wagons: message enrichment](14-GenomicClinicalRepository.md#picking-up-wagons-message-enrichment), including [the report is still the attested report](14-GenomicClinicalRepository.md#the-report-is-still-the-attested-report)
- [Looking in the yard: the REST API](14-GenomicClinicalRepository.md#looking-in-the-yard-the-rest-api), including [more depth than the Patient Data Manager](14-GenomicClinicalRepository.md#more-depth-than-the-patient-data-manager) and [open to anyone caring for the patient, not just the pathway](14-GenomicClinicalRepository.md#open-to-anyone-caring-for-the-patient-not-just-the-pathway)
- [An operational yard, not a clearing house](14-GenomicClinicalRepository.md#an-operational-yard-not-a-clearing-house)

### 15. [EU Reports and the NHS England Single Patient Record](15-EUReportsAndSPR.md)

- [One pattern, three reports](15-EUReportsAndSPR.md#one-pattern-three-reports)
- [Part 1: The report as narrative](15-EUReportsAndSPR.md#part-1-the-report-as-narrative): [imaging (NIR)](15-EUReportsAndSPR.md#imaging-nir), [pathology reports](15-EUReportsAndSPR.md#pathology-reports-nhs-pathology), [genomics (UGR)](15-EUReportsAndSPR.md#genomics-ugr), and [the narrative in HL7 v2](15-EUReportsAndSPR.md#the-narrative-in-hl7-v2): PDF and text in `ORU_R01` today, the same text coded by section (`FT` or `ST`) proposed
- [Part 2: Adding structured data](15-EUReportsAndSPR.md#part-2-adding-structured-data): archetypes (FHIR profiles, openEHR archetypes) on the sections of the [imaging](15-EUReportsAndSPR.md#imaging-the-eu-imaging-report), [cancer pathology](15-EUReportsAndSPR.md#cancer-pathology-the-cancer-pathology-report) and [genomic](15-EUReportsAndSPR.md#genomics-the-nw-genomics-genomic-report) reports, [pathology discrete results](15-EUReportsAndSPR.md#pathology-discrete-results-structured-from-the-start), and [structured data in HL7 v2](15-EUReportsAndSPR.md#structured-data-in-hl7-v2-results-alongside-the-narrative): coded results alongside the narrative sections, with `ORC`/`OBR` and `SPM`
- [Beyond diagnostics: discharge reports and patient summaries](15-EUReportsAndSPR.md#beyond-diagnostics-discharge-reports-and-patient-summaries): the same structured pattern in the [EU Hospital Discharge Report](15-EUReportsAndSPR.md#the-eu-hospital-discharge-report) and the [International Patient Summary](15-EUReportsAndSPR.md#the-international-patient-summary)
- [What this means](15-EUReportsAndSPR.md#what-this-means)

### 16. [Security Considerations](16-SecurityConsiderations.md)

- [Two layers of checks](16-SecurityConsiderations.md#two-layers-of-checks)
- [The API gateway](16-SecurityConsiderations.md#the-api-gateway): encryption, rate limiting, identification and authentication
- [The data platform](16-SecurityConsiderations.md#the-data-platform): authorisation, scopes, audit logging, consent and data security

### 17. [Document and Data Sharing Infrastructure](17-DocumentAndDataSharingInfrastructure.md)

- [Enterprise Document Sharing](17-DocumentAndDataSharingInfrastructure.md#enterprise-document-sharing): IHE XDS and MHD
- [Cross-Community Document Sharing](17-DocumentAndDataSharingInfrastructure.md#cross-community-document-sharing): XCA and Scatter-Gather
- [Health Information Exchange](17-DocumentAndDataSharingInfrastructure.md#health-information-exchange): the EHR, a Master Patient Index, federated or a Centralised Clinical Repository

### 18. [Data Engineering: Domains, Contracts and APIs on the Railway](18-DataEngineering.md)

- [The railway, in data engineering terms](18-DataEngineering.md#the-railway-in-data-engineering-terms)
- [Domains on both sides](18-DataEngineering.md#domains-on-both-sides)
- [Some good news: a common root](18-DataEngineering.md#some-good-news-a-common-root)
- [The main link: data and document APIs](18-DataEngineering.md#the-main-link-data-and-document-apis)

### 19. [Data Engineering Patterns: Domains, Products and Contracts](19-DataEngineeringPatterns.md)

- [The great divide of data](19-DataEngineeringPatterns.md#the-great-divide-of-data): operational and analytical planes; messages within the operational plane, data pipelines across; FHIR profiles as a Core Data Model across both
- [1. Domain Ownership](19-DataEngineeringPatterns.md#1-domain-ownership-the-source-owns-the-data): the source owns the data and fixes its quality; DDD bounded contexts; terminology owned at three levels
- [2. Data as a Product](19-DataEngineeringPatterns.md#2-data-as-a-product-published-to-a-contract): FHIR profiles as data contracts, openly published, agreed by the parties that exchange the data
- [3. Self-Serve Data Platform](19-DataEngineeringPatterns.md#3-self-serve-data-platform-shared-infrastructure-and-tooling): the ROX, repositories, terminology services and the IG toolchain; the IGs are contracts, not the platform
- [4. Federated Computational Governance](19-DataEngineeringPatterns.md#4-federated-computational-governance-shared-rules-checked-by-machine): national, regional and local rules, enforced by validation
- [Layered models: conceptual, logical and physical](19-DataEngineeringPatterns.md#layered-models-conceptual-logical-and-physical): the DAPB4121 layers, with NHS England, EHDS (HL7 Europe Base and Core) and NW Genomics as examples; a region reuses the logical model and contributes the physical model and the contract

### 20. [Data Pipelines from Files to FHIR: Loading the Wagons](20-DataPipelines.md)

- [The same four steps every time](20-DataPipelines.md#the-same-four-steps-every-time)
- [An order from a CSV](20-DataPipelines.md#an-order-from-a-csv)
- [Test results from a VCF](20-DataPipelines.md#test-results-from-a-vcf)
- [Reference data from spreadsheets](20-DataPipelines.md#reference-data-from-spreadsheets)
- [Where software and data engineering meet](20-DataPipelines.md#where-software-and-data-engineering-meet)

### 21. [From Free Text to Coded Data: Labelling the Wagons](21-StructuredData.md)

- [Free text to coded findings](21-StructuredData.md#free-text-to-coded-findings)
- [Translating codes between contexts](21-StructuredData.md#translating-codes-between-contexts)
- [Closing the loop with a coded outcome](21-StructuredData.md#closing-the-loop-with-a-coded-outcome)
- [Who adds the label](21-StructuredData.md#who-adds-the-label)

### 22. [Terminology Patterns: Translating Codes and Units](22-TerminologyPatterns.md)

- Scope: codes in operational messages, not clinical coding of reports (NHS England returns, FDP); no extracting codes from PDFs
- [Two kinds of translation](22-TerminologyPatterns.md#two-kinds-of-translation): local to standard at the edge, standard to national with ConceptMaps
- [Pattern 1: Lookup Table](22-TerminologyPatterns.md#pattern-1-lookup-table): in the Message Translator; [which standard code for FFPE](22-TerminologyPatterns.md#which-standard-code-ffpe-in-the-eu-uk-core-and-nhs-sources) in the EU, UK Core and NHS sources, and [why it needs Translate Code](22-TerminologyPatterns.md#why-ffpe-needs-translate-code); [observation codes and units](22-TerminologyPatterns.md#observation-codes-and-units) (UCUM)
- [Pattern 2: Value Set](22-TerminologyPatterns.md#pattern-2-value-set): the list of codes each field may carry; enumerated or by rule; checking, and choosing what to map to
- [Pattern 3: Concept Map](22-TerminologyPatterns.md#pattern-3-concept-map): SNOMED CT to the MDS, one code to two fields, and [exchanging maps without a terminology server](22-TerminologyPatterns.md#exchanging-maps-without-a-terminology-server) (the NW Genomics IG's ConceptMaps)
- [Pattern 4: Terminology Service](22-TerminologyPatterns.md#pattern-4-terminology-service): the ROX offering API access to the maps, Translate Code (`ITI-101`)
- [Pattern 5: External Terminology Service](22-TerminologyPatterns.md#pattern-5-external-terminology-service): terminology federated across the ROX, NHS England and Genomics England Limited; Validate Code (`ITI-99`) and searching codes
- [Pattern 6: AI-Assisted Mapping](22-TerminologyPatterns.md#pattern-6-ai-assisted-mapping): AI proposes, an External Terminology Service validates, the laboratory signs off; no AI on the live channel
- [Adding the patterns to existing HL7 v2 interfaces](22-TerminologyPatterns.md#adding-the-patterns-to-existing-hl7-v2-interfaces): an add-on, the standard code as the CWE alternate; sender and receiver unchanged
- Use case: [NPEx, pathology referrals between laboratories](22-TerminologyPatterns.md#npex-pathology-referrals-between-laboratories-lookup-table): a Lookup Table, local to local, and NHS England's SNOMED CT PaLM as the next step
- Use case: [GM Pathology, mapping local codes with Snoflake](22-TerminologyPatterns.md#gm-pathology-mapping-local-codes-with-snoflake-ai-assisted-mapping) (AI-Assisted Mapping; to be completed)
- [Iterating: from Lookup Table to federated terminology](22-TerminologyPatterns.md#iterating-from-lookup-table-to-federated-terminology)
- [Reducing technical debt: where national bodies help](22-TerminologyPatterns.md#reducing-technical-debt-where-national-bodies-help): NHS England and Genomics England Limited
- [Lessons](22-TerminologyPatterns.md#lessons)

### 23. [Monitoring Network Performance: Data Engineering with NDRS, FDP and OMOP](23-MonitoringNetworkPerformance.md)

- [The telegraph: watching the network](23-MonitoringNetworkPerformance.md#the-telegraph-watching-the-network)
- [Where operational ends and analytics begins](23-MonitoringNetworkPerformance.md#where-operational-ends-and-analytics-begins): software engineering and data engineering, live dashboards versus analytics, data contracts, and where FDP blurs the line
- [Downstream: registries, data platforms and research](23-MonitoringNetworkPerformance.md#downstream-registries-data-platforms-and-research)
- [Fix it upstream](23-MonitoringNetworkPerformance.md#fix-it-upstream)
- [Different models for different jobs](23-MonitoringNetworkPerformance.md#different-models-for-different-jobs), including [the wagons at the clearing house](23-MonitoringNetworkPerformance.md#the-wagons-at-the-clearing-house)

### 24. [Informatics Models](24-InformaticsModels.md)

*Draft outline, being restructured.*

- [1. Why the link is hard](24-InformaticsModels.md#1-why-the-link-is-hard)
- [2. Health informatics models: archetype, template, composition](24-InformaticsModels.md#2-health-informatics-models-archetype-template-composition)
- [3. Domain Driven Design: the hidden bridge](24-InformaticsModels.md#3-domain-driven-design-the-hidden-bridge): bounded contexts, data contracts, aggregates, commands and domain events
- [4. Implementation models](24-InformaticsModels.md#4-implementation-models)
- [5. From document messaging to Domain Events and Resource APIs](24-InformaticsModels.md#5-from-document-messaging-to-domain-events-and-resource-apis), including [a delivery path](24-InformaticsModels.md#a-delivery-path)
- [6. Where each model belongs](24-InformaticsModels.md#6-where-each-model-belongs) and [7. Lessons](24-InformaticsModels.md#7-lessons)

### 25. [The Order Entry Form](25-OrderEntryForm.md)

- [The form travels with the specimen](25-OrderEntryForm.md#the-form-travels-with-the-specimen)
- [From paper to electronic forms](25-OrderEntryForm.md#from-paper-to-electronic-forms)
- [Pre-populating the form](25-OrderEntryForm.md#pre-populating-the-form)
- [From the form to the wagons](25-OrderEntryForm.md#from-the-form-to-the-wagons)
- [What the form can't supply](25-OrderEntryForm.md#what-the-form-cant-supply)

### 26. [Informatics Issues for NHS England](26-InformaticsIssues.md)

- [Summary](26-InformaticsIssues.md#summary)
- [1. Workflow modelling](26-InformaticsIssues.md#1-workflow-modelling)
- [2. Interactions and services](26-InformaticsIssues.md#2-interactions-and-services)
- [3. Towards a solution](26-InformaticsIssues.md#3-towards-a-solution)
- [4. Further areas](26-InformaticsIssues.md#4-further-areas)
- [Recommendations](26-InformaticsIssues.md#recommendations)

## Older documents

Earlier or shorter versions, kept for reference in [OlderDocuments](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/):

- [From HL7 v2 to FHIR Workflow, One Step at a Time](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/HL7v2StandardisationArticle-Short.md), a shorter version of chapter 7 ([PDF](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/HL7v2StandardisationArticle-Short.pdf), [Word](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/HL7v2StandardisationArticle-Short.docx))
- [How To Engineer (scale and deliver) Interoperability](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/HowToEngineerInteroperability.md)
- [Executive summary: Pathway identifiers in diagnostic orders and reports](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/NHSEnglandChangeRequest-ExecutiveSummary.md) ([Word](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/handbook-archive/OlderDocuments/NHSEnglandChangeRequest-ExecutiveSummary.docx))

Chapters were renumbered in December 2026 to follow the parts.

Images used by the chapters are in [images](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/tree/main/images). Some diagrams are generated by the Python scripts in [scripts](scripts/README.md).
