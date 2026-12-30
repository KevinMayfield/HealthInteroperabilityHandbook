# Directory Services and Routing: Which Station Takes Which Train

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
a [Content-Based Router](09-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations).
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

## Routing patterns

The directory says where each destination is. These integration patterns do the routing in the Regional
Integration Engine. They are numbered as in the
[pattern list in Chapter 6](06-ImplementationPatterns.md#how-it-works-fourteen-proven-patterns).

### 3. Content-Based Router: one inbound channel, many destinations

The [Content-Based Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/ContentBasedRouter.html)
decides where each order or report goes by looking at what the message says. The NW RIE routes on the
event (an order, report, document or order status update), the receiving facility (`MSH-6`), the test
code (`OBR-4`) and the requesting organisation (`ORC-21`) and its ICB.

![Content-Based Router](images/rie-router.svg)

A FHIR or HL7 v2 message can be routed to the right LIMS (for example the Primary LIMS for variant testing,
or a Secondary LIMS for pharmacogenomics), or to the right NHS Trust TIE or EPR. Adding a new Trust or
laboratory means adding a routing rule. Existing interfaces do not change.

The rules are held as data where possible. Each destination is a FHIR `Endpoint`, and the tests it takes
are a `ValueSet` (for example, StarLIMS takes the tests in `StarLIMSOrders` for requesters in one ICB).
The router is generated from these resources, so people can read the same rules the router uses. See
[Chapter 9: directory services and routing](09-DirectoryServicesAndRouting.md).

**One report, several recipients: the Recipient List.** A report often goes to more than one place: the
NHS Trust that ordered it, and also, when the content calls for it, a partner GLH, the haemato-oncology
service, NHS England or the original order placer of a reflex order. The RIE works out that list for each
message from its content. In Enterprise Integration Patterns terms this is a
[Recipient List](https://www.enterpriseintegrationpatterns.com/patterns/messaging/RecipientList.html). A
[Message Filter](#13-message-filter-only-what-each-recipient-should-receive) then decides whether each
recipient should receive it, such as a shared care record that takes only cancer reports.

**Not yet a Dynamic Router.** In a
[Dynamic Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DynamicRouter.html) each
recipient tells the router which messages it wants, over a control channel, and the router's rules change
as recipients come and go. The RIE's rules are changed by the integration team instead. FHIR Subscription
would add the Dynamic Router: a system registers a `Subscription` (for example, order status updates for
its own ODS code), and that registration is its routing rule. See
[Publish-Subscribe Channel](08-EventNotifications.md#11-publish-subscribe-channel-every-subscriber-gets-the-event).

> **Railway analogy:** [Chapter 1: Which station takes which train](01-DiagnosticRailNetwork.md#which-station-takes-which-train)

### 7. Message Dispatcher: one message, many systems

A [Message Dispatcher](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageDispatcher.html)
consumes messages from one channel and hands each to the performer that processes it. It is the
simplest way to join separate systems, and every Trust integration engine (TIE) already works this way.

![Message Dispatcher](images/rie-dispatcher.svg)

For example, a TIE takes a laboratory report (`ORU_R01`) and files it in two systems: the EPR, which
records the structured result, and the electronic document management system (EDMS), which keeps the
report as a document. The EPR and the EDMS are each systems in their own right, from different
suppliers, and each works without the other. The TIE's dispatcher hands the report to an EPR performer
and an EDMS performer, so the report appears in both.

Strictly, a dispatcher gives each message to one performer. Because the same report goes to both, the
TIE pairs the dispatcher with a
[Recipient List](https://www.enterpriseintegrationpatterns.com/patterns/messaging/RecipientList.html).

Joined this way, the EPR, the EDMS and the TIE form a small
[system of systems](06-ImplementationPatterns.md#8-system-of-systems-systems-built-from-systems). The RIE builds on the same idea.
A [Publish-Subscribe Channel](08-EventNotifications.md#11-publish-subscribe-channel-every-subscriber-gets-the-event), such as
FHIR Subscription, can enhance it: recipients subscribe to what they need, rather than being listed in
the dispatcher.

The North West RIE uses the same pattern at regional scale. NHS Trusts send laboratory orders
(`OML_O21`) through their TIEs to one inbound channel on the RIE. The Order Message Dispatcher hands each
order to a FHIR performer, which files it in the FHIR Repository, and to a LIMS performer, which places it
in the laboratory LIMS.

![Message Dispatcher: the NW RIE filing a Trust order in the FHIR Repository and the LIMS](images/rie-dispatcher-nw.svg)

Reports flow back the same way. The laboratory LIMS sends each report (`ORU_R01`) to one inbound channel
on the RIE. The Report Message Dispatcher hands it to three performers: one returns it to the requesting
NHS Trust's TIE, which files it in the EPR and the EDMS; one files it in the FHIR Repository; and one
publishes it as a document to the regional shared care records.

![Message Dispatcher: the NW RIE filing a LIMS report with the Trust, the FHIR Repository and the shared care records](images/rie-dispatcher-nw-report.svg)

### 13. Message Filter: only what each recipient should receive

A [Message Filter](https://www.enterpriseintegrationpatterns.com/patterns/messaging/Filter.html) passes on only the messages a recipient should receive, and drops the rest.
It doesn't change the messages it passes.

In diagnostics, a filter is often an information governance or clinical safety decision, not just a
question of what a system can accept. For example, NW Genomics shares only cancer reports with the
Greater Manchester Care Record (GMCR). This stops clinicians from inadvertently revealing a genomic
condition to a patient prematurely, before the clinician who ordered the test has discussed the result
with them.

![Message Filter: only cancer reports for patients in the GMCR catchment](images/rie-filter.svg)

The GMCR feed uses two filters. The patient must be in the GMCR catchment (a Greater Manchester
postcode, or a GP practice registered with GMCR), and the report must carry a cancer test code. See
[Regional Shared Care Records](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/RegionalSharedCareRecords.md).

With NHS England services, filters are often used to elaborate a smaller use case before general
adoption:

- **[Single Patient Record (UGR)](06-ImplementationPatterns.md#single-patient-record-ugr):** only the report types the UGR takes,
  ctDNA reports at first.
- **[NHS England Pathology API](06-ImplementationPatterns.md#nhs-england-pathology-api):** only discrete results, for tests
  requested by general practice.

Widening the use case then means changing the filter, not the interface.

A filter applied on an API is often used to implement role-based access restrictions. For example, it
stops administrative staff from accessing clinical records: the same query returns the clinical
resources to a clinician and leaves them out for an administrator, based on the role in the caller's
access token. See [Chapter 16: access control and authorisation](16-SecurityConsiderations.md#access-control-and-authorisation).

Because filter rules decide who sees a patient's results, they should be agreed with the clinical
safety and information governance leads, and changed with the same care.

### 9. Messaging Bridge: joining two integration engines

The Messaging Bridge is how one [system of systems](06-ImplementationPatterns.md#8-system-of-systems-systems-built-from-systems) joins another. The link between two RIEs is a
[Messaging Bridge](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessagingBridge.html):
it connects two separate messaging systems, each with its own channels and routing, so that a
message on one carries on as a message on the other. Neither engine sees inside the other. Each
treats the other region as one more destination in its routing rules, and hands it the message in
the canonical model.

![Messaging Bridge: the NW and NE&Y RIEs](images/rie-bridge.svg)

Inside each region, the links to NHS Trusts and to the GLH LIMS are HL7 v2. Each RIE has a
[Message Translator](06-ImplementationPatterns.md#2-message-translator-any-format-in-the-regional-standard-out) that converts
HL7 v2 to and from FHIR, so only the bridge itself carries FHIR. We chose FHIR for the bridge because
its data model is wider than HL7 v2's, leaving room to grow. At present, though, only data items
modelled in both HL7 v2 and FHIR are used, so a message converted from HL7 v2, sent over the bridge
and converted back loses nothing.

The first bridge joins the NW Genomics RIE and the NE&Y RIE at Leeds GLH (see the
[Trans-Pennine example](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#trans-pennine-example-messaging-bridge)). Each engine has a channel
to the bridge and a channel from it, one for each direction:

- **What crosses it.** Orders and sub-orders (`LAB-1`, `LAB-35`) from either region for a laboratory
  in the other, the results and reports for them (`LAB-3`, `LAB-36`), order status updates, and Leeds
  GLH's decentralised whole genome sequencing (dWGS) manifests, converted to orders on the NE&Y side.
- **How.** FHIR Messages (`$process-message`) over a secure, authenticated HTTPS connection between
  the two sites. HL7 v2 over HTTPS is kept, enabled, as an
  alternative.
- **Routing.** Each engine's Content-Based Router knows which GLHs are reached over the bridge. An order or
  report for one of them goes over the bridge as the FHIR Message itself. An update on the other
  GLH's own order goes as an order status update (`O51`), not as a new order.
- **Arrival.** On the far side the message enters the other engine like any message from its own
  region: it is stored, routed and delivered by that engine's own rules. A report addressed to "the
  EPR" at the other GLH is sent to the NHS Trust named in the report (its hospital spell `PV1-19`,
  parent order `ORC-8` or location `PV1-3`).

The bridge doesn't translate formats or change the payload; translation happens at the edges, in each
region's own Translator, and the canonical model is the same on both sides. That is what keeps it small: two outbound connections, two inbound services and a few routing
rules, rather than an interface for every Trust and laboratory in the other region.

#### A bigger system: the network of RIEs

Joined by a bridge, the North West and North East and Yorkshire systems of systems form a bigger
system: a [network spanning the North](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#trans-pennine-example-messaging-bridge). As more
regions add an RIE and a bridge, it grows again.

The systems need not all be RIEs. NHS England GOMS is a national system with its own workflow (FHIR
RESTful `Task`s), used by North Thames GLH and the NHS Trusts that order through it. Each RIE joins
it in the same way as it joins another RIE: through a bridge, here the RIE's
[Messaging Gateway](06-ImplementationPatterns.md#4-messaging-gateway-one-way-to-reach-every-external-api) to GOMS. To the routing
rules, GOMS is one more system that can be reached over a bridge.

The usual characteristics of a System of Systems (Maier) apply to the network of RIEs:

| Characteristic | In the network of RIEs |
|---|---|
| Operational independence | Each RIE delivers orders and reports in its own region, whether or not a bridge is up. |
| Managerial independence | Each region owns, runs and changes its own RIE: NW Genomics in the North West, Leeds GLH in NE&Y. NHS England runs GOMS. |
| Geographic distribution | The RIEs sit in different regions and exchange only messages, over the bridges. |
| Emergent behaviour | Delivery from any partner to any other comes from the bridges and routing rules together. No single RIE, nor GOMS, provides it. |
| Evolutionary development | The network grows one system at a time: add an RIE (or another system such as GOMS), a bridge and routing rules. Existing interfaces do not change. |

Because no engine controls the others, the network depends on what they agree to share: the
canonical data model (the NW Genomics FHIR IG), the Messaging Bridge, and routing rules that each
engine keeps in step with its partners. That agreement, not a central hub, is what holds the system
of systems together.

#### An analogy: a computer network

The arrangement works like a computer network. Each RIE is a **router**. NHS Trust systems and
laboratory LIMS are the **local devices** on its network. Like a mesh Wi-Fi network, the routers
link directly to each other, and another region can be added as one more router. Each link is a
Messaging Bridge, including the link to a national system such as NHS England GOMS.

| Computer network | Regional diagnostics |
|---|---|
| Local devices | NHS Trust systems (EPR, TIE) and laboratory LIMS |
| Local network | A region, for example the North West or NE&Y |
| Router | An RIE instance |
| Routing table | The RIE's routing rules (Content-Based Router) |
| Routers telling each other which networks they reach (a routing protocol) | RIEs sharing their Endpoint sets by [gossip](#14-gossip-every-engine-learns-every-route) |
| Router to router link | RIE to RIE: a [Messaging Bridge](#9-messaging-bridge-joining-two-integration-engines) |
| Link to another network | NHS England GOMS, joined by a Messaging Bridge (the RIE's Messaging Gateway) |
| Common protocol | The canonical data model (NW Genomics FHIR IG) |

A device on a local network does not need to know where every other device is. It sends traffic
to its router, which delivers locally and sends everything else to the router that serves it. In the
same way, a Trust or LIMS connects once to its RIE. The RIE delivers within the region and forwards
everything else over the bridge. Devices are not affected when a link is added or changed. Only the
routing table changes.

In Enterprise Integration Patterns terms it is a network of
[Message Brokers](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html):
each broker routes messages within its own domain and passes the rest to the broker that serves
the destination.
Because every engine uses the canonical model, forwarding needs no extra translation. Each region
keeps control of its own connections, and no single national hub is needed. Adding a region means
connecting one more engine and adding routing rules. Existing interfaces do not change.

For a worked example, see the [Trans-Pennine Messaging Bridge](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#trans-pennine-example-messaging-bridge),
which joins the North West and NE&Y network maps.

We believe these patterns are very similar to those used by the National Pathology Exchange
(NPEx, Labgnostic). The RIE could provide the same capability for genomics, with the added
advantage that the code is NHS owned. Organisations that prefer a supported commercial product
may see this differently.

> **Note: beyond genomics.** The RIE has also been tested with pathology messages from Digital
> Health and Care Wales (DHCW) and NHS England. The core patterns (translate, route, aggregate,
> and connect through a gateway to a canonical model) are very similar for pathology and
> radiology, so we believe the RIE could potentially be used for both. If the RIE were a
> commercial product, NPEx would be a potential competitor.

> **Railway analogy:** [Chapter 1: What's already on our network](01-DiagnosticRailNetwork.md#whats-already-on-our-network) · [Chapter 1: The Transpennine Link (HS3)](01-DiagnosticRailNetwork.md#the-transpennine-link-hs3)

### 14. Gossip: every engine learns every route

In a network of RIEs, each engine knows the destinations it delivers to: its NHS Trusts, its laboratory
LIMS, the regional shared care records, and its bridges to other regions. Each region changes these in its
own engine, on its own servers, and there is no central register of them. Yet every engine, and every
network map, needs to know what the others reach, and whether it's running.

A [gossip protocol](https://en.wikipedia.org/wiki/Gossip_protocol) spreads that knowledge with no central
register. It comes from distributed systems, where it keeps the servers of databases such as
[Amazon's Dynamo](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf) and
[Apache Cassandra](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html) in step:

- **One author for each entry.** Each RIE is the only author of its own region's destinations, held as
  FHIR `Endpoint`s, which it publishes as one **Endpoint set** with a version number that only goes up.
- **Digests, then data.** Every few minutes each RIE asks each of its peers (the RIEs it has a Messaging
  Bridge to) for a digest: which sets it holds, and the version of each. It then fetches only the sets that
  are newer than its own copies.
- **Passed on.** A peer serves every set it holds, not only its own. So a change spreads from engine to
  engine, and reaches engines with no bridge to the region that made it.
- **Signed.** Each set is signed by the engine that made it, so an engine passing it on can't change it.
- **A heartbeat.** Each engine reconfirms its set every round, changed or not. A set that hasn't been
  confirmed for a day is flagged: its engine, or every route to it, may be down.

```mermaid
sequenceDiagram
    participant NEY as NE&Y RIE
    participant NW as North West RIE
    participant NHSE as NHS England directory<br/>(North Thames, GOMS)

    NW ->> NHSE: Which Endpoints do North Thames's<br/>organisations have? (mCSD ITI-90)
    NHSE -->> NW: GOSH, ... (searchset)
    Note over NW: Makes North Thames's set, signs it
    NEY ->> NW: Which sets do you hold? ($gossip)
    NW -->> NEY: North West v42, NE&Y v17, North Thames v5
    NEY ->> NW: North Thames's set, please ($gossip?network=69A70)
    NW -->> NEY: North Thames's set, signed by the North West
    Note over NEY: Checks the signature, stores it:<br/>now knows GOSH is on North Thames's line
```

It is by **pull**: an engine only reads its peers, and never writes into another engine. Each read is plain
FHIR on the bridge that already carries orders and reports: the system operation `$gossip`, and an
[IHE mCSD](https://profiles.ihe.net/ITI/mCSD/volume-1.html) `Endpoint` search (ITI-90). A national service
that doesn't run an RIE, such as NHS England's directory for London North Thames GLH, only has to answer
the search: one RIE reads it, makes and signs that region's set, and gossip passes it on. See the NW Genomics
FHIR IG's [Endpoint Gossip](https://nw-gmsa.github.io/en/EndpointGossip.html) page.

Three everyday questions show it working:

| Question | What happens |
|---|---|
| Which line serves this station? London North Thames GLH has no RIE: its Trusts order through NHS England's Genomic Order Management Service (GOMS). We think Great Ormond Street Hospital (GOSH) is one of them, but today that's only in our own hand-written copy of North Thames's details | One RIE reads North Thames's Endpoints from NHS England (its directory, Care Directory Services, or GOMS serving `$gossip`), makes North Thames's set and signs it, and gossip passes it to every RIE. Every engine then knows for certain which organisations North Thames serves, and learns within a round when that changes |
| A new station is served: a Trust in NE&Y starts receiving reports | NE&Y's RIE adds it to its set, which goes up a version. Within a round or two, the North West RIE holds the new set and its network map shows the Trust, reached over the bridge |
| A train no longer stops: a LIMS is taken offline for an upgrade | Its RIE suspends the connection; its next set says so, and every engine's map shows the LIMS as suspended, with its queue, rather than anyone finding out when results fail to arrive |

Gossip changes what each engine **knows**, not where it **sends**. Each engine's
[Content-Based Router](#3-content-based-router-one-inbound-channel-many-destinations) still routes from
reviewed rules: a set received from another region never redirects patient messages. It lets each region
see the others as they are now, and is the first step towards routing rules that each engine keeps in step
with its partners.

> **Railway analogy:** [Chapter 1: A new station, or a train that no longer stops](01-DiagnosticRailNetwork.md#a-new-station-or-a-train-that-no-longer-stops) · **Design:** [Test Directory, Annex A: sharing Endpoints between RIEs (gossip)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory-AnnexA-EndpointGossip.md)

## When the route changes

A directory makes change cheaper:

- **A test moves to another lab.** The directory entry is updated once, and new
  orders follow the new route without any hospital changing its systems.
- **A lab can't take work for a while.** The entry is suspended, and orders are
  diverted. Combined with [event notifications](08-EventNotifications.md), the
  requesting hospital can be told that its order has been diverted, rather
  than finding out by phone.
- **A new hospital or lab joins.** It is added to the directory, and the
  existing routes don't change.
- **The change is in another region.** Each region's hub publishes its own
  entries, and the hubs pass them on to each other by
  [gossip](09-DirectoryServicesAndRouting.md#14-gossip-every-engine-learns-every-route),
  so a change in NE&Y, or in North Thames through NHS England's directory,
  reaches the North West within minutes, with no central register.

> **Railway analogy:** [Chapter 1: Station announcements](01-DiagnosticRailNetwork.md#station-announcements) (cancellations and diversions)

## Open questions

1. Who maintains the regional directory, and how are changes to test routing
   agreed and recorded?
2. Should the directory be shared across regions, so that a hub in one region
   can route to a lab in another without a bilateral agreement? Gossip
   ([pattern 17](09-DirectoryServicesAndRouting.md#14-gossip-every-engine-learns-every-route))
   now shares each region's `Endpoint`s between the RIEs; routing from them is
   not yet proposed.
3. Could a national directory of genomic services (which GLH offers which test)
   be published alongside the National Genomic Test Directory?

## Further reading

- [Test Directory and routing notes](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md): the current routing rules and the mCSD proposal
- [Test Directory, Annex A](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory-AnnexA-EndpointGossip.md): sharing `Endpoint`s between RIEs by gossip
- [Chapter 9: the Content-Based Router](09-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations)
- [IHE Mobile Care Services Discovery (mCSD)](https://profiles.ihe.net/ITI/mCSD/volume-1.html)
