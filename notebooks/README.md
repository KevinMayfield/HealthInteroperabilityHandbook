# Notebooks

Worked examples, in Jupyter notebooks, that build and check the messages, documents and resources the
handbook describes: FHIR search, orders and reports, HL7 v2 to FHIR, genomics reporting, order entry
forms and terminology. Each is saved with its outputs, so you can read it without running it.

The links open each notebook on GitHub, which shows it with its outputs.

| # | Notebook |
|---|---|
| 01 | [FHIR Basics — Part 1: Searching](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/01-fhir-search-basics.ipynb) |
| 02 | [Work Orders — Part 2: A Worked Example (Task-Based)](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/02-work-orders-worked-example.ipynb) |
| 03 | [Orders — Part 3: Building a FHIR Order Message from a CSV](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/03-laboratory-order-from-csv.ipynb) |
| 04 | [Reports — Part 4: Converting HL7 v2 `ORU^R01` into a FHIR Message](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/04-laboratory-report-fhir-from-hl7v2.ipynb) |
| 05 | [Test Results — Part 5: GA4GH VCF → FHIR Genomics Reporting + NW-GMSA R01](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/05-test-results-from-vcf.ipynb) |
| 06 | [EU Laboratory Report — Part 6: From FHIR Messages to a FHIR Document](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/06-eu-laboratory-report-fhir-document.ipynb) |
| 07 | [FHIR Repository — Part 7: RESTful Events and Aggregates](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/07-fhir-repository-events-and-aggregates.ipynb) |
| 08 | [dWGS — Part 8: Data Requirements (NEY GMS → NW GMS, RGL to SGL)](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/08-subcontracted-laboratory-order-from-external-glh.ipynb) |
| 09 | [LIMS Integration with the Genomic Order Management Service — FHIR to HL7 v2](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/09-genomic-order-management-fhir-to-hl7v2-for-lims.ipynb) |
| 10 | [Histocompatibility and Immunogenetics — HL7 v2 to and from the NW Standard](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/10-histocompatibility-immunogenetics-hl7v2-nw-standard.ipynb) |
| 11 | [Forms — From `Questionnaire` to a FHIR `O21` Order](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/11-order-entry-forms-questionnaire-to-fhir-o21.ipynb) |
| 12 | [Haemato-Oncology Cytogenetics: From Free-Text HL7 v2 to Structured Observations](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/12-haemato-oncology-cytogenetics-structured-observations.ipynb) |
| 13 | [Suspected Condition: SNOMED CT in the EPR, HPO on the Order Form](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/13-snomed-to-hpo-genomic-clinical-indication.ipynb) |
| 14 | [Refreshing the National Genomic Test Directory CodeSystems](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/14-national-genomic-test-directory-codesystems.ipynb) |
| 15 | [Closing the Loop: Genomic Results Back Onto the EPR Problem List](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/15-genomic-results-to-epr-problem-list.ipynb) |
| 16 | [PractitionerRole — Part 16: Building One Resource in Five Stacks](https://github.com/KevinMayfield/HealthInteroperabilityHandbook/blob/main/notebooks/16-practitionerrole-across-languages.ipynb) |

## Running them

The notebooks were written against the NW Genomics test environment and its test data, which are
not public. To run them you need a clone of that testing repository: start Jupyter with it as the
working directory, because the notebooks read its `Input/`, `Output/` and `Results/` folders and
some import its `IntegrationTest` module. Server addresses and credentials come from environment
variables (a `.env` file), never from the notebooks.

All patient identifiers in the saved outputs are test numbers (for example NHS numbers in the
NHS England test ranges); no real patient data is used.
