# From Free Text to Coded Data: Labelling the Wagons

<div class="alert alert-danger" role="alert">
Draft chapter. This is for information and analysis purposes only and is not in active development.
</div>

A wagon with no label still gets to its destination: the guard knows where it's going. But at
the goods yard nobody can tell what's inside without opening it. Count the coal arriving at a
power station, and you have to open every wagon.

Diagnostic data is often like that. A report reaches the clinician who ordered it, and the
clinician can read it. But the findings are in **free text**, so no system can count them,
chart them or act on them without a person reading the report again. The operational side,
software engineering, has done its job: the wagon arrived. The analytical side, data
engineering, gets a wagon it can't read.

Coded data is the label. It is the point where the two sides depend on each other most:
analytics can only use the codes that operational systems put there, and operational systems
rarely see the benefit of adding them. This chapter follows three worked examples, each a
notebook you can read with its outputs:

| Notebook | The problem | What it shows |
|---|---|---|
| [12: cytogenetics](notebooks/12-haemato-oncology-cytogenetics-structured-observations.ipynb) | A cytogenetics report as free text | Extracting the findings and coding them with LOINC, in FHIR and in HL7 v2 |
| [13: SNOMED CT to HPO](notebooks/13-snomed-to-hpo-genomic-clinical-indication.ipynb) | The EPR codes in SNOMED CT; the order form wants HPO | Where translation works, and where it can't |
| [15: closing the loop](notebooks/15-genomic-results-to-epr-problem-list.ipynb) | A genomic result comes back as text | A coded outcome that updates the EPR problem list |

## Free text to coded findings

[Notebook 12](notebooks/12-haemato-oncology-cytogenetics-structured-observations.ipynb) starts
from two real Haemato-Oncology cytogenetics reports, sent as HL7 v2 `ORU_R01` messages. Every
line of each report is its own `OBX` segment of type `FT` (formatted text), and the test itself
in `OBR-4` isn't coded. Today each report becomes one FHIR `Observation` whose value is the
whole report as a single string.

The notebook structures it in two steps.

