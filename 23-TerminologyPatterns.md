# Terminology Patterns: Translating Codes and Units

Status: draft, December 2026. A first iteration: it starts with the simplest pattern and adds one step at a time.

Every railway company described the goods it carried in its own words. That worked on its own line, but a wagon
travelling across three companies' lines needed a description all three understood, so the clearing house kept one
classification that every company's descriptions could be matched to ([Chapter 24](24-MonitoringNetworkPerformance.md)).

Diagnostic data has the same problem. Laboratories, analysers and EPRs name the same specimen, test and unit
differently. A specimen is `FFPET` in one LIMS and `TISSUE-FFPE` in another; a unit is `% (IS)` on one analyser and `%`
on the next. Standard code systems (SNOMED CT, LOINC and UCUM) are the shared classification. This chapter is about how
local codes are matched to them, and then on to the codes national datasets ask for.

It builds on the [Terminology use case](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/Terminology.md), which has the detail: the maps, the terminology servers,
the rules and a worked example for BCR-ABL monitoring. This chapter takes the patterns in order, simplest first.

> **Scope: codes in operational messages, not clinical coding of reports.**
>
> "Coding" means two different things in the NHS, and this chapter is about only one of them.
>
> - **Clinical coding** happens *after* care, around the report or the record. Coders, or increasingly natural language
>   processing, read reports and notes, often PDFs or free text, and assign codes (ICD-10, OPCS-4, SNOMED CT) for
>   national returns, payment and analysis: Hospital Episode Statistics, cancer registration and the national datasets
>   NHS England collects, and analytical platforms such as the Federated Data Platform (FDP). It is analytical, and it
>   works on what has already been written
>   ([Operational or analytical?](00-Introduction.md#operational-or-analytical)).
> - **Terminology in data exchange** happens *during* care, in the messages themselves. The specimen type, the test,
>   the result and its unit are already coded by the sending system, in its own local codes; the patterns here make
>   those codes understood by the receiver, as the message passes.
>
> The two meet: a report whose specimen, test and results already carry standard codes needs far less coding
> afterwards, and the national datasets can be filled from the message rather than from the PDF. But the patterns here
> don't extract codes from PDF reports or free text. If a value only exists in a PDF, the fix is to send it as data
> from the system that knows it, not to code it again downstream.

## Two kinds of translation

![Two kinds of translation: local to standard at the edge with a lookup table, standard to national with ConceptMaps](images/terminology_patterns.svg)

There are two different jobs, and they need different tools:

| | Local to standard | Standard to national |
|---|---|---|
| **From and to** | A sender's local codes to SNOMED CT, LOINC and UCUM | SNOMED CT and LOINC to a national dataset's codes, such as the NHS England Genomics Master Dataset (MDS) |
| **Where** | At the edge: as the message enters the network (each ROX node) | Where a dataset asks for it: on the way to a national service or a registry |
| **Shape** | Small, mostly one to one, and changes when the sender's system changes | Shared by everyone, versioned, and can be one to many |
| **Owner** | The laboratory that owns the local codes | The dataset's owner, with the standard's release |
| **Pattern** | A **Lookup Table** is usually enough (Pattern 1), mapping to a **Value Set** (Pattern 2) | A **Concept Map** (Pattern 3), offered by a **Terminology Service** (Pattern 4) and checked against an **External Terminology Service** (Pattern 5) |
{:.grid}

The first is not a smaller version of the second. A local lookup table belongs to one sender and changes with it; a
full ConceptMap on a terminology server would add governance and infrastructure that a handful of codes doesn't need.
The second is shared by every sender and has to follow each release of SNOMED CT, LOINC and the dataset, which is
where ConceptMaps and terminology servers come in. The patterns below go from one to the other in four steps.

One rule applies to both: **add, never replace**. The local code, value and unit always travel with the standard code,
so a receiver can always see what was sent.

## Pattern 1: Lookup Table

> **Problem:** a message carries a sender's local codes, which nobody else can interpret.
> **Solution:** a table of the sender's local codes and the standard code for each, applied as the message passes
> through, adding the standard code next to the local one.

![Lookup Table: local codes to standard codes](images/rie-terminology-lookup.svg)

The first pattern an integration engine reaches for is a lookup table inside its
[Message Translator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html). The ROX
already has a Message Translator for each laboratory system, converting its format into the regional standard
([Chapter 7](07-ImplementationPatterns.md#2-message-translator-any-format-in-the-regional-standard-out)). Translating
the format is only half the job: the codes inside the message need translating too, and a lookup table is how the
translator does it.

The starting point is the code as the sender sends it, with its code system, so a receiver knows whose code it is. In
HL7 v2 a coded field (`CWE`) names its code system in the third component; in FHIR a `Coding` has a `system`.

```
SPM|1|...||FFPET^FFPE tissue^690S0|...
```

`690S0` is the laboratory's own code system, named after its ODS code. A receiver can store and display this, but it
can't check it against a value set or use it in a national dataset.

The lookup table adds a standard code next to the local one. It is a list of rows: the local code and its code
system, and the standard code to add.

| Local code | Local code system | Standard code | Display |
|---|---|---|---|
| `FFPET` | `690S0` | SNOMED CT `441652008` | Formalin-fixed paraffin-embedded tissue specimen |
| `BLD` | `690S0` | SNOMED CT `119297000` | Blood specimen |
{:.grid}

*Illustrative local codes.*

The ROX already holds tables like this (the `ConceptMaps` lookup table, keyed by local code and code system). The
mapped specimen type then carries both codes, the standard one first:

```
SPM|1|...||441652008^Formalin-fixed paraffin-embedded tissue specimen^SNM3^FFPET^FFPE tissue^690S0|...
```

```json
"type": {
  "coding": [
    { "system": "http://snomed.info/sct", "code": "441652008",
      "display": "Formalin-fixed paraffin-embedded tissue specimen" },
    { "system": "https://fhir.nwgenomics.nhs.uk/CodeSystem/690S0", "code": "FFPET", "display": "FFPE tissue" }
  ]
}
```

*The local code system URI is illustrative.*

Why a lookup table and not a ConceptMap? A laboratory has tens of specimen types, not thousands; each maps to one
SNOMED CT concept; and the table changes when the laboratory's LIMS changes, not when SNOMED CT is released. A table
the laboratory can read and sign off is enough. It can be published as a ConceptMap later, without changing how it is
used, and a table can equally be loaded from a Concept Map someone else has published (Pattern 3).

Because the standard code is added and the local one kept, the translator is also acting as a
[Content Enricher](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DataEnricher.html): the message
gains data it didn't arrive with, and loses none. The ROX's table today replaces the local code with the mapped one;
moving to add and keep is phase 1 of the [Terminology use case](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/Terminology.md#phases).

### Which standard code? FFPE in the EU, UK Core and NHS sources

The table above maps `FFPET` to SNOMED CT `441652008`. The code exists in SNOMED CT, but we haven't found an NHS source
that says it is the one to use. Checked in December 2026:

| Source | What it gives for an FFPE specimen |
|---|---|
| **HL7 Europe Laboratory Report** [Specimen Types](https://hl7.eu/fhir/laboratory/ValueSet-lab-specimenType-eu-lab.html) (2.1.0) | A list of about 450 specimen types, but none for FFPE. The nearest are `119376003` Tissue specimen and, if it is known to be tumour, `258435002` Tumor tissue specimen. The binding is *preferred*, so another code can be used |
| **UK Core** [Specimen Type](https://simplifier.net/hl7fhirukcorer4/valueset-ukcore-specimentype) (2.2.1) | Too generic to choose from: every SNOMED CT descendant of Specimen, Substance, Body structure, Morphologically abnormal structure and Physical object. `441652008` is allowed, and so is almost anything else |
| **NHS England Genomics MDS** | `FFPE` as a picklist value (PS-012), with no SNOMED CT code |
| **NW Genomics** [Specimen Type](https://nw-gmsa.github.io/en/ValueSet-specimen-type.html) (2.3.3) | `441652008` Formalin-fixed paraffin-embedded tissue specimen: a regional choice, added to codes taken from the EU list |
{:.grid}

With the EU list alone, the same specimen would be sent as:

```
SPM|1|...||119376003^Tissue specimen^SNM3^FFPET^FFPE tissue^690S0|...
```

That is correct, but the standard code no longer says the tissue is FFPE, which matters to a genomics laboratory; only
the local code does. So this chapter uses `441652008`. The Czech national version of the specimen type list
[includes it too](https://github.com/HL7-cz/terminology/blob/HEAD/input/fsh/value-sets/LAB/VS-lab-specimenType--1.0.0.fsh).

#### Why FFPE needs Translate Code

FFPE shows why the patterns after the Lookup Table are needed. Mapping the local code to "the standard code" isn't
enough, because each receiver asks for a different one for the same specimen:

| Receiver | What it expects for this FFPE specimen | Compared with `441652008` |
|---|---|---|
| NW Genomics, and UK Core | `441652008` Formalin-fixed paraffin-embedded tissue specimen | Equivalent |
| A receiver using only the HL7 Europe list (for example, cross-border under the EHDS) | `119376003` Tissue specimen, or `258435002` Tumor tissue specimen | **Wider**: the code no longer says FFPE |
| NHS England Genomics MDS | A specimen type in PS-011 *and* `FFPE` in PS-012 | One code to **two fields** |
| iGene LIMS | `SAMPLE: FFPE-SL` slides, `FFPE-SH` shavings or `FFPE-PCS` positively charged slides | **Narrower**: which one depends on the form sent, so the IG's map marks each as *related to* |
| A sender using `3040001000004107` Paraffin embedded tissue block specimen | Also in SNOMED CT, but a sibling of `441652008` under Tissue specimen, not a subtype of it | **Neither**: a different concept that needs its own map row. The NW Genomics value set now includes it, mapped to iGene `SAMPLE: FFPE-WB` wax block |
{:.grid}

*SNOMED CT relationships checked on the International Edition, July 2026; the iGene targets are from the NW Genomics
IG's [Sample Type (SNOMED) to iGene Specimen Type](https://nw-gmsa.github.io/en/ConceptMap-SampleTypeSCTtoIGENE.html)
map.*

No one code satisfies every receiver, and none will while the EU, UK and national lists differ. So the work splits
the way the patterns do:

1. **Code once, as specifically as possible, at the edge** (Pattern 1): `FFPET` to `441652008`.
2. **Translate for each receiver** (Patterns 3 and 4): a Concept Map from `441652008` to what that receiver accepts,
   with the equivalence saying what is lost. A partner asks with Translate Code (`ITI-101`):

```
GET [base]/ConceptMap/$translate
    ?system=http://snomed.info/sct
    &code=441652008
    &target=http://hl7.eu/fhir/laboratory/ValueSet/lab-specimenType-eu-lab
```

```json
{
  "resourceType": "Parameters",
  "parameter": [
    { "name": "result", "valueBoolean": true },
    { "name": "match", "part": [
      { "name": "equivalence", "valueCode": "wider" },
      { "name": "concept", "valueCoding": { "system": "http://snomed.info/sct", "code": "119376003",
                                            "display": "Tissue specimen" } }
    ] }
  ]
}
```

*Illustrative: no such map is published yet.*

The direction matters. `441652008` can be translated to `119376003` for an EU receiver, but `119376003` can never be
translated back to FFPE: the information has gone. That is why the most specific code is chosen at the edge, why the
equivalence is recorded, and why the local code always travels with the standard one (add, never replace).

A national decision would shrink the problem but not remove it: one short list of specimen types, with one code for
each, so that every region's lookup tables point at the same place. The EU and the iGene LIMS would still need
translating to.

### Observation codes and units

The same lookup table approach applies to observation codes, with one addition: a numeric result has a unit, and the
unit needs a standard code too.

The [Primary Sample](https://nw-gmsa.github.io/en/StructureDefinition-PrimarySample.html) model has a tumour cell
content example from a cellular pathology laboratory:

```
OBX|1|NM|TCC^Tumour cell content^690S0||40|%^percent^UCUM|||||F
```

#### The code

`TCC` is the laboratory's local code. Which standard code it maps to depends on what was measured:

| What was measured | MDS | Standard code |
|---|---|---|
| Tumour cell content of the whole section | PS-015 | SNOMED CT `371510003` Proportion of specimen involved by tumour (marked *TBC* in the MDS) |
| Tumour cell content of the marked area | PS-026 | **None identified** |
{:.grid}

In the Primary Sample example, `TCC` is the marked area, so there is no standard code to add. That is normal, not an
error: the local code travels on its own, and the lookup table records the row as **unmatched**, so it can be told
apart from a code nobody has looked at yet. When a standard code is published, the row is updated and nothing else
changes.

The standard code won't always be SNOMED CT. Some interfaces use LOINC for observations, because an equivalent SNOMED CT
concept doesn't exist. The lookup table should record which code system each row maps to.

A code can also be close but not exact. For the faecal immunochemical test (FIT), LOINC `27396-1` matches what is measured
but doesn't state the method ([Chapter 4](04-ClinicalPathways.md#an-example-the-test-changed-the-message-didnt)). Record
that in the lookup table too, and ask the laboratory to confirm it.

#### The unit: UCUM

Units are coded in [UCUM](https://ucum.org/), the Unified Code for Units of Measure. Here the sender already says the
unit is UCUM (`^UCUM` in the third component of `OBX-6`), so the code is used as sent:

```json
{
  "resourceType": "Observation",
  "status": "final",
  "code": {
    "coding": [
      { "system": "https://fhir.nwgenomics.nhs.uk/CodeSystem/690S0", "code": "TCC", "display": "Tumour cell content" }
    ],
    "text": "Tumour cell content (marked area)"
  },
  "focus": [ { "reference": "Specimen/H23-41022-A1-S1" } ],
  "valueQuantity": { "value": 40, "unit": "%", "system": "http://unitsofmeasure.org", "code": "%" }
}
```

Where a sender doesn't use UCUM, the ROX (`ROX.FHIR.Units`) adds the UCUM code from a lookup table of known spellings,
for example `% (IS)` to `%`, and lists any unit it doesn't recognise for review. **The value is never converted**, and
the sender's unit is always kept in `Quantity.unit`. Converting between units (for example `mg/dL` to `mmol/L`) depends
on the substance and needs a factor the laboratory has signed off; the
[Terminology use case](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/Terminology.md#units) sets out the five kinds of unit problem and which are safe to fix.

## Pattern 2: Value Set

> **Problem:** sender and receiver both use SNOMED CT but pick different codes for the same thing, and a code can be
> valid SNOMED CT yet wrong for the field (FFPE above: `441652008`, `119376003` or `3040001000004107`).
> **Solution:** publish, for each coded field, the list of codes that may be used (in FHIR, a `ValueSet` bound to the
> element), map to codes on that list, and check codes against it.

![Value Set: the list of codes a field may carry, used to choose and to check](images/rie-terminology-valueset.svg)

A Lookup Table says *what* a local code becomes; a value set says *which* standard codes are acceptable targets at
all. Without one, "map to SNOMED CT" means choosing from hundreds of thousands of concepts, and two laboratories mapping
the same specimen will choose differently. With one, the laboratory maps to a short list, and the receiver knows every
code it can be sent.

**Two shapes, and only one helps choose.**

| | Enumerated (a list of codes) | Defined by a rule (intensional) |
|---|---|---|
| **Example** | HL7 Europe [Specimen Types](https://hl7.eu/fhir/laboratory/ValueSet-lab-specimenType-eu-lab.html) (about 450 codes); NW Genomics [Specimen Type](https://nw-gmsa.github.io/en/ValueSet-specimen-type.html) | UK Core [Specimen Type](https://simplifier.net/hl7fhirukcorer4/valueset-ukcore-specimentype): every descendant of Specimen and four other hierarchies |
| **Checking a code** | Yes | Yes |
| **Choosing a code** (a mapper, a pick list) | Yes: the list is the choice | Hardly: almost any code passes |
{:.grid}

The NW Genomics value set takes the codes genomics needs from the EU list and adds the ones it lacks: FFPE
(`441652008`), paraffin block (`3040001000004107`), freeze dried specimen, cultured cells, thyroid cyst fluid and RNA.
It is not a strict subset of the EU list, which is why [FFPE needs Translate Code](#why-ffpe-needs-translate-code) for
an EU-only receiver.

```json
{
  "resourceType": "ValueSet",
  "url": "https://fhir.nwgenomics.nhs.uk/ValueSet/specimen-type",
  "compose": {
    "include": [ {
      "system": "http://snomed.info/sct",
      "concept": [
        { "code": "119297000", "display": "Blood specimen" },
        { "code": "441652008", "display": "Formalin-fixed paraffin-embedded tissue specimen" },
        { "code": "3040001000004107", "display": "Paraffin embedded tissue block specimen" }
      ]
    } ]
  }
}
```

*Abridged.*

**Like a map, a value set is a file.** It is published in the IG package and can be loaded into the ROX with no
terminology server. The ROX can then check each code it adds against the list: a code not on the list is delivered,
not rejected, and flagged for the laboratory, as an unmatched code is. **Binding strength** says how strict to be:
*required* (only these codes), *extensible* (these, unless none fits), or *preferred* (a recommendation; the EU
specimen type binding is preferred).

**Value sets frame the other patterns.** A Concept Map translates *from* one value set *to* another (its
`sourceCanonical` and `targetCanonical`, as in Pattern 3); a Terminology Service fetches, expands and validates them
(`ITI-95`, `ITI-97`, `ITI-99`, Patterns 4 and 5); and HL7 v2 tables, such as Table 0487 specimen type, are value sets
too.

**Agreeing value sets is the cheapest way to reduce technical debt.** One national list of specimen types, with one code
for each, would make every region's lookup tables point at the same codes before any map or server is needed.

## Pattern 3: Concept Map

> **Problem:** one code becomes more than one, a match depends on something else in the message, or the map has to be
> shared, versioned and say how close each match is.
> **Solution:** the map as a published, versioned resource (in FHIR, a `ConceptMap`), exchanged as a file and applied
> wherever it is needed.

![Concept Map: standard codes to national codes, loaded as files](images/rie-terminology-conceptmap.svg)

A lookup table stops being enough when one code becomes more than one, when a match depends on something else in
the message, or when the map has to say how close each match is. That is what a FHIR
[ConceptMap](https://hl7.org/fhir/R4/conceptmap.html) is for. At this stage it is still just data: a file, held with
the ROX's other configuration, published through the NW Genomics IG, and applied by the ROX itself. No terminology
server is needed yet.

Once the message carries standard codes, a national dataset can be served from them. The MDS asks for the primary
sample as two picklists:

- **PS-011 Primary sample:** `PERIPHERAL BLOOD`, `CORDBLOOD`, `TUMOUR`, `BONEMARRROWASPIRATE` and others.
- **PS-012 Primary sample state:** `FRESH`, `FFPE`, `FROZEN` and others.

One SNOMED CT concept can answer both. `441652008` Formalin-fixed paraffin-embedded tissue specimen is PS-012 `FFPE`,
and, for a solid tumour test, PS-011 `TUMOUR`. That is beyond a lookup table: one source code, two target code
systems, and one of the targets depends on the test. It is what a ConceptMap is for:

```json
{
  "resourceType": "ConceptMap",
  "url": "https://fhir.nwgenomics.nhs.uk/ConceptMap/SpecimenTypeToMDS",
  "sourceCanonical": "https://fhir.nwgenomics.nhs.uk/ValueSet/specimen-type",
  "group": [
    {
      "source": "http://snomed.info/sct",
      "target": "https://fhir.nwgenomics.nhs.uk/CodeSystem/mds-primary-sample-state",
      "element": [ { "code": "441652008",
        "target": [ { "code": "FFPE", "equivalence": "equivalent" } ] } ]
    },
    {
      "source": "http://snomed.info/sct",
      "target": "https://fhir.nwgenomics.nhs.uk/CodeSystem/mds-primary-sample",
      "element": [ { "code": "441652008",
        "target": [ { "code": "TUMOUR", "equivalence": "equivalent",
          "dependsOn": [ { "property": "https://fhir.nwgenomics.nhs.uk/ConceptMap/property/test-type",
                           "value": "solid-tumour" } ] } ] } ]
    }
  ]
}
```

*Illustrative. The MDS doesn't publish its picklists as FHIR code systems, so the code system and property URIs are
placeholders, and the map hasn't been agreed.*

### Exchanging maps without a terminology server

A ConceptMap doesn't need a terminology server. It is a file that can be published, downloaded and loaded, so it is
also how maps are **exchanged** between organisations in the earlier patterns: a ConceptMap from someone else can be
loaded straight into the ROX's lookup tables. The NW Genomics IG publishes its maps this way, in
[Terminology: Concept Maps](https://nw-gmsa.github.io/en/artifacts.html) on its artifacts page:

| ConceptMap | From | To | Used for |
|---|---|---|---|
| [Genomic Clinical Indication to Genomic Test Code](https://nw-gmsa.github.io/en/ConceptMap-GenomicClinicalIndicationToGenomicTestCode.html) | Clinical indication (`M1`) | NHS England National Genomic Test Directory test code (`M1.5`) | Ordering |
| [Genomic Test Code to Digital Genomic Test Services](https://nw-gmsa.github.io/en/ConceptMap-GenomicTestCodeToDigitalGenomicTestServices.html), [Clinical Indication to Digital Genomic Test Services](https://nw-gmsa.github.io/en/ConceptMap-GenomicClinicalIndicationToDigitalGenomicTestServices.html) | Test Directory codes | NHS England Digital Genomic Test Services codes | Orders to GOMS |
| [GMS WGS Guide HPO Terms to SNOMED CT](https://nw-gmsa.github.io/en/ConceptMap-GMSWGSGuideHPOTermsToSCT.html) | HPO | SNOMED CT | Phenotype in WGS orders |
| [Sample Type (SNOMED) to iGene Specimen Type](https://nw-gmsa.github.io/en/ConceptMap-SampleTypeSCTtoIGENE.html), [Sample Body Site (SNOMED) to iGene Specimen Sub Type](https://nw-gmsa.github.io/en/ConceptMap-SampleBodySiteSCTtoISUBTYPE.html) | SNOMED CT | iGene local codes | Orders to the iGene LIMS: standard codes back to the local codes one receiver needs |
{:.grid}

None of these needs a server to be used. The HPO to SNOMED CT map was *built* with one (Genomics England Limited's,
Pattern 5), and is now exchanged as a file.

This is also where most of the network's **technical debt** in terminology sits. The test directory maps are built
regionally from NHS England's National Genomic Test Directory spreadsheets, and the MDS picklists aren't published as
code systems at all, so every region that needs them builds and maintains its own copy. If NHS England published the
test directory, the MDS picklists and their maps as FHIR CodeSystems and ConceptMaps, every region could load the same
files, and the regional copies could be retired.

A ConceptMap also records what a lookup table can't:

- **How close each match is** (`equivalence`): only an `equivalent` (or `equal`) match is used automatically. A
  `wider`, `narrower` or `inexact` match, or a missing `dependsOn` value, goes to a person to review.
- **Which release it was built against** (`version`, and the source and target versions), so a map can be rechecked
  when SNOMED CT, LOINC or the dataset changes.
- **No match** (`unmatched`), as distinct from a code nobody has looked at yet.

The laboratory's lookup tables from Pattern 1 can be published as ConceptMaps too, without changing how they are used.

## Pattern 4: Terminology Service

> **Problem:** every partner that needs the maps keeps its own copy, and the copies drift apart.
> **Solution:** the holder of the maps offers them through an API, so partners query and translate with one set.

![Terminology Service: the maps offered through an API](images/rie-terminology-service.svg)

Once the maps are ConceptMaps, each ROX node can offer them as a service, not just use them itself. It
becomes a Terminology Repository in the IHE
[Sharing Valuesets, Codes, and Maps (SVCM)](https://profiles.ihe.net/ITI/SVCM/index.html) profile, with FHIR
operations and API access to its maps:

| Transaction | FHIR | What a partner can do |
|---|---|---|
| Query Concept Map `ITI-100` | `GET [base]/ConceptMap?url=...` | Fetch the region's maps and their versions |
| Translate Code `ITI-101` | `ConceptMap/$translate` | Translate a code with the region's maps |
| Query Value Set `ITI-95` | `GET [base]/ValueSet?url=...` | Fetch the region's value sets, such as Specimen Type |
{:.grid}

A partner asks for a translation with Translate Code (`ITI-101`):

```
GET [base]/ConceptMap/$translate
    ?url=https://fhir.nwgenomics.nhs.uk/ConceptMap/SpecimenTypeToMDS
    &system=http://snomed.info/sct
    &code=441652008
    &targetsystem=https://fhir.nwgenomics.nhs.uk/CodeSystem/mds-primary-sample-state
```

```json
{
  "resourceType": "Parameters",
  "parameter": [
    { "name": "result", "valueBoolean": true },
    { "name": "match", "part": [
      { "name": "equivalence", "valueCode": "equivalent" },
      { "name": "concept", "valueCoding": {
          "system": "https://fhir.nwgenomics.nhs.uk/CodeSystem/mds-primary-sample-state", "code": "FFPE" } }
    ] }
  ]
}
```

This can be built into the ROX: the maps are already held there, and every node can serve the same ones, so a
Trust, a laboratory or another region uses the network's maps instead of keeping its own copy. The ROX keeps applying
the maps from its local copy, so a message never waits on an API call. Translate Code and Query Concept Map are
optional in SVCM, so the ROX needs the **Translate Option**.

The same API is already offered elsewhere. Genomics England Limited's terminology server answers `$translate` on its
SNOMED CT to HPO map (`ConceptMap/sct-to-hpo`), including in the reverse direction, which is how the IG's HPO map was
checked. A partner that can call one can call the other.

## Pattern 5: External Terminology Service

> **Problem:** the maps point at SNOMED CT, LOINC and UCUM, but nobody in the network holds those code systems or
> their releases.
> **Solution:** federate: the network's own Terminology Service (Pattern 4) sits alongside services run by the owners
> or national distributors of the code systems, and each adds what it holds.

![External Terminology Service: terminology federated across the ROX, NHS England and Genomics England Limited](images/rie-terminology-external.svg)

Pattern 5 doesn't replace Pattern 4; it puts it alongside others. Terminology becomes **federated**: no single server
holds everything, and each service adds what it is best placed to hold.

- **The ROX Terminology Service** keeps what only the region has: the maps from the laboratories' local codes, and
  the regional maps to the MDS and to iGene (Patterns 1 to 4).
- **NHS England** adds SNOMED CT UK and the national value sets and maps.
- **Genomics England Limited** adds HPO, LOINC and the SNOMED CT to HPO map.

Partners use whichever service holds what they need, through the same API (`ITI-101`, `ITI-99`). The ROX uses the
others too: to check that the codes in its maps exist, are active and are in the value set, and to search for the right
code when building a map. And the maps themselves still move between the services as files (Pattern 3), as the HPO to
SNOMED CT map built with Genomics England Limited's server already does.

| | NHS England Terminology Server | Genomics England Limited terminology server |
|---|---|---|
| **Holds** | SNOMED CT UK Edition and the national code systems and value sets | SNOMED CT UK, LOINC, HPO, NHS GMS clinical indications, ICD-O-3, and a SNOMED CT to HPO map |
| **Used here for** | The long-term national source: validating codes and national maps | Building and checking maps now, as for the HPO map in Pattern 3 |
| **Access** | National service, with a system login | Documented as a service for the Genomics England Research Environment |
{:.grid}

Federating is itself a way of reducing technical debt: the network doesn't have to hold and update its own copy of
each SNOMED CT and LOINC release, and NHS England and Genomics England Limited don't have to hold each region's local
maps. Links: [NHS England Terminology Server](https://digital.nhs.uk/services/terminology-server),
[Genomics England terminology server](https://re-docs.genomicsengland.co.uk/terminology_server/).

### Checking against the value set (`ITI-99`)

The standard code should come from the value set the profile asks for. For specimen type that is the NW Genomics
[Specimen Type](https://nw-gmsa.github.io/en/ValueSet-specimen-type.html) value set, based on the HL7 Europe
Laboratory Report [Specimen Types](https://build.fhir.org/ig/hl7-eu/laboratory/ValueSet-lab-specimenType-eu-lab.html),
with a few codes added that the EU list doesn't have, FFPE among them
([Which standard code?](#which-standard-code-ffpe-in-the-eu-uk-core-and-nhs-sources)).
Checking a code against it is Validate Code (`ITI-99`):

```
GET [base]/ValueSet/$validate-code
    ?url=https://fhir.nwgenomics.nhs.uk/ValueSet/specimen-type
    &system=http://snomed.info/sct
    &code=441652008
```

This is done when a row is added to a table or a map, and again on each SNOMED CT release, not on every message.

### Other uses

- **Expand Value Set (`ITI-97`)** and **Lookup Code (`ITI-98`)**: search for the right target code, and get its name,
  when a laboratory builds or reviews a map.
- **National maps:** where NHS England publishes a map, use it from the national server (or load it as a file,
  Pattern 3) instead of building a regional one.
- **Codes the network doesn't own:** SNOMED CT UK releases, LOINC, HPO and the National Genomic Test Directory.

External servers are used for building and checking maps, not for each message. The
[Terminology use case](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/Terminology.md#terminology-servers) compares the two servers, including what each holds
and that the Genomics England server is documented as a research service.

## Pattern 6: AI-Assisted Mapping

> **Problem:** a laboratory has thousands of local codes to map, described in its own abbreviations, and mapping each
> by hand takes more expert time than anyone has.
> **Solution:** let AI propose the maps, check every proposed code against an External Terminology Service, and have the
> laboratory accept, correct or reject each one. Only signed-off maps are used.

![AI-Assisted Mapping: proposals checked and signed off before use](images/rie-terminology-ai.svg)

Patterns 1 to 5 say how codes are **chosen and used**; this pattern is about how the maps are **made**. The hard part of Pattern 1 is
rarely the table, it's filling it: a LIMS test list can run to thousands of codes, with descriptions such as `CREA`,
`TCC` or `FBC-PLT`. AI tools, including large language models (LLMs), are good at the slow parts: expanding
abbreviations, recognising what was measured and in what specimen, and suggesting candidate SNOMED CT or LOINC codes.

NHS England tested this in its SNOMED CT PaLM Mapping Project. The
[SNOMED CT PaLM Mapping Best Practice](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard/implementation/mapping-local-lab-test-result-codes-to-snomed-palm/snomed-ct-palm-mapping-best-practice) (April 2025) sets the boundaries for this pattern:

- **Useful for preparing the source terms.** LLMs were found useful to cleanse laboratories' source data: expanding
  acronyms and pulling out the component, property and specimen so that a mapping tool could match them
  ([Pre-processing source and target terminology](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard/implementation/mapping-local-lab-test-result-codes-to-snomed-palm/snomed-ct-palm-mapping-best-practice/pre-processing-source-and-target-terminology)).
- **Not trusted to choose the target.** Asked to map local codes to SNOMED CT PaLM directly, LLMs were unreliable and
  often invented ("hallucinated") target codes, even when told not to ([Mapping software](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard/implementation/mapping-local-lab-test-result-codes-to-snomed-palm/snomed-ct-palm-mapping-best-practice/mapping-software)).
  Mapping should be as deterministic as possible, with LLMs second tier
  ([Mapping overview](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard/implementation/mapping-local-lab-test-result-codes-to-snomed-palm/snomed-ct-palm-mapping-best-practice/mapping-overview)).

The project's [Options Paper](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/reference/NHSEnglandPathology/SNOMED%20CT%20PaLM%20Mapping%20Project%20-%20Options%20Paper.pdf) (2025) compared the tools a laboratory or network could use:

| Option | What NHS England found |
|---|---|
| Free tools: CSIRO's Snapper and SNOMED International's [Snap2SNOMED](https://docs.snomed.org/snomed-ct-user-guides/snap2snomed-user-guide) (cost covered by NHS England) | Both share one back end, and its automatic mapping was **unsatisfactory**. Snapper's usability was poor; Snap2SNOMED's was much better, with good workflow, so it suits **reviewing and governing** maps made by other methods |
| A commercial mapping tool | Good automatic mapping and usability; in testing one met all but one of the key requirements. Licence costs multiply across laboratories |
| A bespoke NHS England tool | Would meet every requirement, but cost far more to build and maintain than licensing or adapting a tool |
| LLMs | Useful for cleaning source data and handling acronyms; **prone to hallucination**, probabilistic rather than deterministic, so less suitable for the mapping itself |
{:.grid}

One of its recommended options combines them, in steps: **LLMs to clean the source data, NHS England's algorithms
and a database to create the maps, and Snap2SNOMED for the laboratories' clinical review and governance**, run as a
central service across all 27 pathology networks. Once assured, the map tables would be applied by middleware, and
maintained by laboratories in Snap2SNOMED or Snapper. That is this pattern, done once nationally rather than by each
laboratory (see [Reducing technical debt](#reducing-technical-debt-where-national-bodies-help)).

So the pattern has three rules:

1. **AI proposes, the laboratory decides.** Every map is reviewed and signed off by the laboratory, as in Pattern 1.
   The AI's confidence is a hint for the reviewer, not a reason to skip review.
2. **Every proposed code is validated.** An invented code is caught mechanically, before a person sees it: Validate
   Code (`ITI-99`) on an External Terminology Service (Pattern 5) checks that the code exists, is active and is in the
   value set.
3. **No AI on the live channel.** The output is a Concept Map (Pattern 3), versioned and published like any other.
   Messages are translated by the Lookup Table or Terminology Service from that map, deterministically, so the same code
   always gets the same answer and every answer can be traced to a signed-off row.

This is where AI reduces technical debt fastest: the backlog of unmapped local codes. It doesn't change what is on the
wire.

## Adding the patterns to existing HL7 v2 interfaces

None of these patterns needs a new interface. Most diagnostic messages today are HL7 v2 (`ORU_R01` results,
`OML_O21` and `ORM_O01` orders) running through an integration engine, and the patterns are an **add-on** to those
interfaces: the sender and the receiver don't change, and nor does the message type.

![Adding standard codes to an existing HL7 v2 interface](images/rie-terminology-v2-addon.svg)

**HL7 v2 already has room for a second code.** The coded fields that matter here are `CWE` (or `CE` before v2.5):
the specimen type (`SPM-4`), the test ordered (`OBR-4`), the result (`OBX-3`) and the unit (`OBX-6`). Each has an
identifier, text and coding system, and then an **alternate** identifier, text and coding system (components 4 to 6).
Adding the standard code means filling the alternate triplet, which most senders leave empty. A
[Content Enricher](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DataEnricher.html) in the engine
adds it, from a Lookup Table (Pattern 1) or a Concept Map loaded into the engine (Pattern 3):

```
Before:  SPM|1|...||FFPET^FFPE tissue^690S0|...
After:   SPM|1|...||FFPET^FFPE tissue^690S0^441652008^Formalin-fixed paraffin-embedded tissue specimen^SNM3|...

Before:  OBX|1|NM|TCC^Tumour cell content^690S0||40|PCT^percent^690S0|||||F
After:   OBX|1|NM|TCC^Tumour cell content^690S0^371510003^Proportion of specimen involved by tumour^SNM3||40|PCT^percent^690S0^%^percent^UCUM|||||F
```

*Illustrative local codes. Here `TCC` is the tumour cell content of the whole section (MDS PS-015), which maps to
SNOMED CT `371510003` (marked TBC in the MDS); for the marked area (PS-026) there is no standard code yet, so `OBX-3`
would be left as it was ([The code](#the-code)). The coding system name is the one agreed for the interface: the ROX
uses `SNM3` for SNOMED CT; HL7 Table 0396 gives `SCT`.*

**Which code goes first is set for each receiver.** An existing receiver reads components 1 to 3, as it always has, so
for it the local code stays first and the standard code is the alternate (as above): nothing it relies on has moved.
A receiver that wants the standard code (a national service, a FHIR consumer, another region) can have it first and
the local code as the alternate, which is how Pattern 1 shows `SPM-4`. Either way both codes travel: **add, never
replace**. (HL7 v2.7 added a second alternate, components 10 to 12 of `CWE`, if a third code is ever needed.)

**When there's no match, the message still goes.** An unmatched code leaves the alternate empty, the message is
delivered as it would have been, and the code is listed for the laboratory to map. Terminology never stops a result
reaching a clinician.

**The later patterns fit the same interface.**

| Pattern | On an existing HL7 v2 interface |
|---|---|
| 1. Lookup Table | A table in the engine, used by the enricher on the live channel |
| 2. Value Set | A list in the engine: each code added is checked, and a code not on the list is flagged, not rejected |
| 3. Concept Map | The same, with the table loaded from a ConceptMap file; for one code to two fields (the MDS), the enricher fills both |
| 4. Terminology Service | The enricher calls Translate Code (`ITI-101`) instead of reading a local table, with a cache so the live channel doesn't wait on the service |
| 5. External Terminology Service | Not on the live channel: used to build and check the maps the enricher reads |
{:.grid}

**Start with one interface and one field.** The specimen type on the results interface from one laboratory is
enough to prove it. Each further field or interface is one more table, not a new project, and the existing interfaces
carry on as before while it happens. When an interface later moves to FHIR, the same maps produce the second `coding`
in the `CodeableConcept`, as Pattern 1 shows.

## Use cases

### NPEx: pathology referrals between laboratories (Lookup Table)

NPEx, the National Pathology Exchange (now [Labgnostic](https://x-labsystems.com/products/labgnostic/)), carries
pathology referrals and results between laboratories. A laboratory sends work it can't do to another laboratory, and
the results come back to it. Each laboratory keeps its own test codes.

**Pattern used:** [Lookup Table](#pattern-1-lookup-table), local to local. As we understand it:

1. The requesting laboratory sends a referral with its own local test codes.
2. NPEx looks up each code in a table for that pair of laboratories, and replaces it with the performing laboratory's
   local code.
3. The performing laboratory receives the referral in its own codes; the results come back the same way, in reverse.

Neither laboratory has to change its codes, which is why it works. The tables are made when an NHS Trust or laboratory
onboards to NPEx: very likely its local codes against each laboratory it sends work to.

![NPEx: local to local, or local to standard](images/rie-terminology-npex.svg)

**Consequences.** Local to local is the Lookup Table without the standard in the middle:

| | Local to local (NPEx) | Local to standard (Pattern 1 as described here) |
|---|---|---|
| **Maps needed** | One for each pair of laboratories that work together | One for each laboratory |
| **A new member** | Maps against everyone it works with | Maps its own codes once |
| **Reuse** | The maps serve that pairing, inside that network | The same standard codes serve NPEx, the ROX, the GP record and the Single Patient Record |
{:.grid}

The tables work, and NPEx has run on them for years. But they are technical debt: made at onboarding, held inside one
product, and not reusable. A Trust that onboards to NPEx and also sends results to the Single Patient Record, or work
through the ROX, maps the same codes again for each.

**Next step: SNOMED CT PaLM.** NHS England's
[SNOMED CT PaLM Mapping Best Practice](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard/implementation/mapping-local-lab-test-result-codes-to-snomed-palm/snomed-ct-palm-mapping-best-practice)
(April 2025) moves the same job to local to standard. Laboratories map their local codes to SNOMED CT PaLM, and
middleware applies the maps when results are shared, so the codes don't have to come from the LIMS. Its [appendix](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard/implementation/mapping-local-lab-test-result-codes-to-snomed-palm/snomed-ct-palm-mapping-best-practice/appendix)
("Ontology and semantic translation architecture") describes the middleware: it calls a terminology server's `ConceptMap/$translate` to add the SNOMED CT code to each
message, and holds each laboratory's maps centrally as FHIR ConceptMaps, with access control so that a laboratory can
only change its own. In this chapter's terms that is a [Concept Map](#pattern-3-concept-map) served by a
[Terminology Service](#pattern-4-terminology-service), run nationally ([Pattern 5](#pattern-5-external-terminology-service)).

The ROX fits either way: a Lookup Table in the ROX can be loaded from the same ConceptMaps the national service holds.
What matters is that each laboratory maps its local codes **to the standard once**, and that the maps are published so
every network (NPEx, the ROX, GP and Single Patient Record delivery) can use them. The tables a Trust makes when it
onboards to NPEx are a natural place to start.

### GM Pathology: mapping local codes with Snoflake (AI-Assisted Mapping)

Greater Manchester Pathology used Snoflake, an AI tool, to translate its laboratories' local codes to SNOMED CT.

**Pattern used:** [AI-Assisted Mapping](#pattern-6-ai-assisted-mapping), to build the maps that a
[Lookup Table](#pattern-1-lookup-table) or [Concept Map](#pattern-3-concept-map) then applies.

*To be completed with GM Pathology: which code lists were mapped (tests, specimens, units), how proposals were
reviewed and signed off, how many were accepted as proposed, how invented or retired codes were caught, and where the
resulting maps are held and used.*

**What it shows.** AI can clear a mapping backlog that would take a laboratory years by hand. Whether the result can be
reused depends on the last steps: if the signed-off maps are published as ConceptMaps (Pattern 3), the same work serves
NPEx, the ROX, GP and Single Patient Record delivery, and other laboratories using the same LIMS codes can start from
it, which is the reuse NHS England's PaLM guidance recommends (using other laboratories' curated maps,
[Algorithmic mapping](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard/implementation/mapping-local-lab-test-result-codes-to-snomed-palm/snomed-ct-palm-mapping-best-practice/algorithmic-mapping)).

## Iterating: from Lookup Table to federated terminology

Each step builds on the one before, and none needs the senders to change:

| Step | Pattern | What it adds | In the ROX |
|---|---|---|---|
| 0 | Carry the code as sent | The code and whose code it is | The message itself: the baseline every step improves on |
| 1 | Lookup Table | A standard code and a UCUM unit next to the local ones | The ROX's Message Translator, signed off by the laboratory |
| 2 | Value Set | The list of codes each field may carry; codes checked against it | Published through the IG, loaded into the ROX |
| 3 | Concept Map | One to many, dependent and graded matches; versions; exchanged as files | Data held in the ROX, published through the IG, applied by the ROX |
| 4 | Terminology Service | API access to the maps and value sets: `ITI-95`, `ITI-100`, `ITI-101` | Each ROX node, as an SVCM Terminology Repository |
| 5 | External Terminology Service | Federation: the ROX alongside NHS England and Genomics England Limited; validating and searching codes (`ITI-99`, `ITI-97`, `ITI-98`); national maps | NHS England or Genomics England, with the ROX as a Terminology Consumer |
{:.grid}

AI-Assisted Mapping (Pattern 6) isn't a step of its own: it helps fill the maps at any step, and needs Pattern 5 to
validate what it proposes. Steps 1 to 4 can be built in the ROX. Step 5 depends on servers outside the network, used for building and
checking maps rather than on each message.

## Reducing technical debt: where national bodies help

Each pattern is also a point where work done once, nationally, saves every region doing it again:

| Pattern | What the region does today | How NHS England or Genomics England Limited could help |
|---|---|---|
| 1. Lookup Table | Each laboratory maps its own local codes; pathology laboratories also map local to local when onboarding to NPEx | Local codes are local, but **NHS England's** PaLM programme can make the target the same everywhere: laboratories map to SNOMED CT PaLM once, and NPEx onboarding maps are reused rather than repeated |
| 2. Value Set | Each region chooses its own codes for the same specimen | **NHS England** (with UK Core) publishing short, enumerated national value sets for each coded field, such as specimen type |
| 3. Concept Map | NW Genomics builds and maintains the test directory and MDS maps itself | **NHS England** publishing the National Genomic Test Directory, the MDS picklists and their maps as FHIR CodeSystems and ConceptMaps, so every region loads the same files |
| 4. Terminology Service | The ROX would serve the region's own maps | Regions sharing one set of maps through their ROX nodes, instead of one copy each |
| 5. External Terminology Service | Maps are checked against SNOMED CT, LOINC and HPO case by case | **NHS England** and **Genomics England Limited** providing the releases, value set validation and national maps as services the network can rely on for direct care |
| 6. AI-Assisted Mapping | Each laboratory works through its own backlog of unmapped codes | **NHS England's** Options Paper proposes a central service: LLM clean-up, NHS England algorithms and Snap2SNOMED review, across all 27 pathology networks |
{:.grid}

## Who owns what: central, regional and local

![Who owns the translation: two laboratories' labels for the same tissue become one SNOMED CT code through a lookup table; the centre owns the standard, the region the shared implementation, and the laboratory its local codes and the sign-off of its own maps](images/terminology_ownership.svg)

The logical owner of terminology in the NHS is the centre, but the implementation problems are local: which codes a
LIMS sends, what its integration engine can do, and who is available to look after it. Neither level can own all of it:

- **Leave it all to the centre**, and the design is made a long way from the interfaces it has to work on. A table of
  tens of specimen types can grow into a terminology programme before the first message is translated.
- **Leave it all to Trusts and laboratories**, and each one solves the same problem separately, often by buying a
  product that solves it for one connection at a time.

So ownership is split, with each level owning what it is best placed to know:

| Level | Owns | Doesn't need to decide |
|---|---|---|
| **Central** (NHS England, and Genomics England Limited for what it holds) | The standard: which code systems to map to, FHIR ConceptMap as the way maps are published and exchanged, supplier conformance to it, and the national code systems and maps every region needs | How a Trust or laboratory applies a map |
| **Regional** (a pathology network or Genomic Medicine Service Alliance, through the ROX) | The shared implementation: the translator, the regional maps, and support for laboratories with small teams | What a laboratory's local codes mean |
| **Local** (the laboratory or Trust) | Its local codes, its map to the standard, and the sign-off of that map | How national datasets are coded |
{:.grid}

The regional level is the one most easily missed. It is close enough to know the laboratories and their systems, and
large enough to solve a problem once for all of them.

**The centre specifies the map, not the machinery.** If a map can be published and loaded as a ConceptMap, it doesn't
matter to anyone else whether a lookup table, a terminology server or a commercial product applies it. That is also
what makes conformance worth owning nationally: a supplier's product can still be used, but the maps made in it belong
to the NHS and can be moved to the next connection, or the next product.

A central service can still do some of the work, such as proposing maps (Pattern 6). The split is about who decides: the
laboratory still signs off its own maps.

## Lessons

- **Two jobs, two tools.** Local to standard is small and local: a lookup table in the Message Translator. Standard to
  national is shared and versioned: a ConceptMap.
- **Do it once, nationally, where you can.** Maps every region needs are technical debt when each region keeps its
  own; published ConceptMaps and national terminology servers retire the copies.
- **Split the ownership.** The centre owns the standard and its conformance, the region the shared implementation, and
  the laboratory its local codes and their sign-off.
- **AI proposes, the laboratory decides.** AI can make the maps faster; it doesn't translate messages, and every code
  it proposes is validated and signed off.
- **Build up in steps.** Lookup Table, then Value Set, then Concept Map, then Terminology Service, then External
  Terminology Service.
  Each step works without the next.
- **Map once, to a standard.** Each sender maps its own codes to SNOMED CT, LOINC and UCUM once; national and receiver
  codes are derived from the standard codes, not from each sender's local ones.
- **Add, never replace.** The local code, value and unit always travel on.
- **No standard code is an answer.** Record it as unmatched, and keep the local code.
- **Never convert a value from its unit alone.** Code the unit; leave the value as sent.
- **The laboratory signs off its own maps.** Software can suggest a match, but not approve one.

## Worked examples

Notebooks that work through this chapter's ideas, shown with their saved outputs:

- [Notebook 13: SNOMED CT in the EPR, HPO on the order form](notebooks/13-snomed-to-hpo-genomic-clinical-indication.ipynb)
- [Notebook 14: Refreshing the National Genomic Test Directory CodeSystems](notebooks/14-national-genomic-test-directory-codesystems.ipynb)

## Further reading

- [Terminology use case](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/Terminology.md): the maps, rules, terminology servers and the BCR-ABL worked example
- NHS England [Mapping local lab test result codes to SNOMED CT PaLM](https://digital.nhs.uk/services/pathology-standards-and-implementation/mapping-legacy-specific-request-and-result-codes-to-snomed-ct), and its [SNOMED CT PaLM Mapping Best Practice](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard/implementation/mapping-local-lab-test-result-codes-to-snomed-palm/snomed-ct-palm-mapping-best-practice), April 2025: the [appendix](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard/implementation/mapping-local-lab-test-result-codes-to-snomed-palm/snomed-ct-palm-mapping-best-practice/appendix) for the middleware and terminology server design; [Pre-processing](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard/implementation/mapping-local-lab-test-result-codes-to-snomed-palm/snomed-ct-palm-mapping-best-practice/pre-processing-source-and-target-terminology) and [Mapping software](https://digital.nhs.uk/data-and-information/information-standards/governance/latest-activity/standards-and-collections/dapb4101-pathology-and-laboratory-medicine-reporting-information-standard/implementation/mapping-local-lab-test-result-codes-to-snomed-palm/snomed-ct-palm-mapping-best-practice/mapping-software) on LLMs and mapping tools ([PDF copy](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/reference/NHSEnglandPathology/PaLM%20Mapping%20Project%20-%20Best%20Practice.pdf))
- NHS England [SNOMED CT PaLM Mapping Project Options Paper](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/reference/NHSEnglandPathology/SNOMED%20CT%20PaLM%20Mapping%20Project%20-%20Options%20Paper.pdf), 2025: mapping tools, LLMs and the options for a central mapping service (available from NHS England on request; copy in this repository)
- [Primary Sample](https://nw-gmsa.github.io/en/StructureDefinition-PrimarySample.html) and its MDS mappings
- Enterprise Integration Patterns: [Message Translator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageTranslator.html) and [Content Enricher](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DataEnricher.html); [Chapter 7: Message Translator](07-ImplementationPatterns.md#2-message-translator-any-format-in-the-regional-standard-out)
- IHE [SVCM](https://profiles.ihe.net/ITI/SVCM/index.html), HL7 FHIR [ConceptMap/$translate](https://hl7.org/fhir/R4/conceptmap-operation-translate.html)
- [UCUM](https://ucum.org/) and the HL7 Europe Laboratory Report [Specimen Types](https://build.fhir.org/ig/hl7-eu/laboratory/ValueSet-lab-specimenType-eu-lab.html)
- [Chapter 8: Core Data Model](08-CoreDataModel.md): the coded fields in each wagon
