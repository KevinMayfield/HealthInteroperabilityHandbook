# Health Infrastructure Patterns

*A companion book to the [Health Interoperability Handbook](../00-Introduction.md)*

The handbook describes how orders, reports and results move between NHS organisations. This book describes the
infrastructure they move on: the engines, registries, repositories and services that NHS Trusts, regions and
national programmes build, buy and run.

Each pattern names a type of infrastructure and describes it in the same way:

| Section | What it covers |
|---|---|
| **Context** | Where the pattern is found, and what is around it |
| **Problem** | What it solves |
| **Solution** | What it is, in terms of established patterns such as the [Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com/) and IHE profiles |
| **Structure** | A diagram, drawn as a [hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/) where that helps: the core in the middle, and the ports and adapters that connect it to other systems |
| **Typical flows** | The messages or interactions that go in and come out |
| **Consequences** | What it gives you, and what it costs |
| **Known uses** and **related patterns** | Where it is in use, and which patterns it leads to |

## Patterns

| # | Pattern | Summary |
|---|---|---|
| 1 | [Trust Integration Engine](01-TrustIntegrationEngine.md) | A Message Broker with a Message Store, routing and translation, joining a Trust's systems over HL7 v2 point-to-point channels |
| 2 | IHE XDS: Cross-Enterprise Document Sharing (to follow) | Documents shared through a registry and repositories, instead of pushed as copies to every system |
