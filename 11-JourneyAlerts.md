# Topic-Based Subscriptions: Journey Alerts

<div class="alert alert-danger" role="alert">
Draft chapter. This is for information and analysis purposes only and is not in active development.
</div>

A station announcement is for whoever happens to be on the platform. A
journey alert is different: you tell the railway which train you are
catching, and it texts you if it is delayed, changes platform or is
cancelled. You chose the train, you chose how to be told, and the railway
sends the same alert to everyone who asked about that train.

[Chapter 8: Events and Message Patterns](08-EventNotifications.md) set out the
events the diagnostic network should announce, and the words to use for
them. This chapter is about who hears each announcement, and how they ask
to.

Most people already know how this works from online shopping. Order
something and you are told when it is dispatched, when it is out for
delivery and when it has arrived. You didn't ask the shop to set up a route
for you: you ticked a box, and the shop sends the same updates to everyone
who did.

> **Railway analogy:** [Chapter 1: Station announcements](01-DiagnosticRailNetwork.md#station-announcements)

## Today: the RIE decides who hears what

Today the Regional Integration Engine (RIE) doesn't raise events from the
FHIR Repository. It distributes the **messages** that pass through it: each
message is stored on the way, and then routed in one of two ways, using the
patterns from [Chapter 9](09-DirectoryServicesAndRouting.md#3-content-based-router-one-inbound-channel-many-destinations).

**Orders and order status: a Content-Based Router.** Each order or order
status update goes to **one** destination, which the RIE picks from what the
message says: the receiving laboratory, the test, and the requesting
organisation and its ICB.

![As is: orders and order status, a Content-Based Router](images/alerts-content-router.svg)

**Reports and documents: a Recipient List.** A report goes to **every**
recipient its content calls for: the requesting Trust, the original order
placer of a sub-order or reflex order, a specialist diagnostic service,
a neighbouring Genomic Laboratory Hub (GLH), and the shared care records of
the patient's ICBs.

![As is: reports and documents, a Recipient List](images/alerts-recipient-list.svg)

This works, but **the rules belong to the RIE**. Each destination is a
production setting or a network `Endpoint`, changed by the integration team.
A receiver can't ask for the events it wants, so every new notification is
new RIE code and settings. And there is demand for more: a copy of orders
and reports for another region's management information (see the
[example below](#example-regional-management-information)) is the kind of
feed now being asked for.

## Publish-subscribe: the receiver asks

A [Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html)
turns this around. The publisher announces an event once, on a channel for
that kind of event, and the channel delivers **a copy to every subscriber**.
Each subscriber gets its copy once, and doesn't take it away from anyone
else. The publisher doesn't know, or need to know, who is listening, so a
new receiver is a new subscription, not a change to the publisher or to the
RIE.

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

### The RIE as a Dynamic Router

In the RIE, the subscriptions become the routing rules. A router whose
rules are set by the receivers, through a control channel, is a
[Dynamic Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DynamicRouter.html).
Events now come from changes in the FHIR Repository, whichever LIMS made
them, and each subscription names one of four output channels:

![Proposed: events from repository changes, a Dynamic Router with four output channels](images/alerts-dynamic-router.svg)

| Channel | What is sent | Supports | Example receivers |
|---|---|---|---|
| **V2/FHIR Message (Event)** | A `MessageHeader` and the resource that changed, as a FHIR Message or its HL7 v2 equivalent | `T01`, `O51` and `ADT` events | Today only a few Trusts (order complete, `ADT`); the RIE Content-Based Router |
| **V2/FHIR Message (Document)** | A full message carrying a document, or a command asking the receiver to act | Traditional document messaging: `O21`, `T02`, `R01` | Order Fillers, Trust EPRs, shared care records; NHS England GOMS (future); the RIE Content-Based Router |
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
For one that doesn't, such as an HL7 v2 interface, the RIE holds the
subscription on its behalf. To the topic, it is one more subscriber.

## Example: specimen tracking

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

[Chapter 10: Specimen Tracking](10-TrackingTheWagons.md) describes where
these events come from: a barcode scan at each handover, recorded as an IHE
Specimen Event Tracking (SET) event. Telling people about them takes three
steps.

### Step 1: the topics on offer

A topic is a list of the updates the network will send, as a shop lists the
delivery updates it sends. Each update is a change in the FHIR Repository,
and each matches an event code a laboratory system already knows. Of the
two example topics, Specimen Tracking uses the IHE SET codes `S41` to `S44`;
Order Status uses the order status update `OSU_O51`, which the RIE already
sends today for an order complete.

![The two example topics and the updates in each](images/alerts-topics.svg)

The full set of events is in
[Chapter 8: Existing events, and who triggers them](08-EventNotifications.md#existing-events-and-who-triggers-them).

### Step 2: subscribe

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
rules. No RIE code changes: the subscription *is* the routing rule.

![A subscriber creates a subscription](images/alerts-subscribe.svg)

### Step 3: be told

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

## Example: regional management information

A neighbouring Genomic Laboratory Hub (GLH) receives a copy of certain
orders and reports for patients in its region that were tested elsewhere,
so that it can see test volumes and turnaround times across its region. It needs to know *that* a test was ordered and reported, and when,
not the clinical result.

Today this feed is built into the RIE. The rules for which patients and
tests the GLH receives, and what is removed before the copy is sent, are in
RIE code, in three places. As a subscription, the same feed becomes a
request that the GLH makes and the network approves, in the same three steps.

**Step 1: the topics the GLH needs.** The GLH wants to know when a test is ordered
and when it is reported: the Order Placed and Report Issued topics, made
from the order (`O21`) and report (`R01`) messages the RIE already receives.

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

The next feed like this one is a new subscription, once agreed, not new RIE
code.

## What needs agreeing

- **What each subscriber may see.** Today, information governance is applied
  by removing content before a copy is sent. With subscriptions it is
  applied when the subscriber reads the data, so access control has to be
  able to say "order and report details, but not results" (see
  [Chapter 16](16-SecurityConsiderations.md#access-control-and-authorisation)).
  Until it can, the RIE can keep removing content and send the permitted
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
  support topic-based subscriptions itself, or the RIE has to provide them.
- **How it fits with MNS.** NHS England's
  [Multicast Notification Service](08-EventNotifications.md#the-national-public-address-system-mns)
  is the national equivalent. The network could publish to MNS as one more
  subscriber, and consume MNS events from GOMS as one more source.

## Further reading

- [Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/): [Publish-Subscribe Channel](https://www.enterpriseintegrationpatterns.com/patterns/messaging/PublishSubscribeChannel.html), [Dynamic Router](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DynamicRouter.html), [Durable Subscriber](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DurableSubscription.html)
- HL7 FHIR [SubscriptionTopic (R4B)](https://hl7.org/fhir/R4B/subscriptiontopic.html) and the [Subscriptions R5 Backport IG](https://build.fhir.org/ig/HL7/fhir-subscription-backport-ig/)
- [LIMS Synchronisation](https://github.com/nw-gmsa/nw-gmsa-use-cases/blob/main/LIMSSynchronisation.md): a use case for getting LIMS changes into the FHIR Repository, and raising events from it
- [Chapter 8: Events and Message Patterns](08-EventNotifications.md) and [Chapter 10: Specimen Tracking](10-TrackingTheWagons.md)
