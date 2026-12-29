# Which Station Takes Which Train: Directory Services and Routing

<div class="alert alert-danger" role="alert">
Draft chapter. The routing rules described here are being worked out and are subject to change.
</div>

Not every station could take every train. The Railway Clearing House
published a handbook of stations: every station, junction and siding, with
the traffic each one could accept. Before a load was sent, a clerk could check
that the station at the other end could take it. A signal box then set the
points, so each train reached the right platform without the driver having to
choose.

Diagnostic networks need both: a **directory** that says which lab accepts
which test, and **routing** that uses it to send each order to the right
place automatically.

![Which station takes which train](images/directory_services_routing.svg)

*Two hospitals order the same test. The hub looks up the test code and where each order came from, and sets the route: one to Liverpool, one to Manchester. The test assignments are examples.*

> **Railway analogy:** [Chapter 1: Which station takes which train](01-DiagnosticRailNetwork.md#which-station-takes-which-train)

## Why a directory is needed

Each Genomic Laboratory Hub (GLH), and each laboratory system (LIMS) within
it, only accepts certain tests:

- **Tests are concentrated.** Some tests for the whole North of England are run
  in Manchester, others in Leeds.
- **Within a region, the lab system depends on the test.** In the North West,
  most genomic orders go to iGene in Manchester, but some, such as
  pharmacogenomics, go to StarLIMS in Liverpool.
- **It can depend on where the order came from.** Some test codes are only
  sent to StarLIMS for one area (Cheshire and Mersey), and to iGene for the rest
  of the region.
- **It changes.** Tests move between labs as services are reorganised, and a
  lab may be unable to take work for a while.

The National Genomic Test Directory tells us which tests exist and who is
eligible for them. It doesn't tell the network which lab system, today, will
accept a given test from a given hospital. That is what a directory service
adds.

## What the directory records

For each lab and each lab system, the directory records:

| Question | Example | FHIR resource |
|---|---|---|
| Who is it? | NW Genomics, Liverpool laboratory | `Organization` (ODS code) |
| Where is it? | The laboratory site | `Location` |
| Which tests does it accept? | National Genomic Test Directory codes | `HealthcareService` |
| For which areas? | Cheshire and Mersey, or the whole North West | `OrganizationAffiliation`, coverage |
| How do we reach it? | HL7 v2 via the hub, FHIR Messaging | `Endpoint` |

None of this needs inventing. FHIR already defines these resources, and
[IHE Mobile Care Services Discovery (mCSD)](https://profiles.ihe.net/ITI/mCSD/volume-1.html)
defines how to publish and look them up. NHS organisation codes already come
from a national directory, the Organisation Data Service (ODS).

Today, routing rules are often held as spreadsheets or code inside the
integration engine. The first step is simply to turn that list into
`HealthcareService` resources, so the same rules can be read by people and
used by the router.

## Routing: the signal box

The Regional Integration Engine already routes every order and report through
a [Content-Based Router](06-ImplementationPatterns.md#3-content-based-router-one-inbound-channel-many-destinations).
A directory gives that router its rules. For an order arriving at the North
West hub, the proposed logic, roughly following mCSD, is:

```mermaid
sequenceDiagram
    participant Router as Hub router
    participant ODS as NHS England organisation directory
    participant Dir as Regional directory
    participant StarLIMS
    participant iGene

    Router ->> ODS: Is the requesting organisation in the area?<br/>(OrganizationAffiliation)
    alt yes
        Router ->> Dir: Is this test code provided by StarLIMS?<br/>(HealthcareService)
        alt yes
            Router ->> StarLIMS: Send order
        else no
            Router ->> iGene: Send order
        end
    else no
        Router ->> iGene: Send order
    end
```

The hospital doesn't need to know which lab runs which test this month. It
sends the order to the hub, and the hub sets the route.

## When the route changes

A directory makes change cheaper:

- **A test moves to another lab.** The directory entry is updated once, and new
  orders follow the new route without any hospital changing its systems.
- **A lab can't take work for a while.** The entry is suspended, and orders are
  diverted. Combined with [event notifications](09-EventNotifications.md), the
  requesting hospital can be told that its order has been diverted, rather
  than finding out by phone.
- **A new hospital or lab joins.** It is added to the directory, and the
  existing routes don't change.
- **The change is in another region.** Each region's hub publishes its own
  entries, and the hubs pass them on to each other by
  [gossip](06-ImplementationPatterns.md#14-gossip-every-engine-learns-every-route),
  so a change in NE&Y, or in North Thames through NHS England's directory,
  reaches the North West within minutes, with no central register.

> **Railway analogy:** [Chapter 1: Station announcements](01-DiagnosticRailNetwork.md#station-announcements) (cancellations and diversions)

## Open questions

1. Who maintains the regional directory, and how are changes to test routing
   agreed and recorded?
2. Should the directory be shared across regions, so that a hub in one region
   can route to a lab in another without a bilateral agreement? Gossip
   ([pattern 17](06-ImplementationPatterns.md#14-gossip-every-engine-learns-every-route))
   now shares each region's `Endpoint`s between the RIEs; routing from them is
   not yet proposed.
3. Could a national directory of genomic services (which GLH offers which test)
   be published alongside the National Genomic Test Directory?

## Further reading

- [Test Directory and routing notes](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md): the current routing rules and the mCSD proposal
- [Test Directory, Annex A](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory-AnnexA-EndpointGossip.md): sharing `Endpoint`s between RIEs by gossip
- [Chapter 6: the Content-Based Router](06-ImplementationPatterns.md#3-content-based-router-one-inbound-channel-many-destinations)
- [IHE Mobile Care Services Discovery (mCSD)](https://profiles.ihe.net/ITI/mCSD/volume-1.html)
