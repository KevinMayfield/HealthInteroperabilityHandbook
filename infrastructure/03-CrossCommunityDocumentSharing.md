# 3. Cross-Community Document Sharing

*Health Infrastructure Patterns, pattern 3*

**Cross-Community Document Sharing joins [Document Registries and Repositories](02-DocumentRegistryAndRepository.md)
in different communities, so a consumer asks once and finds documents held anywhere.** It uses the Enterprise
Integration Pattern Scatter-Gather. IHE defines it with SOAP, as
[Cross-Community Access (XCA)](https://profiles.ihe.net/ITI/TF/Volume1/ch-18.html), and with FHIR, as MHD across
communities; each community can use either or both.

## Context

A Document Registry and Repository serves one **community**: a Trust, an ICS, a region or a country, with one
patient identity domain. Patients are treated in more than one, so the documents a clinician needs may be held in a
neighbouring community's registry.

## Problem

One registry for everyone would mean one patient identity domain and one set of agreements for the whole country.
Pushing copies between communities brings back the problems of copying. Each community needs to keep its own
registry, and still find documents held in the others.

## Solution

An XDS registry serves one **community**: a Trust, a region or a country, with one patient identity domain. To find
documents held in other communities, IHE adds
[Cross-Community Access (XCA)](https://profiles.ihe.net/ITI/TF/Volume1/ch-18.html). Each community gets two gateways:

| Actor | Role | Transactions |
|---|---|---|
| **Initiating Gateway** | Takes a local consumer's query or retrieve, sends it to every other community, and combines the answers | Receives ITI-18 and ITI-43 locally; sends ITI-38 and ITI-39 |
| **Responding Gateway** | Answers other communities' queries and retrieves from its own registry and repositories | Receives [Cross Gateway Query \[ITI-38\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-38.html) and [Cross Gateway Retrieve \[ITI-39\]](https://profiles.ihe.net/ITI/TF/Volume2/ITI-39.html) |
{:.grid}

**The Enterprise Integration Pattern is [Scatter-Gather](https://www.enterpriseintegrationpatterns.com/patterns/messaging/BroadcastAggregate.html).**
The Initiating Gateway broadcasts each query to every Responding Gateway (the scatter), then an
[Aggregator](https://www.enterpriseintegrationpatterns.com/patterns/messaging/Aggregator.html) combines the replies into
one answer for the consumer (the gather). Each gateway is also a
[Messaging Gateway](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessagingGateway.html): it hides
the other communities behind the interface the consumer already uses, so the consumer asks once, with ITI-18 and
ITI-43, for local and remote documents alike.

![IHE XCA as a hexagonal architecture: in community A, a document consumer asks once through ITI-18 and ITI-43; the Initiating Gateway scatters ITI-38 queries and ITI-39 retrieves to the Responding Gateways of communities B and C and gathers the answers](../images/xca_hexagonal.svg)

In the hexagon, XCA adds a port on each side of the community: an outbound port for the Initiating Gateway, and an
inbound port for the Responding Gateway, which other communities' Initiating Gateways call. The core, the registry and
the repository, doesn't change.

Each community has its own patient identifiers, so the gateways must also agree which patient is meant. That is
[Cross-Community Patient Discovery (XCPD)](https://profiles.ihe.net/ITI/TF/Volume1/ch-27.html), the cross-community
counterpart of the PIX feed.

### XCA with MHD: SOAP and RESTful side by side

The same Scatter-Gather works with FHIR, and it isn't a choice between SOAP and REST. Each party decides for itself:

- **The document consumer** can find and retrieve with ITI-18 and ITI-43 (SOAP), or with MHD
  [ITI-67](https://profiles.ihe.net/ITI/MHD/ITI-67.html) and [ITI-68](https://profiles.ihe.net/ITI/MHD/ITI-68.html)
  (RESTful). The Initiating Gateway can offer both, so an EPR can keep its SOAP interface while a new app uses FHIR.
- **The Initiating Gateway** scatters each request to every community in the interface that community offers, and
  gathers the answers into one reply, whichever interface the consumer used.
- **Each Responding Gateway** chooses too. An existing one can stick with SOAP (ITI-38 and ITI-39), one can offer
  both, and a new one may decide to offer only RESTful MHD (ITI-67 and ITI-68).

MHD's [Target Communities Option](https://profiles.ihe.net/ITI/MHD/1332_actor_options.html) adds the
`homeCommunityId`, so each RESTful result says which community holds the document, as XCA's results do.

![XCA with SOAP and RESTful side by side: the Document Consumer can use ITI-18/43 (SOAP) or ITI-67/68 (RESTful); the Initiating Gateway scatters to community B, which stays with SOAP (ITI-38, ITI-39), community C, which offers both, and community D, a new Responding Gateway that is RESTful only (ITI-67, ITI-68), and gathers the answers](../images/xca_mhd_hexagonal.svg)

As with the document feed, the actors stay the same and the format varies: one consumer, one Initiating Gateway,
one Responding Gateway per community, each with SOAP ports, RESTful ports or both. This is how XCA can modernise one
community at a time.

## Consequences

**Benefits:**

- **Each community keeps its own registry,** its own patient identity domain and its own governance.
- **Consumers ask once.** The gateways hide the other communities behind the interface the consumer already uses.
- **Communities modernise one at a time,** choosing SOAP, RESTful or both.

**Costs:**

- **Only as fast as the slowest community.** The Initiating Gateway waits for every Responding Gateway, or returns
  what it has and says so.
- **Patient matching across communities** needs XCPD or an agreed identifier, such as the NHS Number.
- **Agreements between communities** are needed for access and for metadata.

## Known uses

- The [National Imaging Registry](../11-APIImplementationPatterns.md#radiology-national-imaging-registry): one query
  is forwarded to each imaging network, and the results come back as one list.
- Regional shared care records joined to each other, such as London's, and the IHE XDS in Cheshire and Merseyside
  linked to Lancashire and South Cumbria's ([which shared care records adopted which pattern](index.md#which-shared-care-records-adopted-which-pattern)).

## Related patterns

- [Document Registry and Repository](02-DocumentRegistryAndRepository.md): what each community runs.
- [Health Information Exchange](05-HealthInformationExchange.md): the federated HIE applies the same Scatter-Gather
  to each EHR's API.

- **Next: [Message/Topic Broker](04-MessageTopicBroker.md).**

## Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- IHE, [Cross-Community Access (XCA)](https://profiles.ihe.net/ITI/TF/Volume1/ch-18.html) and [Cross-Community Patient Discovery (XCPD)](https://profiles.ihe.net/ITI/TF/Volume1/ch-27.html)
- IHE, [Mobile access to Health Documents (MHD)](https://profiles.ihe.net/ITI/MHD/)
- Gregor Hohpe and Bobby Woolf, [Scatter-Gather](https://www.enterpriseintegrationpatterns.com/patterns/messaging/BroadcastAggregate.html)
- Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)

See [the journey](index.md#the-journey-evolved-not-designed) for how this pattern fits with the others, and what comes next.