- **Extract the variables.** Most of the work is plain pattern matching over the reassembled
  text: the ISCN karyotype string, the FISH result, the conclusion and the amendment markers.
  There is one real HL7 v2 trap: escape sequences such as `\R\` must be decoded before a
  karyotype string that has wrapped across several `OBX` segments is correct.
- **Code them.** The LOINC codes are the ones the NW Genomics Haemato-Oncology pathway
  proposes: `62356-1` for the karyotype, `62367-8` for the FISH result, and the panel
  `62389-2` to group them. This is exploratory: HL7's Genomics Reporting guide doesn't yet have
  confirmed guidance for cytogenomics.

Two points stand out.

- **Nothing is invented.** The `DiagnosticReport.conclusion` holds the report's own conclusion,
  and is empty where the source is empty. The coded conclusion is left out, because no code has
  been agreed. Inline amendment markers become a formal `corrected` status instead of text.
- **Structure doesn't need FHIR.** The same three LOINC codes go straight onto new, coded `OBX`
  segments in the original HL7 v2 message. A laboratory that can't send FHIR can still send
  coded findings.

## Translating codes between contexts

Even when data is coded, it may be coded for the wrong reader. An NHS Trust EPR records a
suspected condition in **SNOMED CT**, the national standard for problem lists and diagnoses.
The genomic rare disease order form wants **HPO** (Human Phenotype Ontology) terms for the
patient's phenotype, and a genomic clinical indication code for the test.

[Notebook 13](notebooks/13-snomed-to-hpo-genomic-clinical-indication.ipynb) uses the Genomics
England terminology server to translate SNOMED CT codes to HPO, live, and records what happens:

- **Signs and findings translate.** A SNOMED CT code for an observed clinical feature maps to
  HPO, and back again.
- **Diagnoses don't.** A SNOMED CT code for a named disease or syndrome returns no mapping.
  This was confirmed for Marfan syndrome, cystic fibrosis and Lynch syndrome. It isn't a gap in
  the map. A diagnosis doesn't correspond to one phenotype, so there is nothing to map it to.
- **Check every code.** Even among findings, coverage varies term by term, so it has to be
  checked rather than assumed. `$validate-code` answers "is this a real code?" more directly
  than reading a failed translation.

So automatic translation helps only when the EPR already records the findings, not just the
diagnosis. Otherwise a clinician has to choose the HPO terms. The same applies to the clinical
indication: there is no automated route from a SNOMED CT diagnosis to a Test Directory code
(see [Chapter 23: Terminology Patterns](23-TerminologyPatterns.md) and
[Chapter 21](21-DataPipelines.md#reference-data-from-spreadsheets)).

## Closing the loop with a coded outcome

[Notebook 15](notebooks/15-genomic-results-to-epr-problem-list.ipynb) follows a result back the
other way, from the genomic laboratory to the referring Trust's EPR problem list, using
suspected Lynch syndrome as the example.

1. The clinician records the suspected condition on the problem list, in SNOMED CT
   (`716318002` Lynch syndrome).
2. The order needs a different code: the clinical indication `R210`, inherited MMR deficiency
   (Lynch syndrome). Today that step is manual.
3. The report comes back. Its published example has a free-text conclusion but no coded
   outcome. The notebook builds the coded outcome that is missing, and shows that a
   `DiagnosticImplication` carries both `R210` and the SNOMED CT code together.
4. The EPR's `Condition` is updated: the same SNOMED CT concept the clinician started with, now
   `confirmed`, with evidence linking it to the genomic finding. The notebook shows this update
   as a payload only; it doesn't send it.

This is the label doing its job twice. The coded outcome lets the EPR act on the result,
updating its own problem list without a person retyping it. The same code is what a registry
or an analyst needs later (see
[Chapter 24: Monitoring Network Performance](24-MonitoringNetworkPerformance.md)).

## Who adds the label

The label has to be added where the data is created: in the laboratory system, the EPR or the
order form. Data engineering can extract some of it afterwards, as notebook 12 does, but only
by reverse engineering text that a person wrote for another person. Every downstream use pays
that cost again.

That is why coded data is a shared problem, not a data engineering one:

- **Operational systems** have to send codes, even where the clinician reading the report
  doesn't need them.
- **Analytics** has to say which codes it needs, early enough for the operational systems to
  add them.
- **Standards** have to exist for the findings, and for some, such as cytogenetics, they are
  still being agreed (see
  [Chapter 29: Informatics Issues](29-InformaticsIssues.md#recommendations)).

## Summary

- Free text reaches the clinician, but no system can count, chart or act on it. Coded data is
  the label that lets both sides use the same report.
- Free text can sometimes be structured afterwards, but it is reverse engineering, and nothing
  should be invented that the source doesn't say.
- Coded findings don't need FHIR: the same LOINC codes can go onto HL7 v2 `OBX` segments.
- Codes for one context don't always translate to another: findings map from SNOMED CT to HPO,
  diagnoses don't.
- A coded outcome closes the loop: it updates the EPR problem list and serves analytics later.

## Worked examples

- [Notebook 12: Haemato-Oncology cytogenetics, from free text to structured Observations](notebooks/12-haemato-oncology-cytogenetics-structured-observations.ipynb)
- [Notebook 13: SNOMED CT in the EPR, HPO on the order form](notebooks/13-snomed-to-hpo-genomic-clinical-indication.ipynb)
- [Notebook 15: Genomic results back onto the EPR problem list](notebooks/15-genomic-results-to-epr-problem-list.ipynb)

## Further reading

- [Chapter 21: Data Pipeline Patterns](21-DataPipelines.md): pipelines from files to FHIR
- [Chapter 23: Terminology Patterns](23-TerminologyPatterns.md): translating codes and units
- [Chapter 25: Informatics Models](25-InformaticsModels.md): archetypes, templates and data
  contracts
- [NW Genomics Haemato-Oncology Diagnostic Pathway](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/HaematoOncologyPathway.md)
- [Genomics England terminology server](https://re-docs.genomicsengland.co.uk/terminology_server)
