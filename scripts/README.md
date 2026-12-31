# Diagram scripts

Python scripts that generate some of the handbook diagrams in [images](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/tree/main/images).
Each script writes its SVG, and, if `rsvg-convert` (librsvg) is installed, a 1600 px
wide PNG for LinkedIn and other places that don't accept SVG.

Run them from anywhere; they write to the handbook's `images` folder:

```sh
python3 scripts/event_signals.py
```

| Script | Diagram | Used in |
|---|---|---|
| `interop_hard_parts.py` | Interoperability: the hard parts (the golden record against pipes and filters, topics and APIs) | Introduction |
| `interop_together.py` | Bringing it together (the three patterns, with openEHR and FHIR profiles as the data contracts) | Introduction |
| `terminology_patterns.py` | Two kinds of translation (local to standard with a lookup table; standard to national with a ConceptMap) | Chapter 22 |
| `terminology_ownership.py` | Who owns the translation (one SNOMED CT code for two laboratories' labels; central, regional and local ownership) | Chapter 22 |
| `distribution_pyramid.py` | Systems of systems: four levels (care settings, ICS, region, national) as a pyramid | Introduction |
| `distribution_systems_matrix.py` | Level 1: the systems in each care setting (system types against primary, secondary, tertiary, social care and community-based support) | Introduction |
| `distribution_trust_pyramid.py` | Inside an NHS Trust: Trust-wide systems, clinical support services and clinical departments as a pyramid, with the systems each uses | Introduction |
| `distribution_trust_mesh.py` | Inside an NHS Trust the workflows are defined: the TIE joins the Trust's systems with HL7 v2 messages (ADT, OML_O21, OMG_O19, ORU_R01, MDM_T02, RDE_O11); beyond the Trust, often not defined | Introduction |
| `distribution_interop_split.py` | Types of interoperability: operational (software engineering) and analytical (data engineering) at each level, from NHS Trust to national | Introduction |
| `distribution_primary_mesh.py` | Inside primary care, NHS England APIs are the middleware: e-RS, EPS, MESH, GP2GP, GP Connect, PDS and NHS login; pathology orders through local order comms | Introduction |
| `distribution_decoupled.py` | Between organisations, sharing is defined but workflow often isn't: a Health Information Exchange (IHE XDS, or IHE MHD and data APIs) as the hub, with pathology and imaging networks, orders and reports often not defined, and IHE LTW and ILW added on top by NW Genomics | Introduction |
| `directory_services_routing.py` | Which station takes which train | Chapters 1 and 6 |
| `gossip_notices.py` | A new station, or a train that no longer stops | Chapter 1 |
| `gossip_spread.py` | How a notice spreads along the line | Chapter 1 |
| `document_train_marshalling.py` | Marshalling the document train | Chapter 13 |
| `composition_wagon.py` | The Composition wagon | Chapter 13 |
| `order_report_trains.py` | The order goes out, the report comes back; One spell, many orders; Unsolicited results; Tests ordered together; Reflex orders; Sub-contracted orders | Chapter 5 |
| `event_signals.py` | Where events are emitted | Chapter 8 |
| `clearing_house_wagons.py` | The wagons at the clearing house | Chapter 23 |
| `operational_vs_analytics.py` | Two views of the same railway | Chapter 23 |
| `data_mesh_planes.py` | The two planes at a glance (users and interfaces; FHIR REST alongside SQL; REST writes inside a system, events between systems); SQL and FHIR REST side by side; The operational data lake (in one picture, and before and after); The great divide (Command, Event and Document Messages within the operational plane, data pipelines to the analytical plane, FHIR profiles as the contract across both); Data mesh on the railway (the four principles, by IHE domain); Layered models (conceptual, logical and physical for DAPB4121, EHDS and NW Genomics) | Chapter 19 |
| `tie_hexagonal.py` | The Trust Integration Engine as a hexagonal architecture: Message Store, Router and Translator at the core; HL7 v2 ports and adapters for PAS, EPR, LIMS and document sources | Health Infrastructure Patterns, pattern 1 |
| `xds_hexagonal.py` | IHE XDS as a hexagonal architecture, with one actor per role (Patient Identity Source, Document Source, Document Consumer) and several formats per actor over one data model: an EDMS split into a Document Registry and a Document Repository; patient identity and document feeds (MDM_T02, ITI-41, MHD ITI-65); find and retrieve API (ITI-18/43); XDS modernised with an MHD facade (ITI-65 in, ITI-67/68 out); IHE XCA across communities as Scatter-Gather (ITI-38, ITI-39), and with SOAP and RESTful side by side (Responding Gateways on SOAP, both, or MHD only) | Health Infrastructure Patterns, patterns 2 and 3 |
| `broker_hexagonal.py` | Document notifications: a Topics Broker (Pub/Sub) (often an extension of the TIE) as a hexagonal architecture; publish (DSUB ITI-54, DSUBm ITI-111, MDM_T02), subscribe (ITI-52, ITI-110), notify (ITI-53, ITI-112, MDM_T01) | Health Infrastructure Patterns, pattern 4 |
| `ehr_hexagonal.py` | The EHR as a hexagonal architecture: secondary care (ADT, ORM_O01/OML_O21, MDM_T02 out; ORU_R01 in; MHD ITI-67/68 and IPA/QEDm APIs) and an NHS GP system (registration to NHS England, eRS, order comms, MESH results and documents; GP Connect and IM1) | Health Infrastructure Patterns, pattern 5 |
| `hie_hexagonal.py` | Health Information Exchange, part 2: federated (Master Patient Index (PMIR), record locator, Scatter-Gather to EHR APIs: MHD and IPA, US Core, GP Connect) and a Centralised Clinical Repository (MDM_T02, ITI-41, ITI-65/105 feeds, and FHIR RESTful writes with a caution) | Health Infrastructure Patterns, pattern 5 |
| `rox_hexagonal.py` | The Regional Orchestration Exchange as a hexagonal architecture: Process Manager, Router and Translator, topics and subscriptions; ADT/PIX, OML_O21 and events in; ORU_R01, events and topic events out; a mesh of ROXes, each delivering locally inside its own IG boundary | Health Infrastructure Patterns, pattern 6 |
| `infrastructure_journey.py` | The journey: each infrastructure pattern evolved from a simpler one that worked (Gall's law), with examples, and what is next | Health Infrastructure Patterns, index |
| `hidden_infrastructure.py` | The hidden infrastructure as an iceberg: the record's name and supplier above the waterline; HIEs, XDS, XCA, FHIR APIs, MPIs, TIEs, feeds and brokers below | Health Infrastructure Patterns, index |
| `document_from_wagons.py` | Assembling the document from the wagons | Chapter 13 |
| `order_entry_form.py` | Loading the wagons from the order form | Chapter 25 |
| `core_wagons.py` | The patient, encounter, service request and diagnostic report wagons | Chapter 7 |
| `specimen_journey_gs1.py` | From sample to result (after GS1 UK, page 12) | Chapter 10 |
| `covid_pass_tunnel.py` | Through the tunnel: the NHS COVID Pass | Chapter 1 |
| `trains_and_queries.py` | Trains into the yard; Queries on the wagons | Chapter 14 |
| `rdx_standards.py` | Built on published standards (a badge wall, not the standards bodies' logos) | ROX introduction (`proposals/RDX-Introduction.md`, in the nw-gmsa-use-cases repository) |
| `rdx_network_routes.py` | One station, many lines | ROX introduction (`proposals/RDX-Introduction.md`, in the nw-gmsa-use-cases repository) |
| `rdx_mesh.py` | A mesh of exchanges (after the wireless mesh network) | ROX introduction (`proposals/RDX-Introduction.md`, in the nw-gmsa-use-cases repository) |
| `rdx_node.py` | Inside a ROX node | ROX introduction (`proposals/RDX-Introduction.md`, in the nw-gmsa-use-cases repository) |
| `rdx_beyond_genomics.py` | One exchange, three diagnostic services (genomics, pathology, imaging) | ROX introduction (`proposals/RDX-Introduction.md`, in the nw-gmsa-use-cases repository) |

The EU report Composition diagrams for Chapter 15 (`eu-*.svg`) are generated by `rie-pitch/generate.py` in the nw-gmsa-use-cases repository, with the Chapter 24 informatics diagrams. So are the Chapter 22 terminology pattern diagrams (`rie-terminology-*.svg`).

Edit the script, not the SVG, so the two stay in step. The scripts use only the Python
standard library.

Other diagrams:

- The Regional Orchestration Exchange diagrams (`rie-*.svg`, chapter 6) are generated by
  `rie-pitch/generate.py` in the nw-gmsa-use-cases repository, which writes into this repository's
  `images` folder when the two are cloned side by side.
- The remaining chapter 1 diagrams (the network map, locomotive changeover, specimen and
  result wagons and others) were drawn directly as SVG; edit those files by hand and
  regenerate the PNG with `rsvg-convert -w 1600 <file>.svg -o <file>.png`.
