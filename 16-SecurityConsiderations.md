# Security Considerations

<div class="alert alert-danger" role="alert">
Draft chapter. This is for information and analysis purposes only and is not in active development.
</div>

A railway carries valuable freight, so it isn't open to anyone who walks onto
the platform. Wagons are locked, passengers show a ticket at the barrier, the
guard checks that the ticket is valid for this train, and a record is kept of
what went where.

The diagnostic network carries patient data, so it needs the same: encrypt
what travels, know who is asking, check what they are allowed to see, and keep
a record of every request. This chapter is an overview of the
[NW GMSA API Security](https://nw-gmsa.github.io/en/api-security.html) page,
which holds the detail.

| Railway | Diagnostic network |
|---|---|
| Locked wagons | Encryption in transit (TLS) |
| Too many passengers, platform closed | Rate limiting |
| Ticket barrier | Identification and authentication |
| The guard checking the ticket is valid for this train | Access control and authorisation (OAuth2, scopes) |
| The station log | Audit logging (FHIR `AuditEvent`, IHE BALP) |
| A passenger's wish not to be carried on some lines | Patient consent |
| Wagons built to an inspected specification | Data security: conformance to the IG and the standards it follows |

## Two layers of checks

Every request passes through two layers before it reaches the data:

- The **API gateway**: encryption, rate limiting, and identification and
  authentication.
- The **data platform**: access control and authorisation, audit logging,
  patient consent and data security, in front of the FHIR repository.

```mermaid
flowchart LR
    C(("Data consumer")) -->|"request"| ENC
    subgraph GW ["API gateway"]
        ENC["Encryption"] --> RATE["Rate limiting"] --> ID["Identification and<br/>authentication"]
    end
    subgraph DP ["Data platform"]
        AUTH["Access control and<br/>authorisation"] --> AUD["Audit logging"] --> CON["Patient consent"] --> REPO[("FHIR repository")]
    end
    ID --> AUTH
```

Each check can turn the request away, with a different answer:

| Check fails | Response |
|---|---|
| Rate limiting: too many requests | `503 Service Unavailable` |
| Identification and authentication: caller not known | `401 Unauthorized` |
| Access control and authorisation: caller not allowed | `403 Forbidden` |

## The API gateway

### Encryption

| | Requirement |
|---|---|
| Protocol | TLS 1.3 minimum. TLS 1.0, 1.1 and SSL are forbidden |
| Cipher | `TLS_AES_256_GCM_SHA384` |
| Mutual authentication | Often required. Client certificates must be issued by NHS England's DIR team, chain to the Spine SubCA and RootCA, and not be expired or revoked. NHS England API Management recommends signed JWT authentication instead |
| Content | GZIP compression and chunked transfer encoding must be supported |

### Rate limiting

Still being elaborated.

### Identification and authentication

At present only **system-to-system** identification is supported, using
OAuth2 client credentials: the Trust integration engine identifies itself,
not the person using it. User identification would use NHS England's
services:

- **Practitioners**: [CIS2 Authentication](https://digital.nhs.uk/services/care-identity-service/applications-and-services/cis2-authentication)
- **Patients**: [NHS login](https://digital.nhs.uk/services/nhs-login)

## The data platform

### Access control and authorisation

Authorisation follows [IHE Internet User Authorization (IUA)](https://profiles.ihe.net/ITI/IUA/index.html),
using the OAuth2 `client_credentials` grant only, for now. The authorisation
server is hosted on the regional engine, which maintains the clients for the
whole region. Any Trust integration engine can be the client, the resource
server, or both.

```mermaid
sequenceDiagram
    participant Client as Client<br/>(Trust integration engine)
    participant Server as Authorisation server<br/>(regional engine)
    participant Resource as Resource server<br/>(Trust integration engine)

    opt Discover the server
        Client ->> Server: Metadata request (ITI-103)
    end
    Client ->> Server: Get access token (ITI-71)<br/>client_credentials, scope system/*.*
    Server -->> Client: Access token
    Client ->> Resource: Request, with Bearer access token
    Resource ->> Server: Introspect token (ITI-102)
    Server -->> Resource: Valid or invalid
    Resource -->> Client: Response, or 403 Forbidden
```

The resource server **must** check every token with Introspect Token
(ITI-102) and reject invalid tokens.

**Scopes** say what each kind of caller can do, following
[SMART App Launch scopes](https://build.fhir.org/ig/HL7/smart-app-launch/scopes-and-launch-context.html):

| Caller | Authentication | Scope | Grants |
|---|---|---|---|
| Patient or citizen | NHS login (user restricted) | `patient/*.rs` | Read and search their own records |
| Practitioner | CIS2 (user restricted) | `user/*.cruds` | Read and write what the user can access |
| System | OAuth2 client credentials (application restricted) | `system/*.*` | Read and write any resource |

NHS England API Management does not currently support detailed JWT access
tokens; see [NHS England security and authorisation](https://digital.nhs.uk/developer/guides-and-documentation/security-and-authorisation).

### Audit logging

Every request is recorded as a FHIR `AuditEvent`, following
[IHE Basic Audit Log Patterns (BALP)](https://profiles.ihe.net/ITI/BALP/volume-1.html).
Audit creators record events in an audit repository (ITI-20), and audit
consumers retrieve them (ITI-81).

In the Regional Orchestration Exchange, a
[Wire Tap](06-ImplementationPatterns.md#12-wire-tap-an-audit-record-of-every-exchange)
copies every message exchange and API query to an audit creator, which
records it in the audit repository. NHS Trust TIEs could do the same, and
IHE XDS shared care records already audit their transactions with IHE ATNA.

This is the station log. Like the
[telegraph](23-MonitoringNetworkPerformance.md#the-telegraph-watching-the-network),
it records what happened on the network, but its purpose is accountability:
who looked at which patient's data, when, and from where.

### Patient consent

Still being elaborated, based on
[IHE Privacy Consent on FHIR (PCF)](https://profiles.ihe.net/ITI/PCF/volume-1.html).

### Data security

Every interaction must conform to the NW GMSA Implementation Guide, which in
turn follows the HL7 Europe Laboratory Report and Base IGs (EHDS), the NHS Data
Dictionary, HL7 UK Core (DAPB4020) and, when published, the NHS England
Canonical Data Model for the Single Patient Record. Conformance is checked by
validation; see [Data Security - FHIR Validator Setup](https://nw-gmsa.github.io/en/DataSecurity.html),
including its
[data security considerations](https://nw-gmsa.github.io/en/DataSecurity.html#data-security-considerations)
for keeping patient data local while validating.

## Open questions

1. When should user-restricted access (CIS2 and NHS login) be added alongside
   system-to-system access, and should the regional engine pass the user's
   identity through to the resource server?
2. `system/*.*` grants every resource. Should system clients be given narrower
   scopes, for example by resource type or by the organisations they serve?
3. How should patient consent be recorded and enforced across the region, and
   should it follow IHE PCF?
4. What rate limits should apply, and should they differ for Trusts, national
   services and analytic consumers?

## Further reading

- [NW GMSA API Security](https://nw-gmsa.github.io/en/api-security.html): the full detail behind this chapter
- [NHS England: keep your software secure](https://digital.nhs.uk/developer/guides-and-documentation/security-and-authorisation/keep-your-software-secure)
- [IHE IUA](https://profiles.ihe.net/ITI/IUA/index.html), [IHE BALP](https://profiles.ihe.net/ITI/BALP/volume-1.html) and [IHE PCF](https://profiles.ihe.net/ITI/PCF/volume-1.html)
- [SMART App Launch: scopes and launch context](https://build.fhir.org/ig/HL7/smart-app-launch/scopes-and-launch-context.html)
- [Data Security - FHIR Validator Setup](https://nw-gmsa.github.io/en/DataSecurity.html)
