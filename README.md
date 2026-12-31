# Design Patterns in Python

A runnable catalog of **48 design patterns** in modern, typed Python: all 23 Gang of Four
patterns plus the architectural, resilience and distributed-systems patterns used in today's
services (CQRS, Event Sourcing, Saga, Circuit Breaker, Transactional Outbox, ...).

Every pattern is one self-contained module with:

- a docstring describing the pattern's intent and how the example maps onto it,
- a small, realistic example (orders, payments, documents, ...) instead of `Foo`/`Bar`,
- a `demo()` function you can run from the command line,
- tests in [`tests/`](tests) that check the behaviour the pattern exists for.

The code uses only the standard library. Brokers, databases and remote services are simulated
in-process, so every demo is deterministic and runs offline.

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

design-patterns list                       # every pattern, grouped by category
design-patterns list --category resilience
design-patterns run circuit_breaker        # run one demo
design-patterns run --all                  # run every demo
python -m design_patterns run saga-orchestration
```

Example:

```text
$ design-patterns run circuit_breaker
=== Circuit Breaker (Resilience) ===
t=0 call 1: ConnectionError [closed]
t=0 call 2: ConnectionError [open]
t=0 call 3: CircuitOpenError [open]
t=11 trial: stock=42 [closed]
t=11 call: stock=42 [closed]
```

## Catalog

### GoF creational (5)

| Pattern | Run | What the demo shows |
| --- | --- | --- |
| [Abstract Factory](src/design_patterns/creational/abstract_factory.py) | `abstract_factory` | Create families of related objects without naming their concrete classes. |
| [Builder](src/design_patterns/creational/builder.py) | `builder` | Construct a complex object step by step and separate construction from representation. |
| [Factory Method](src/design_patterns/creational/factory_method.py) | `factory_method` | Let subclasses decide which concrete product a creator instantiates. |
| [Prototype](src/design_patterns/creational/prototype.py) | `prototype` | Create new objects by cloning a configured prototype instance. |
| [Singleton](src/design_patterns/creational/singleton.py) | `singleton` | Guarantee a class has one shared instance with a global access point. |

### GoF structural (7)

| Pattern | Run | What the demo shows |
| --- | --- | --- |
| [Adapter](src/design_patterns/structural/adapter.py) | `adapter` | Convert one interface into another that clients expect. |
| [Bridge](src/design_patterns/structural/bridge.py) | `bridge` | Split an abstraction from its implementation so both vary independently. |
| [Composite](src/design_patterns/structural/composite.py) | `composite` | Treat individual objects and trees of objects through one interface. |
| [Decorator](src/design_patterns/structural/decorator.py) | `decorator` | Attach responsibilities to an object dynamically by wrapping it. |
| [Facade](src/design_patterns/structural/facade.py) | `facade` | Offer one simple interface over a complex subsystem. |
| [Flyweight](src/design_patterns/structural/flyweight.py) | `flyweight` | Share intrinsic state to support large numbers of fine-grained objects. |
| [Proxy](src/design_patterns/structural/proxy.py) | `proxy` | Stand in for another object to control access, add caching or load lazily. |

### GoF behavioral (11)

| Pattern | Run | What the demo shows |
| --- | --- | --- |
| [Chain of Responsibility](src/design_patterns/behavioral/chain_of_responsibility.py) | `chain_of_responsibility` | Pass a request along a chain of handlers until one handles it. |
| [Command](src/design_patterns/behavioral/command.py) | `command` | Turn a request into an object to queue, log or undo it. |
| [Interpreter](src/design_patterns/behavioral/interpreter.py) | `interpreter` | Represent a grammar as classes and evaluate sentences in it. |
| [Iterator](src/design_patterns/behavioral/iterator.py) | `iterator` | Traverse a collection without exposing its internal structure. |
| [Mediator](src/design_patterns/behavioral/mediator.py) | `mediator` | Centralise communication between objects so they don't refer to each other. |
| [Memento](src/design_patterns/behavioral/memento.py) | `memento` | Capture and restore an object's state without breaking encapsulation. |
| [Observer](src/design_patterns/behavioral/observer.py) | `observer` | Notify dependents automatically when a subject's state changes. |
| [State](src/design_patterns/behavioral/state.py) | `state` | Change an object's behaviour when its internal state changes. |
| [Strategy](src/design_patterns/behavioral/strategy.py) | `strategy` | Make a family of algorithms interchangeable at runtime. |
| [Template Method](src/design_patterns/behavioral/template_method.py) | `template_method` | Define an algorithm's skeleton and let subclasses fill in steps. |
| [Visitor](src/design_patterns/behavioral/visitor.py) | `visitor` | Add operations to an object structure without changing its classes. |

### Architectural & enterprise (10)

| Pattern | Run | What the demo shows |
| --- | --- | --- |
| [Repository](src/design_patterns/architectural/repository.py) | `repository` | Mediate between the domain and data mapping with a collection-like interface. |
| [Unit of Work](src/design_patterns/architectural/unit_of_work.py) | `unit_of_work` | Track changes in a business transaction and commit them atomically. |
| [Specification](src/design_patterns/architectural/specification.py) | `specification` | Encapsulate composable business rules as predicate objects. |
| [Dependency Injection](src/design_patterns/architectural/dependency_injection.py) | `dependency_injection` | Supply an object's collaborators from outside instead of creating them inside. |
| [CQRS](src/design_patterns/architectural/cqrs.py) | `cqrs` | Separate the write model (commands) from the read model (queries). |
| [Event Sourcing](src/design_patterns/architectural/event_sourcing.py) | `event_sourcing` | Store state as an append-only sequence of events and rebuild it by replay. |
| [Publish-Subscribe](src/design_patterns/architectural/publish_subscribe.py) | `publish_subscribe` | Decouple message senders from receivers through topics on a broker. |
| [Model-View-Controller](src/design_patterns/architectural/mvc.py) | `mvc` | Split an application into model, view and controller responsibilities. |
| [Null Object](src/design_patterns/architectural/null_object.py) | `null_object` | Replace None checks with an object that does nothing. |
| [Object Pool](src/design_patterns/architectural/object_pool.py) | `object_pool` | Reuse expensive objects from a bounded pool instead of recreating them. |

### Resilience (6)

| Pattern | Run | What the demo shows |
| --- | --- | --- |
| [Circuit Breaker](src/design_patterns/resilience/circuit_breaker.py) | `circuit_breaker` | Stop calling a failing dependency and let it recover before trying again. |
| [Retry with Backoff](src/design_patterns/resilience/retry.py) | `retry` | Retry transient failures with exponential backoff and jitter. |
| [Bulkhead](src/design_patterns/resilience/bulkhead.py) | `bulkhead` | Isolate resources per dependency so one overload can't sink the rest. |
| [Timeout and Fallback](src/design_patterns/resilience/timeout.py) | `timeout` | Bound how long a call may take and fall back when it doesn't finish. |
| [Rate Limiter](src/design_patterns/resilience/rate_limiter.py) | `rate_limiter` | Cap request throughput with a token bucket. |
| [Cache-Aside](src/design_patterns/resilience/cache_aside.py) | `cache_aside` | Load data into a cache on demand and invalidate it on writes. |

### Distributed systems & microservices (9)

| Pattern | Run | What the demo shows |
| --- | --- | --- |
| [Saga (Orchestration)](src/design_patterns/distributed/saga_orchestration.py) | `saga_orchestration` | Run a distributed transaction as local steps with compensations, driven centrally. |
| [Saga (Choreography)](src/design_patterns/distributed/saga_choreography.py) | `saga_choreography` | Run a distributed transaction as services reacting to each other's events. |
| [Transactional Outbox](src/design_patterns/distributed/transactional_outbox.py) | `transactional_outbox` | Write state and outgoing messages in one local transaction, then relay them. |
| [Idempotent Consumer](src/design_patterns/distributed/idempotent_consumer.py) | `idempotent_consumer` | Process at-least-once messages exactly once by deduplicating on message id. |
| [API Gateway](src/design_patterns/distributed/api_gateway.py) | `api_gateway` | Give clients one entry point that routes, authenticates and aggregates. |
| [Strangler Fig](src/design_patterns/distributed/strangler_fig.py) | `strangler_fig` | Migrate a legacy system incrementally by routing features to the new one. |
| [Anti-Corruption Layer](src/design_patterns/distributed/anti_corruption_layer.py) | `anti_corruption_layer` | Translate between a legacy model and your domain model at the boundary. |
| [Service Discovery](src/design_patterns/distributed/service_discovery.py) | `service_discovery` | Find healthy service instances through a registry and balance across them. |
| [Producer-Consumer](src/design_patterns/distributed/producer_consumer.py) | `producer_consumer` | Decouple producers from competing consumers with a bounded queue. |

## Project layout

```text
src/design_patterns/
  catalog.py        registry of every pattern (name, category, module, summary)
  cli.py            `design-patterns list | run`
  creational/       GoF creational patterns
  structural/       GoF structural patterns
  behavioral/       GoF behavioral patterns
  architectural/    enterprise and application architecture patterns
  resilience/       fault-tolerance patterns
  distributed/      microservice and messaging patterns
tests/              one test module per category
```

## Development

```bash
ruff check . && ruff format --check .   # lint and formatting
mypy                                    # strict type checking
pytest                                  # tests
```

CI runs the same checks plus every demo on Python 3.10 to 3.13.

### Adding a pattern

1. Add a module under the right category package with an intent docstring and a
   `demo() -> list[str]` function.
2. Register it in `CATALOG` in [`catalog.py`](src/design_patterns/catalog.py).
3. Add tests for its behaviour in the matching `tests/test_<category>.py`.
