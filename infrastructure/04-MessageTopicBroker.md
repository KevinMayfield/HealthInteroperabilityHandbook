# 4. Message/Topic Broker

*Health Infrastructure Patterns, pattern 4*

**A Message/Topic Broker tells every interested system that something has happened: a publisher announces each
event once, and every subscriber is told.** It is often implemented as an extension of the
[Trust Integration Engine](01-TrustIntegrationEngine.md), and is most often first used for document notifications
alongside a [Document Registry and Repository](02-DocumentRegistryAndRepository.md). The NHS England
Interoperability Handbook (2015) calls this *Store and notify*.

## Context

Systems that share documents and data need to know when something new exists: a new report, a changed record, a
patient admitted. A TIE routes messages to the systems it knows about; a Document Registry and Repository waits to be
asked.

## Problem

A Document Registry and Repository is pull: consumers fetch only what they know to look for. Without a prompt, a new
report can sit unseen, and pushing a copy to everyone brings back the problems of copying.

## Solution

Use a **Message/Topic Broker**: a
[Message Broker](https://www.enterpriseintegrationpatterns.com/patterns/messaging/MessageBroker.html) with a
[Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html).
A publisher announces each document once, and every subscriber interested in it is told. The broker is often
implemented as an **extension of the [Trust Integration Engine](01-TrustIntegrationEngine.md)**, which already sees
every `MDM_T02` and already routes to every system.

| Style | Subscribe | Notify | Publish to the broker |
|---|---|---|---|
| **Topics, SOAP:** IHE [Document Metadata Subscription (DSUB)](https://profiles.ihe.net/ITI/TF/Volume1/ch-26.html) | [ITI-52](https://profiles.ihe.net/ITI/TF/Volume2/ITI-52.html) Document Metadata Subscribe | [ITI-53](https://profiles.ihe.net/ITI/TF/Volume2/ITI-53.html) Document Metadata Notify | [ITI-54](https://profiles.ihe.net/ITI/TF/Volume2/ITI-54.html) Document Metadata Publish |
| **Topics, FHIR:** IHE [Document Subscription for Mobile (DSUBm)](https://profiles.ihe.net/ITI/DSUBm/) | [ITI-110](https://profiles.ihe.net/ITI/DSUBm/ITI-110.html) Resource Subscription | [ITI-112](https://profiles.ihe.net/ITI/DSUBm/ITI-112.html) Resource Notify | [ITI-111](https://profiles.ihe.net/ITI/DSUBm/ITI-111.html) Resource Publish |
| **Messages:** HL7 v2 | Configured as a route in the TIE | `MDM_T01`, the document notification without the document | `MDM_T02`, the document feed itself |
{:.grid}
![A Message/Topic Broker for document notifications, often an extension of the TIE: a Publisher actor publishes with DSUB ITI-54, DSUBm ITI-111 or HL7 v2 MDM_T02; a Subscriber and Notification Recipient actor subscribes with DSUB ITI-52 or DSUBm ITI-110, is notified with DSUB ITI-53, DSUBm ITI-112 or HL7 v2 MDM_T01, then fetches with ITI-18/43 or ITI-67/68](../images/broker_hexagonal.svg)
As with the document feed, the actors stay the same and the format varies: one publisher, one subscriber, and topics
in SOAP or FHIR or messages in HL7 v2. Every style sends an **anemic event**: it says a document exists, and the
recipient then fetches it from the registry and repository with ITI-18 and ITI-43, or ITI-67 and ITI-68. NHS
England's Multicast Notification Service (MNS) works the same way, with an event much like `MDM_T01`
([Handbook, Chapter 8: anemic events](../08-EventNotifications.md#three-kinds-of-announcement-anemic-event-event-message-and-full-payload)).

## Consequences

**Benefits:**

- **Publishers announce once.** They don't need to know who is interested.
- **Subscribers choose** which topics, patients or document types they want.
- **It grows from what exists.** A TIE already sees every `MDM_T02` and routes to every system.

**Costs:**

- **Subscriptions must be managed:** who may subscribe to what, and what happens when a subscriber is unavailable.
- **An anemic event is only a prompt.** The recipient still has to fetch the document or data.

## Known uses

- NHS England's Multicast Notification Service (MNS), a national broker for events such as new documents and
  patient changes.
- TIEs extended to send `MDM_T01` notifications to EPRs and shared care records.
- The topics and subscriptions of the [Regional Orchestration Exchange](06-RegionalOrchestrationExchange.md).

## Related patterns

- [Trust Integration Engine](01-TrustIntegrationEngine.md): the broker is often an extension of it.
- [Document Registry and Repository](02-DocumentRegistryAndRepository.md): where the recipient fetches the document.
- [Regional Orchestration Exchange](06-RegionalOrchestrationExchange.md): grows from the TIE and the broker.
- Handbook: [Chapter 8, Publish-Subscribe Channel](../08-EventNotifications.md#11-publish-subscribe-channel-every-subscriber-gets-the-event)
  and [Chapter 9, Subscriptions](../09-DirectoryServicesAndRouting.md#subscriptions-the-receiver-decides).

- **Next: [Health Information Exchange](05-HealthInformationExchange.md).**

## Further reading

- NHS England, [Interoperability Handbook](https://www.england.nhs.uk/wp-content/uploads/2017/03/interoperabilty-handbk.pdf) (2015), section 4: architecture patterns to support interoperability
- IHE, [DSUB](https://profiles.ihe.net/ITI/TF/Volume1/ch-26.html) and [DSUBm](https://profiles.ihe.net/ITI/DSUBm/)
- Gregor Hohpe and Bobby Woolf, [Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html)
- Alistair Cockburn, [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)

See [the journey](index.md#the-journey-evolved-not-designed) for how this pattern fits with the others, and what comes next.
