# Directory Services, Routing and Subscriptions: Which Station Takes Which Train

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

That is the network deciding where each message goes. The other way round is
a **subscription**: the receiver asks to be told about the things it cares
about, like a passenger signing up for alerts about one train. This chapter
covers both: the directory and routing first, then
[subscriptions](#subscriptions-the-receiver-decides).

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

The Regional Orchestration Exchange already routes every order and report through
a [Content-Based Router](10-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations).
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
Orchestration Exchange. They are numbered as in the
[pattern list in Chapter 7](07-ImplementationPatterns.md#how-it-works-fifteen-proven-patterns).

### 3. Content-Based Router: one inbound channel, many destinations

The [Content-Based Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/ContentBasedRouter.html)
decides where each order or report goes by looking at what the message says. The NW ROX routes on the
event (an order, report, document or order status update), the receiving facility (`MSH-6`), the test
code (`OBR-4`) and the requesting organisation (`ORC-21`) and its ICB.

![Content-Based Router](images/rie-router.svg)

A FHIR or HL7 v2 message can be routed to the right LIMS (for example the Primary LIMS for variant testing,
or a Secondary LIMS for pharmacogenomics), or to the right NHS Trust TIE or EPR. Adding a new Trust or
laboratory means adding a routing rule. Existing interfaces do not change.

The rules are held as data where possible. Each destination is a FHIR `Endpoint`, and the tests it takes
are a `ValueSet` (for example, StarLIMS takes the tests in `StarLIMSOrders` for requesters in one ICB).
The router is generated from these resources, so people can read the same rules the router uses. See
[Chapter 10: directory services and routing](10-DirectoryServicesAndRouting.md).

**One report, several recipients: the Recipient List.** A report often goes to more than one place: the
NHS Trust that ordered it, and also, when the content calls for it, a partner GLH, the haemato-oncology
service, NHS England or the original order placer of a reflex order. The ROX works out that list for each
message from its content. In Enterprise Integration Patterns terms this is a
[Recipient List](https://www.enterpriseintegrationpatterns.com/patterns/messaging/RecipientList.html). A
[Message Filter](#13-message-filter-only-what-each-recipient-should-receive) then decides whether each
recipient should receive it, such as a shared care record that takes only cancer reports.

**Not yet a Dynamic Router.** In a
[Dynamic Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DynamicRouter.html) each
recipient tells the router which messages it wants, over a control channel, and the router's rules change
as recipients come and go. The ROX's rules are changed by the integration team instead. FHIR Subscription
would add the Dynamic Router: a system registers a `Subscription` (for example, order status updates for
its own ODS code), and that registration is its routing rule. See
[Publish-Subscribe Channel](09-EventNotifications.md#11-publish-subscribe-channel-every-subscriber-gets-the-event).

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
[system of systems](10-DirectoryServicesAndRouting.md#8-system-of-systems-systems-built-from-systems). The ROX builds on the same idea.
A [Publish-Subscribe Channel](09-EventNotifications.md#11-publish-subscribe-channel-every-subscriber-gets-the-event), such as
FHIR Subscription, can enhance it: recipients subscribe to what they need, rather than being listed in
the dispatcher.

The North West ROX uses the same pattern at regional scale. NHS Trusts send laboratory orders
(`OML_O21`) through their TIEs to one inbound channel on the ROX. The Order Message Dispatcher hands each
order to a FHIR performer, which files it in the FHIR Repository, and to a LIMS performer, which places it
in the laboratory LIMS.

![Message Dispatcher: the NW ROX filing a Trust order in the FHIR Repository and the LIMS](images/rie-dispatcher-nw.svg)

Reports flow back the same way. The laboratory LIMS sends each report (`ORU_R01`) to one inbound channel
on the ROX. The Report Message Dispatcher hands it to three performers: one returns it to the requesting
NHS Trust's TIE, which files it in the EPR and the EDMS; one files it in the FHIR Repository; and one
publishes it as a document to the regional shared care records.

![Message Dispatcher: the NW ROX filing a LIMS report with the Trust, the FHIR Repository and the shared care records](images/rie-dispatcher-nw-report.svg)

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

- **[Single Patient Record (UGR)](07-ImplementationPatterns.md#single-patient-record-ugr):** only the report types the UGR takes,
  ctDNA reports at first.
- **[NHS England Pathology API](07-ImplementationPatterns.md#nhs-england-pathology-api):** only discrete results, for tests
  requested by general practice.

Widening the use case then means changing the filter, not the interface.

A filter applied on an API is often used to implement role-based access restrictions. For example, it
stops administrative staff from accessing clinical records: the same query returns the clinical
resources to a clinician and leaves them out for an administrator, based on the role in the caller's
access token. See [Chapter 17: access control and authorisation](17-SecurityConsiderations.md#access-control-and-authorisation).

Because filter rules decide who sees a patient's results, they should be agreed with the clinical
safety and information governance leads, and changed with the same care.

### 8. System of Systems: systems built from systems

A [System of Systems](https://en.wikipedia.org/wiki/System_of_systems) is a set of systems that each
work on their own, often owned and run by different organisations, joined so that together they
deliver something none of them can deliver alone. Integration engines build systems this way.

![System of Systems: systems built from systems](images/rie-system-of-systems.svg)

The diagram joins the three
[Message Dispatcher](10-DirectoryServicesAndRouting.md#7-message-dispatcher-one-message-many-systems) diagrams. It uses the same layout as the
[North West network map](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#network-map): orders go out on the right and reports come back
on the left.

- **A Trust integration engine (TIE).** A TIE takes a laboratory report and files it in the EPR and in
  the electronic document management system (EDMS), each a system in its own right. Joined by the TIE's
  Message Dispatcher, they form a small system of systems: the NHS Trust.
- **The [Order Switch](07-ImplementationPatterns.md#inside-the-rox-the-order-switch-and-the-results-switch).** The Trust's TIE sends each order (`OML_O21`) to the ROX's Order Message
  Dispatcher, which places it in the laboratory LIMS and files a copy in the FHIR Repository. A
  [Content-Based Router](10-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations) picks the LIMS that does the
  test (the Primary LIMS or a Secondary LIMS). On the network map this is the **Order Switch**.
- **The Results Switch.** The LIMS sends each report (`ORU_R01`) to the ROX's Report Message Dispatcher,
  which returns it to the Trust's TIE, files it in the FHIR Repository and publishes it to the shared care
  records. On the network map this is the **Results Switch**.

Each of these is a system of its own, and the Trust is a system of systems itself. The ROX, connecting
them through its two dispatchers, is a system of systems too: the
[North West Diagnostic Network](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#network-map). The network map draws the whole
network this way, with more Order Placers, more laboratories and more shared care records.

The [Messaging Bridge](10-DirectoryServicesAndRouting.md#9-messaging-bridge-joining-two-integration-engines) takes this a scale further,
joining one system of systems to another.

### 9. Messaging Bridge: joining two integration engines

The Messaging Bridge is how one [system of systems](10-DirectoryServicesAndRouting.md#8-system-of-systems-systems-built-from-systems) joins another. The link between two ROXs is a
[Messaging Bridge](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessagingBridge.html):
it connects two separate messaging systems, each with its own channels and routing, so that a
message on one carries on as a message on the other. Neither engine sees inside the other. Each
treats the other region as one more destination in its routing rules, and hands it the message in
the canonical model.

![Messaging Bridge: the NW and NE&Y ROXs](images/rie-bridge.svg)

Inside each region, the links to NHS Trusts and to the GLH LIMS are HL7 v2. Each ROX has a
[Message Translator](07-ImplementationPatterns.md#2-message-translator-any-format-in-the-regional-standard-out) that converts
HL7 v2 to and from FHIR, so only the bridge itself carries FHIR. We chose FHIR for the bridge because
its data model is wider than HL7 v2's, leaving room to grow. At present, though, only data items
modelled in both HL7 v2 and FHIR are used, so a message converted from HL7 v2, sent over the bridge
and converted back loses nothing.

The first bridge joins the NW Genomics ROX and the NE&Y ROX at Leeds GLH (see the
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

#### A bigger system: the network of ROXs

Joined by a bridge, the North West and North East and Yorkshire systems of systems form a bigger
system: a [network spanning the North](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md#trans-pennine-example-messaging-bridge). As more
regions add a ROX and a bridge, it grows again.

The systems need not all be ROXs. NHS England GOMS is a national system with its own workflow (FHIR
RESTful `Task`s), used by North Thames GLH and the NHS Trusts that order through it. Each ROX joins
it in the same way as it joins another ROX: through a bridge, here the ROX's
[Messaging Gateway](07-ImplementationPatterns.md#4-messaging-gateway-one-way-to-reach-every-external-api) to GOMS. To the routing
rules, GOMS is one more system that can be reached over a bridge.

The usual characteristics of a System of Systems (Maier) apply to the network of ROXs:

| Characteristic | In the network of ROXs |
|---|---|
| Operational independence | Each ROX delivers orders and reports in its own region, whether or not a bridge is up. |
| Managerial independence | Each region owns, runs and changes its own ROX: NW Genomics in the North West, Leeds GLH in NE&Y. NHS England runs GOMS. |
| Geographic distribution | The ROXs sit in different regions and exchange only messages, over the bridges. |
| Emergent behaviour | Delivery from any partner to any other comes from the bridges and routing rules together. No single ROX, nor GOMS, provides it. |
| Evolutionary development | The network grows one system at a time: add a ROX (or another system such as GOMS), a bridge and routing rules. Existing interfaces do not change. |

Because no engine controls the others, the network depends on what they agree to share: the
canonical data model (the NW Genomics FHIR IG), the Messaging Bridge, and routing rules that each
engine keeps in step with its partners. That agreement, not a central hub, is what holds the system
of systems together.

#### An analogy: a computer network

The arrangement works like a computer network. Each ROX is a **router**. NHS Trust systems and
laboratory LIMS are the **local devices** on its network. Like a mesh Wi-Fi network, the routers
link directly to each other, and another region can be added as one more router. Each link is a
Messaging Bridge, including the link to a national system such as NHS England GOMS.

| Computer network | Regional diagnostics |
|---|---|
| Local devices | NHS Trust systems (EPR, TIE) and laboratory LIMS |
| Local network | A region, for example the North West or NE&Y |
| Router | A ROX instance |
| Routing table | The ROX's routing rules (Content-Based Router) |
| Routers telling each other which networks they reach (a routing protocol) | ROXs sharing their Endpoint sets by [gossip](#15-gossip-every-engine-learns-every-route) |
| Router to router link | ROX to ROX: a [Messaging Bridge](#9-messaging-bridge-joining-two-integration-engines) |
| Link to another network | NHS England GOMS, joined by a Messaging Bridge (the ROX's Messaging Gateway) |
| Common protocol | The canonical data model (NW Genomics FHIR IG) |

A device on a local network does not need to know where every other device is. It sends traffic
to its router, which delivers locally and sends everything else to the router that serves it. In the
same way, a Trust or LIMS connects once to its ROX. The ROX delivers within the region and forwards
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
(NPEx, Labgnostic). The ROX could provide the same capability for genomics, with the added
advantage that the code is NHS owned. Organisations that prefer a supported commercial product
may see this differently.

> **Note: beyond genomics.** The ROX has also been tested with pathology messages from Digital
> Health and Care Wales (DHCW) and NHS England. The core patterns (translate, route, aggregate,
> and connect through a gateway to a canonical model) are very similar for pathology and
> radiology, so we believe the ROX could potentially be used for both. If the ROX were a
> commercial product, NPEx would be a potential competitor.

> **Railway analogy:** [Chapter 1: What's already on our network](01-DiagnosticRailNetwork.md#whats-already-on-our-network) · [Chapter 1: The Transpennine Link (HS3)](01-DiagnosticRailNetwork.md#the-transpennine-link-hs3)

### 14. Dynamic Discovery: find each destination when it is needed

Routing needs to know where each destination is: its `Endpoint`, with the address, the protocol and the
messages it accepts. Configured by hand in each engine, these lists go out of date as Trusts, laboratories
and services join, move and leave.

[Dynamic Discovery](https://www.enterpriseintegrationpatterns.com/patterns/conversation/DynamicDiscovery.html)
is the Enterprise Integration Patterns answer: a system finds its partners at run time, when it needs
them, rather than having each one configured in advance. In its basic form the system broadcasts what it
needs and the providers that can help reply. A companion pattern,
[Consult Directory](https://www.enterpriseintegrationpatterns.com/patterns/conversation/ConsultDirectory.html),
asks a directory instead.

For the NHS, the ideal is the directory form, with one shared directory: an
[IHE Mobile Care Services Discovery (mCSD)](https://profiles.ihe.net/ITI/mCSD/index.html) Care Services
Directory. mCSD holds organisations, locations, healthcare services and their `Endpoint`s as FHIR
resources. An engine looks up the `Endpoint` for an organisation and service when it routes (Find Matching
Care Services, ITI-90), and can keep a local copy up to date (Request Care Services Updates, ITI-91). Each
organisation maintains its own entries, once, and every engine reads them.

```mermaid
sequenceDiagram
    participant ROX as Regional Orchestration Exchange
    participant DIR as Care Services Directory<br/>(IHE mCSD)
    participant LAB as Laboratory

    ROX ->> DIR: Which Endpoint takes genomic orders<br/>for this laboratory? (ITI-90)
    DIR -->> ROX: Endpoint: address, protocol,<br/>messages accepted
    ROX ->> LAB: Order (OML_O21), to that Endpoint
```

There is no such directory for diagnostics today. NHS England's directory covers some organisations and
services, such as those reached through GOMS, but not the regional engines, laboratories and shared care
records the network delivers to. [Gossip](#15-gossip-every-engine-learns-every-route), the next pattern,
shows how the engines can discover each other's `Endpoint`s **without a central directory**. It uses the
same FHIR `Endpoint` resources, so a central mCSD directory could later feed it or replace it.

### 15. Gossip: every engine learns every route

[Dynamic Discovery](#14-dynamic-discovery-find-each-destination-when-it-is-needed) works best with a
central directory to ask. Gossip is how the engines discover each other's `Endpoint`s without one.

In a network of ROXs, each engine knows the destinations it delivers to: its NHS Trusts, its laboratory
LIMS, the regional shared care records, and its bridges to other regions. Each region changes these in its
own engine, on its own servers, and there is no central register of them. Yet every engine, and every
network map, needs to know what the others reach, and whether it's running.

A [gossip protocol](https://en.wikipedia.org/wiki/Gossip_protocol) spreads that knowledge with no central
register. It comes from distributed systems, where it keeps the servers of databases such as
[Amazon's Dynamo](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf) and
[Apache Cassandra](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html) in step:

- **One author for each entry.** Each ROX is the only author of its own region's destinations, held as
  FHIR `Endpoint`s, which it publishes as one **Endpoint set** with a version number that only goes up.
- **Digests, then data.** Every few minutes each ROX asks each of its peers (the ROXs it has a Messaging
  Bridge to) for a digest: which sets it holds, and the version of each. It then fetches only the sets that
  are newer than its own copies.
- **Passed on.** A peer serves every set it holds, not only its own. So a change spreads from engine to
  engine, and reaches engines with no bridge to the region that made it.
- **Signed.** Each set is signed by the engine that made it, so an engine passing it on can't change it.
- **A heartbeat.** Each engine reconfirms its set every round, changed or not. A set that hasn't been
  confirmed for a day is flagged: its engine, or every route to it, may be down.

```mermaid
sequenceDiagram
    participant NEY as NE&Y ROX
    participant NW as North West ROX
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
that doesn't run a ROX, such as NHS England's directory for London North Thames GLH, only has to answer
the search: one ROX reads it, makes and signs that region's set, and gossip passes it on. See the NW Genomics
FHIR IG's [Endpoint Gossip](https://nw-gmsa.github.io/en/EndpointGossip.html) page.

Three everyday questions show it working:

| Question | What happens |
|---|---|
| Which line serves this station? London North Thames GLH has no ROX: its Trusts order through NHS England's Genomic Order Management Service (GOMS). We think Great Ormond Street Hospital (GOSH) is one of them, but today that's only in our own hand-written copy of North Thames's details | One ROX reads North Thames's Endpoints from NHS England (its directory, Care Directory Services, or GOMS serving `$gossip`), makes North Thames's set and signs it, and gossip passes it to every ROX. Every engine then knows for certain which organisations North Thames serves, and learns within a round when that changes |
| A new station is served: a Trust in NE&Y starts receiving reports | NE&Y's ROX adds it to its set, which goes up a version. Within a round or two, the North West ROX holds the new set and its network map shows the Trust, reached over the bridge |
| A train no longer stops: a LIMS is taken offline for an upgrade | Its ROX suspends the connection; its next set says so, and every engine's map shows the LIMS as suspended, with its queue, rather than anyone finding out when results fail to arrive |

Gossip changes what each engine **knows**, not where it **sends**. Each engine's
[Content-Based Router](#3-content-based-router-one-inbound-channel-many-destinations) still routes from
reviewed rules: a set received from another region never redirects patient messages. It lets each region
see the others as they are now, and is the first step towards routing rules that each engine keeps in step
with its partners.

> **Railway analogy:** [Chapter 1: A new station, or a train that no longer stops](01-DiagnosticRailNetwork.md#a-new-station-or-a-train-that-no-longer-stops) · **Design:** [Test Directory, Annex A: sharing Endpoints between ROXs (gossip)](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory-AnnexA-EndpointGossip.md)

## Integration adaptor: a micro ROX

A use case that brings an NHS Trust into the system of systems: a small ROX of its own, connected to the
regional one.

The integration adaptor is a micro version of the ROX for NHS Trusts. It does two jobs the Trust's own
systems can't: it translates the Trust's HL7 v2 to and from FHIR, and it handles the
[MNS](09-EventNotifications.md#mns-push-the-notification-pull-the-data) pattern, taking the notification and pulling the event
and the data. The Trust's EPR, EDMS and TIE carry on with HL7 v2.

In Domain Driven Design terms the adaptor is the Trust's
[Anti-Corruption Layer](07-ImplementationPatterns.md#2-message-translator-any-format-in-the-regional-standard-out): the Trust's
systems keep their own model, and the adaptor alone translates between it and the network's.

![Integration adaptor use case](images/rie-uc-trust.svg)

1. The Trust's TIE converts its local HL7 v2 to and from NW standard HL7 v2. The Trust team does this
   with skills it already has.
2. The adaptor converts NW standard HL7 v2 to and from FHIR. It sends orders as FHIR Messages to NW
   Genomics, or to GOMS.
3. For reports, it takes the MNS notification, retrieves the `Task` from GOMS and pulls the report from
   the Single Patient Record (UGR), then converts it to HL7 v2 for the TIE (see [MNS](09-EventNotifications.md#mns-push-the-notification-pull-the-data)).

The adaptor can sit in the NHS Trust or in the region, serving several Trusts. In a Trust that already
runs Health Connect, it is one more production on the existing TIE. Trusts without Health Connect could
run it on
[InterSystems Health Connect Cloud](https://docs.intersystems.com/services/csp/docbook/DocBook.UI.Page.cls?KEY=HCC_intro),
or use a regional adaptor. Alder Hey and Liverpool Women's already use an adaptor for translation, built
on Apache Camel in a Docker container.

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
  [gossip](10-DirectoryServicesAndRouting.md#15-gossip-every-engine-learns-every-route),
  so a change in NE&Y, or in North Thames through NHS England's directory,
  reaches the North West within minutes, with no central register.

> **Railway analogy:** [Chapter 1: Station announcements](01-DiagnosticRailNetwork.md#station-announcements) (cancellations and diversions)

## Subscriptions: the receiver decides

A station announcement is for whoever happens to be on the platform. A
journey alert is different: you tell the railway which train you are
catching, and it texts you if it is delayed, changes platform or is
cancelled. You chose the train, you chose how to be told, and the railway
sends the same alert to everyone who asked about that train.

[Chapter 9: Events and Message Patterns](09-EventNotifications.md) set out the
events the diagnostic network should announce, and the words to use for
them. The routing above decides where each message goes. This section is
about the other way round: the receiver chooses what it hears, and how.

Most people already know how this works from online shopping. Order
something and you are told when it is dispatched, when it is out for
delivery and when it has arrived. You didn't ask the shop to set up a route
for you: you ticked a box, and the shop sends the same updates to everyone
who did.

> **Railway analogy:** [Chapter 1: Station announcements](01-DiagnosticRailNetwork.md#station-announcements)

### Today: the ROX decides who hears what

Today the Regional Orchestration Exchange (ROX) doesn't raise events from the
FHIR Repository. It distributes the **messages** that pass through it: each
message is stored on the way, and then routed in one of two ways, using the
patterns from [Chapter 10](10-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations).

**Orders and order status: a Content-Based Router.** Each order or order
status update goes to **one** destination, which the ROX picks from what the
message says: the receiving laboratory, the test, and the requesting
organisation and its ICB.

![As is: orders and order status, a Content-Based Router](images/alerts-content-router.svg)

**Reports and documents: a Recipient List.** A report goes to **every**
recipient its content calls for: the requesting Trust, the original order
placer of a sub-order or reflex order, a specialist diagnostic service,
a neighbouring Genomic Laboratory Hub (GLH), and the shared care records of
the patient's ICBs.

![As is: reports and documents, a Recipient List](images/alerts-recipient-list.svg)

This works, but **the rules belong to the ROX**. Each destination is a
production setting or a network `Endpoint`, changed by the integration team.
A receiver can't ask for the events it wants, so every new notification is
new ROX code and settings. And there is demand for more: a copy of orders
and reports for another region's management information (see the
[example below](#example-regional-management-information)) is the kind of
feed now being asked for.

### Publish-subscribe: the receiver asks

A [Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html)
turns this around. The publisher announces an event once, on a channel for
that kind of event, and the channel delivers **a copy to every subscriber**.
Each subscriber gets its copy once, and doesn't take it away from anyone
else. The publisher doesn't know, or need to know, who is listening, so a
new receiver is a new subscription, not a change to the publisher or to the
ROX.

FHIR calls the channel a **topic**, and the request to be told a
**subscription**:

- **The topic** is the kind of update on offer, such as specimen tracking or
  order status. It is defined once, as a
  [SubscriptionTopic](https://hl7.org/fhir/R4B/subscriptiontopic.html). Our
  FHIR Repository is R4, which can offer topics using the
  [Subscriptions R5 Backport IG](https://build.fhir.org/ig/HL7/fhir-subscription-backport-ig/).
- **A subscriber** asks for the topic, for just the things it is entitled to
  see, such as a Trust's own orders.
- **Everyone who asked gets their own copy**, on the channel they chose.
- **The notification is short**, like a text saying "your parcel has
  arrived". The subscriber follows it up by reading the details, which it
  can only do if it is allowed to.

#### The ROX as a Dynamic Router

In the ROX, the subscriptions become the routing rules. A router whose
rules are set by the receivers, through a control channel, is a
[Dynamic Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DynamicRouter.html).
Events now come from changes in the FHIR Repository, whichever LIMS made
them, and each subscription names one of four output channels:

![Proposed: events from repository changes, a Dynamic Router with four output channels](images/alerts-dynamic-router.svg)

| Channel | What is sent | Supports | Example receivers |
|---|---|---|---|
| **V2/FHIR Message (Event)** | A `MessageHeader` and the resource that changed, as a FHIR Message or its HL7 v2 equivalent | `T01`, `O51` and `ADT` events | Today only a few Trusts (order complete, `ADT`); the ROX Content-Based Router |
| **V2/FHIR Message (Document)** | A full message carrying a document, or a command asking the receiver to act | Traditional document messaging: `O21`, `T02`, `R01` | Order Fillers, Trust EPRs, shared care records; NHS England GOMS (future); the ROX Content-Based Router |
| **Email** | A notification to a person or team mailbox | Alerts that need a person to act | Clinicians, laboratory teams |
| **REST Hook** | A FHIR Subscription notification (`id-only`); the subscriber reads the resource back | Any topic | Regional management information, any FHIR subscriber; NHS England MNS (future) |
{:.grid}

All four are Publish-Subscribe Channels: each receiver subscribes to the
events it wants. Beyond the router, the two V2/FHIR Message channels may
well feed point-to-point channels to each receiver, such as a Trust's HL7 v2
interface, as messaging does today. They can also feed the existing
Content-Based Router, so today's routes keep working while receivers move
to subscriptions.

A receiver that supports FHIR Subscription creates its own subscription.
For one that doesn't, such as an HL7 v2 interface, the ROX holds the
subscription on its behalf. To the topic, it is one more subscriber.

### Example: specimen tracking

"Has our sample arrived?" is one of the questions genomic laboratories are
asked most, and today it is answered by phone. Specimen tracking is close
to the online shopping updates everyone knows:

| Online shopping | Specimen tracking |
|---|---|
| Order placed | Specimen collected and the test ordered |
| Dispatched | Specimen sent to the laboratory |
| Delivered | Specimen arrived at the laboratory |
| Problem with your order | Specimen rejected, and a new sample needed |
| Order processed | Specimen accepted, and DNA extracted |
{:.grid}

[Chapter 11: Specimen Tracking](11-TrackingTheWagons.md) describes where
these events come from: a barcode scan at each handover, recorded as an IHE
Specimen Event Tracking (SET) event. Telling people about them takes three
steps.

#### Step 1: the topics on offer

A topic is a list of the updates the network will send, as a shop lists the
delivery updates it sends. Each update is a change in the FHIR Repository,
and each matches an event code a laboratory system already knows. Of the
two example topics, Specimen Tracking uses the IHE SET codes `S41` to `S44`;
Order Status uses the order status update `OSU_O51`, which the ROX already
sends today for an order complete.

![The two example topics and the updates in each](images/alerts-topics.svg)

The full set of events is in
[Chapter 9: Existing events, and who triggers them](09-EventNotifications.md#existing-events-and-who-triggers-them).

#### Step 2: subscribe

A system, or a person through an application, creates a `Subscription` on
the topic. It is like ticking "send me delivery updates" when you order
online. The subscription says:

- **which topic**: Specimen Tracking;
- **for what**: only this Trust's orders, or only the work coming to this
  laboratory;
- **how to be told**: the channel, such as email or a REST hook; and
- **how much to say**: usually just "something changed, here is where to
  look", so that no patient details are in the notification itself.

The network checks that the subscriber is allowed to ask for that, confirms
with a handshake, and the subscription becomes one of the Dynamic Router's
rules. No ROX code changes: the subscription *is* the routing rule.

![A subscriber creates a subscription](images/alerts-subscribe.svg)

#### Step 3: be told

When a specimen arrives at the laboratory, the FHIR Repository publishes the
event once, on the topic. The Dynamic Router gives each matching
subscription its own copy, and sends it on the channel that subscription
chose: an email to the Trust clinician who asked ("your patient's specimen has
arrived at the laboratory"), much as an online shop emails you that your
parcel has been delivered; a REST hook to the laboratory reception system; a
notification to the dashboard.

![Topic-based subscriptions: one topic, a subscription per subscriber, a copy each](images/alerts-topic-subscriptions.svg)

The diagram follows the Google Cloud Pub/Sub example on the
[Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html)
page: a publisher sends to a topic, each subscriber has its own subscription
on that topic, and so each receives its own copy of the same event.

### Example: regional management information

A neighbouring Genomic Laboratory Hub (GLH) receives a copy of certain
orders and reports for patients in its region that were tested elsewhere,
so that it can see test volumes and turnaround times across its region. It needs to know *that* a test was ordered and reported, and when,
not the clinical result.

Today this feed is built into the ROX. The rules for which patients and
tests the GLH receives, and what is removed before the copy is sent, are in
ROX code, in three places. As a subscription, the same feed becomes a
request that the GLH makes and the network approves, in the same three steps.

**Step 1: the topics the GLH needs.** The GLH wants to know when a test is ordered
and when it is reported: the Order Placed and Report Issued topics, made
from the order (`O21`) and report (`R01`) messages the ROX already receives.

![The topics regional management information uses](images/alerts-mi-topics.svg)

**Step 2: the GLH subscribes.** The GLH's management portal subscribes to both
topics, for its own region and the agreed ctDNA tests only. The network
checks that the GLH may ask for this: it may see order and report details, but
not results.

![A neighbouring GLH creates its subscription](images/alerts-mi-subscribe.svg)

**Step 3: the GLH is told.** When a report is issued, the requesting Trust and
the shared care record are sent it as they are today. the GLH's subscription is
one more on the Report Issued topic, so it gets its own copy, and then reads
the details it is allowed to see, but not the results or the report itself.

![A report is issued: the neighbouring GLH gets its own copy](images/alerts-mi-notified.svg)

The next feed like this one is a new subscription, once agreed, not new ROX
code.

### What needs agreeing

- **What each subscriber may see.** Today, information governance is applied
  by removing content before a copy is sent. With subscriptions it is
  applied when the subscriber reads the data, so access control has to be
  able to say "order and report details, but not results" (see
  [Chapter 17](17-SecurityConsiderations.md#access-control-and-authorisation)).
  Until it can, the ROX can keep removing content and send the permitted
  details in the notification itself.
- **Not missing alerts.** A subscriber that was offline must be able to
  catch up: each notification carries an event number, so a gap shows; a
  regular heartbeat shows that "nothing to say" isn't "not being told"; and
  the subscriber can search for what changed since. This is the
  [Durable Subscriber](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DurableSubscription.html)
  pattern.
- **Where the events come from.** A topic can only announce what reaches the
  repository. Most LIMS changes don't reach it today; the
  [LIMS Synchronisation](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/LIMSSynchronisation.md) use case proposes how
  they could.
- **Who provides the subscriptions.** Whether the FHIR Repository can
  support topic-based subscriptions itself, or the ROX has to provide them.
- **How it fits with MNS.** NHS England's
  [Multicast Notification Service](09-EventNotifications.md#the-national-public-address-system-mns)
  is the national equivalent. The network could publish to MNS as one more
  subscriber, and consume MNS events from GOMS as one more source.

## Open questions

1. Who maintains the regional directory, and how are changes to test routing
   agreed and recorded?
2. Should the directory be shared across regions, so that a hub in one region
   can route to a lab in another without a bilateral agreement? Gossip
   ([pattern 15](#15-gossip-every-engine-learns-every-route))
   now shares each region's `Endpoint`s between the ROXs; routing from them is
   not yet proposed.
3. Could a national directory of genomic services (which GLH offers which test)
   be published alongside the National Genomic Test Directory?

## Further reading

- [Test Directory and routing notes](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory.md): the current routing rules and the mCSD proposal
- [Test Directory, Annex A](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/TestDirectory-AnnexA-EndpointGossip.md): sharing `Endpoint`s between ROXs by gossip
- [IHE Mobile Care Services Discovery (mCSD)](https://profiles.ihe.net/ITI/mCSD/volume-1.html)
- [Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/): [Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html), [Dynamic Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DynamicRouter.html), [Durable Subscriber](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DurableSubscription.html)
- HL7 FHIR [SubscriptionTopic (R4B)](https://hl7.org/fhir/R4B/subscriptiontopic.html) and the [Subscriptions R5 Backport IG](https://build.fhir.org/ig/HL7/fhir-subscription-backport-ig/)
- [LIMS Synchronisation](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/LIMSSynchronisation.md): a use case for getting LIMS changes into the FHIR Repository, and raising events from it
- [Chapter 9: Events and Message Patterns](09-EventNotifications.md) and [Chapter 11: Specimen Tracking](11-TrackingTheWagons.md)
