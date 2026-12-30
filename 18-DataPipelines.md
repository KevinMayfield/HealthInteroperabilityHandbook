# Data Pipelines from Files to FHIR: Loading the Wagons

<div class="alert alert-danger" role="alert">
Draft chapter. This is for information and analysis purposes only and is not in active development.
</div>

Not every wagon starts at a station. Some freight arrives at the goods yard on a cart, in
whatever crates the sender had to hand, and has to be loaded onto wagons before it can travel
on the railway. The yard doesn't change the rails or the timetable. It repacks the freight so
it fits the wagons the railway already runs.

A diagnostic network has the same yard. A lot of diagnostic data doesn't start life as an HL7
v2 message or a FHIR resource. It starts as a **file**: a CSV export from a spreadsheet, a VCF
from a sequencing pipeline, or the spreadsheets NHS England publishes for the National Genomic
Test Directory. Before any of it can travel on the network, someone has to load it onto the
wagons described in [Chapter 7: Core Data Model](07-CoreDataModel.md).

That job sits between the two sides described in the
[Introduction](00-Introduction.md#types-of-interoperability). Reading, cleaning and mapping
files is what **data engineering** does every day. The wagons the data has to fit, the
profiles, messages and APIs, are what **software engineering** builds. A data pipeline that
ends in a FHIR resource is where the two meet.

This chapter follows three worked examples, each a notebook you can read with its outputs:

| Notebook | The file | What it becomes |
|---|---|---|
| [03: an order from a CSV](notebooks/03-laboratory-order-from-csv.ipynb) | One row of a CSV of test orders | A laboratory order message, then HL7 v2 `OML_O21`, then a FHIR transaction |
| [05: test results from a VCF](notebooks/05-test-results-from-vcf.ipynb) | A GA4GH VCF from a sequencing pipeline | Genomic `variant` Observations in a Test Results message |
| [14: Test Directory CodeSystems](notebooks/14-national-genomic-test-directory-codesystems.ipynb) | NHS England's Test Directory spreadsheets | The CodeSystems and ConceptMaps in the FHIR Implementation Guide |

## The same four steps every time

Each pipeline does the same four things, in the same order:

1. **Extract.** Read the file and pick out the values: a CSV row, a VCF data line, a
   spreadsheet column.
2. **Map.** Put each value in its place on a wagon: a column becomes `Patient.identifier`,
   a VCF field becomes an Observation component with a LOINC code, a spreadsheet row becomes
   a CodeSystem concept.
3. **Validate.** Check the result against the profile it claims to follow, before it goes
   anywhere.
4. **Load.** Send it on: as a message to the integration engine, as a transaction to a FHIR
   repository, or as a file into the Implementation Guide's source.

Data engineers will recognise this as extract, transform and load. The difference is the
target. An analytics pipeline loads into a warehouse table that the same team designed. These
pipelines load into **profiles and messages that other people designed**, and that other
systems will read. The profile is the contract, and step 3 is where the contract is checked
(see [Chapter 7: The data contract](07-CoreDataModel.md#the-data-contract)).

## An order from a CSV

[Notebook 03](notebooks/03-laboratory-order-from-csv.ipynb) takes one row of a CSV of ctDNA
test orders and builds a laboratory order, following the NW Genomics laboratory order
MessageDefinition.

- **Extract and map.** The row becomes the three resources at the heart of any order: the
  `Patient` (who the test is for), the `ServiceRequest` (the test being ordered) and the
  `Specimen` (the sample). A `MessageHeader` wraps them into a message, with the sender, the
  receiver and the event.
- **Validate.** Each resource is validated on its own, then the whole Bundle, before anything
  is sent.
- **Load.** The message is posted to the integration engine's `$process-message`, then
  converted to HL7 v2 `OML_O21`, because most Trust EPRs and laboratory systems still take
  orders in HL7 v2 (`MSH` from the `MessageHeader`, `PID` from the `Patient`, `ORC` and `OBR`
  from the `ServiceRequest`, `SPM` from the `Specimen`).

The notebook then shows the same order a second way. NHS England's Genomic Order Management
Service expects a FHIR **transaction** Bundle: a batch of REST operations, with no
`MessageHeader`. NW Genomics chose the **message** form because it carries the event and the
routing that the HL7 v2 conversion and the integration engine need, and because it holds
everything a transaction needs. Turning one into the other is mechanical: drop the
`MessageHeader`, and turn each remaining entry into a `POST`.

The data is the same in both. What differs is the exchange pattern: a message to be routed, or
a set of resources to be stored (see
[Chapter 6: Three kinds of message](06-ImplementationPatterns.md#three-kinds-of-message-command-event-and-document)
and [Chapter 12: API Implementation Patterns](12-APIImplementationPatterns.md)). A pipeline
should load into whichever pattern the receiver uses, not choose one for it.

## Test results from a VCF

[Notebook 05](notebooks/05-test-results-from-vcf.ipynb) starts from a GA4GH VCF, the file a
sequencing and bioinformatics pipeline produces, and builds genomic `variant` Observations
following the HL7 Genomics Reporting Implementation Guide.

- **Extract.** The VCF header says what each field means. The notebook reads the header first,
  then the data rows.
- **Map.** Header fields are mapped to LOINC codes, and each variant row becomes a `variant`
  Observation, using lookup tables for the coded values.
- **Add the order.** A VCF knows nothing about the patient or the order. The notebook takes
  the patient, encounter and `ServiceRequest` from the matching HL7 v2 `ORU_R01` and builds
  the Observations again against the real patient, under an NW Genomics `DiagnosticReport`.

What comes out is a **Test Results** message (IHE LTW `LAB-5`), not a Laboratory Report
(`LAB-3`). The difference matters. Test results are the discrete values a machine or pipeline
produces. A laboratory report is the authorised, signed report a clinical scientist issues.
The notebook builds the first, with no PDF and no conclusion, because the VCF only contains
the first. [Notebook 06](notebooks/06-eu-laboratory-report-fhir-document.ipynb) then combines
these results with the narrative report into an EU Laboratory Report, the document NHS
England's Unified Genomic Record expects (see
[Chapter 15](15-EUReportsAndSPR.md)).

A pipeline must not invent what the file doesn't hold. If the source has no conclusion, the
FHIR has no conclusion.

## Reference data from spreadsheets

[Notebook 14](notebooks/14-national-genomic-test-directory-codesystems.ipynb) is a different
kind of pipeline. It doesn't load patient data. It loads **reference data**: the codes that
every order and report depends on.

NHS England publishes the National Genomic Test Directories as spreadsheets, and republishes
them as they change. The NW Genomics FHIR Implementation Guide carries three CodeSystems built
from them:

- **GenomicTestCode**: the legacy `R` and `M` test codes;
- **GenomicClinicalIndication**: the legacy clinical indication codes;
- **DigitalGenomicTestServices**: the new digital Test Directory codes, Test Packages (`TP`)
  and Genomic Tests (`GT`), which are replacing the legacy codes one clinical area at a time.

The notebook downloads the current spreadsheets, checks the CodeSystems against them,
regenerates the FHIR Shorthand source files, and builds ConceptMaps from the legacy codes to
the digital ones. It is written to be **rerun** each time NHS England publishes a new version,
not run once.

The lessons are the ones a data engineer would apply to any slowly changing reference table:

- **Additive, never destructive.** A code missing from the latest spreadsheet isn't deleted.
  Legacy codes that predate a directory's move to digital are kept, and checked against that
  directory's own list of the legacy codes it replaces, rather than assumed. Two retired codes
  were nearly dropped by an early version of the pipeline, and were caught and kept.
- **Provenance on every concept.** Each code carries properties from its source columns: its
  category, its specialist test group, its test method, and for digital tests the Test Package
  it belongs to.
- **Repeatable output.** A rerun on the same spreadsheets produces the same files, byte for
  byte, so a change in the output always means a change in the source.

Reference data is easy to overlook, because it isn't patient data. But every order carries a
test code and every report is matched against one, so a pipeline that refreshes it is part of
the network (see [Chapter 8](08-DirectoryServicesAndRouting.md) and
[Chapter 24: Terminology Patterns](24-TerminologyPatterns.md)).

## Where software and data engineering meet

| | Software engineering asks | Data engineering asks |
|---|---|---|
| **The target** | Which profile, message or API? | Which columns, and which table? |
| **Correctness** | Does it validate against the profile? | Is every row accounted for? |
| **Change** | Is the interface backwards compatible? | Can the load be rerun safely? |
| **History** | Which version of the message was sent? | Which version of the source was loaded? |

A good pipeline needs both sets of questions answered. The notebooks validate every resource
against its profile (the software engineering question), and they also rerun safely, keep
every code and never invent values (the data engineering ones).

## Summary

- A lot of diagnostic data starts as files: CSVs, VCFs and spreadsheets. Loading it onto the
  network's wagons is a data pipeline: extract, map, validate, load.
- The target is a profile or message designed by someone else, so validation against the
  profile is the step that matters most. The profile is the data contract.
- Load into the exchange pattern the receiver uses: a message for routing, or a transaction
  for a repository. The data is the same.
- Don't invent what the source doesn't hold: a VCF gives test results, not a report.
- Reference data, such as the Test Directory, needs a pipeline too: repeatable, additive, and
  with provenance on every code.

## Worked examples

- [Notebook 03: Building a FHIR order message from a CSV](notebooks/03-laboratory-order-from-csv.ipynb)
- [Notebook 05: GA4GH VCF to FHIR Genomics Reporting](notebooks/05-test-results-from-vcf.ipynb)
- [Notebook 14: Refreshing the National Genomic Test Directory CodeSystems](notebooks/14-national-genomic-test-directory-codesystems.ipynb)

## Further reading

- [Chapter 7: Core Data Model](07-CoreDataModel.md): the wagons the pipelines load
- [Chapter 19: From Free Text to Coded Data](19-StructuredData.md): when the source is free text
- [Chapter 20: Monitoring Network Performance](20-MonitoringNetworkPerformance.md): where the
  data goes after the network
- [NW Genomics FHIR Implementation Guide](https://nw-gmsa.github.io/en/): the profiles and
  messages the pipelines load into
- [HL7 Genomics Reporting Implementation Guide](https://build.fhir.org/ig/HL7/genomics-reporting/)
- [NHS England National Genomic Test Directories](https://www.england.nhs.uk/publication/national-genomic-test-directories/)
