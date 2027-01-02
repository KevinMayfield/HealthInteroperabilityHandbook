# Notebooks

Worked examples, in Jupyter notebooks, that build and check the messages, documents and resources the
handbook describes: FHIR search, orders and reports, HL7 v2 to FHIR, genomics reporting, order entry
forms and terminology. Each is saved with its outputs, so you can read it without running it.

Each notebook is shown here with its saved outputs; on GitHub, the links open GitHub's notebook view.

Each notebook is a worked example for a chapter; the chapter says what it shows.

| # | Notebook | Chapter |
|---|---|---|
| 01 | [FHIR Basics — Part 1: Searching](01-fhir-search-basics.ipynb) | [11. API Implementation Patterns](../13-APIImplementationPatterns.md) |
| 02 | [Work Orders — Part 2: A Worked Example (Task-Based)](02-work-orders-worked-example.ipynb) | [5. Analysis Patterns](../05-ProcessModels.md) |
| 03 | [Orders — Part 3: Building a FHIR Order Message from a CSV](03-laboratory-order-from-csv.ipynb) | [21. Data Pipeline Patterns](../21-DataPipelines.md) |
| 04 | [Reports — Part 4: Converting HL7 v2 `ORU^R01` into a FHIR Message](04-laboratory-report-fhir-from-hl7v2.ipynb) | [6. Health Enterprise Integration Patterns](../07-ImplementationPatterns.md) |
| 05 | [Test Results — Part 5: GA4GH VCF → FHIR Genomics Reporting + NW-GMSA R01](05-test-results-from-vcf.ipynb) | [21. Data Pipeline Patterns](../21-DataPipelines.md) |
| 06 | [EU Laboratory Report — Part 6: From FHIR Messages to a FHIR Document](06-eu-laboratory-report-fhir-document.ipynb) | [14. EU Reports and the NHS England Single Patient Record](../16-EUReportsAndSPR.md) |
| 07 | [FHIR Repository — Part 7: RESTful Events and Aggregates](07-fhir-repository-events-and-aggregates.ipynb) | [13. A Genomic Clinical Repository](../15-GenomicClinicalRepository.md) |
| 08 | [dWGS — Part 8: Data Requirements (NEY GMS → NW GMS, RGL to SGL)](08-subcontracted-laboratory-order-from-external-glh.ipynb) | [7. Core Data Model](../08-CoreDataModel.md) |
| 09 | [LIMS Integration with the Genomic Order Management Service — FHIR to HL7 v2](09-genomic-order-management-fhir-to-hl7v2-for-lims.ipynb) | [6. Health Enterprise Integration Patterns](../07-ImplementationPatterns.md) |
| 10 | [Histocompatibility and Immunogenetics — HL7 v2 to and from the NW Standard](10-histocompatibility-immunogenetics-hl7v2-nw-standard.ipynb) | [7. Core Data Model](../08-CoreDataModel.md) |
| 11 | [Forms — From `Questionnaire` to a FHIR `O21` Order](11-order-entry-forms-questionnaire-to-fhir-o21.ipynb) | [23. The Order Entry Form](../26-OrderEntryForm.md) |
| 12 | [Haemato-Oncology Cytogenetics: From Free-Text HL7 v2 to Structured Observations](12-haemato-oncology-cytogenetics-structured-observations.ipynb) | [19. From Free Text to Coded Data](../22-StructuredData.md) |
| 13 | [Suspected Condition: SNOMED CT in the EPR, HPO on the Order Form](13-snomed-to-hpo-genomic-clinical-indication.ipynb) | [19. From Free Text to Coded Data](../22-StructuredData.md) |
| 14 | [Refreshing the National Genomic Test Directory CodeSystems](14-national-genomic-test-directory-codesystems.ipynb) | [21. Data Pipeline Patterns](../21-DataPipelines.md) |
| 15 | [Closing the Loop: Genomic Results Back Onto the EPR Problem List](15-genomic-results-to-epr-problem-list.ipynb) | [19. From Free Text to Coded Data](../22-StructuredData.md) |
| 16 | [PractitionerRole — Part 16: Building One Resource in Five Stacks](16-practitionerrole-across-languages.ipynb) | [11. API Implementation Patterns](../13-APIImplementationPatterns.md) |

## Running them

The notebooks were written against the NW Genomics test environment and its test data, which are
not public. To run them you need a clone of that testing repository: start Jupyter with it as the
working directory, because the notebooks read its `Input/`, `Output/` and `Results/` folders and
some import its `IntegrationTest` module. Server addresses and credentials come from environment
variables (a `.env` file), never from the notebooks.

All patient identifiers in the saved outputs are test numbers (for example NHS numbers in the
NHS England test ranges); no real patient data is used.
