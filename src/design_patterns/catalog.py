"""Registry of every pattern in the project.

Each pattern lives in its own module and exposes ``demo() -> list[str]``, which runs a small
scenario and returns the lines it would print. The CLI and the test-suite use this registry.
"""

from __future__ import annotations

import importlib
from collections.abc import Callable
from dataclasses import dataclass

CATEGORIES: tuple[str, ...] = (
    "Creational",
    "Structural",
    "Behavioral",
    "Architectural",
    "Resilience",
    "Distributed",
)


@dataclass(frozen=True)
class Pattern:
    slug: str
    name: str
    category: str
    module: str
    summary: str

    def run(self) -> list[str]:
        demo: Callable[[], list[str]] = importlib.import_module(self.module).demo
        return demo()


def _p(category: str, package: str, slug: str, name: str, summary: str) -> Pattern:
    return Pattern(slug, name, category, f"design_patterns.{package}.{slug}", summary)


CATALOG: tuple[Pattern, ...] = (
    # --- GoF: creational -------------------------------------------------------------------
    _p(
        "Creational",
        "creational",
        "abstract_factory",
        "Abstract Factory",
        "Create families of related objects without naming their concrete classes.",
    ),
    _p(
        "Creational",
        "creational",
        "builder",
        "Builder",
        "Construct a complex object step by step and separate construction from representation.",
    ),
    _p(
        "Creational",
        "creational",
        "factory_method",
        "Factory Method",
        "Let subclasses decide which concrete product a creator instantiates.",
    ),
    _p(
        "Creational",
        "creational",
        "prototype",
        "Prototype",
        "Create new objects by cloning a configured prototype instance.",
    ),
    _p(
        "Creational",
        "creational",
        "singleton",
        "Singleton",
        "Guarantee a class has one shared instance with a global access point.",
    ),
    # --- GoF: structural -------------------------------------------------------------------
    _p(
        "Structural",
        "structural",
        "adapter",
        "Adapter",
        "Convert one interface into another that clients expect.",
    ),
    _p(
        "Structural",
        "structural",
        "bridge",
        "Bridge",
        "Split an abstraction from its implementation so both vary independently.",
    ),
    _p(
        "Structural",
        "structural",
        "composite",
        "Composite",
        "Treat individual objects and trees of objects through one interface.",
    ),
    _p(
        "Structural",
        "structural",
        "decorator",
        "Decorator",
        "Attach responsibilities to an object dynamically by wrapping it.",
    ),
    _p(
        "Structural",
        "structural",
        "facade",
        "Facade",
        "Offer one simple interface over a complex subsystem.",
    ),
    _p(
        "Structural",
        "structural",
        "flyweight",
        "Flyweight",
        "Share intrinsic state to support large numbers of fine-grained objects.",
    ),
    _p(
        "Structural",
        "structural",
        "proxy",
        "Proxy",
        "Stand in for another object to control access, add caching or load lazily.",
    ),
    # --- GoF: behavioral -------------------------------------------------------------------
    _p(
        "Behavioral",
        "behavioral",
        "chain_of_responsibility",
        "Chain of Responsibility",
        "Pass a request along a chain of handlers until one handles it.",
    ),
    _p(
        "Behavioral",
        "behavioral",
        "command",
        "Command",
        "Turn a request into an object to queue, log or undo it.",
    ),
    _p(
        "Behavioral",
        "behavioral",
        "interpreter",
        "Interpreter",
        "Represent a grammar as classes and evaluate sentences in it.",
    ),
    _p(
        "Behavioral",
        "behavioral",
        "iterator",
        "Iterator",
        "Traverse a collection without exposing its internal structure.",
    ),
    _p(
        "Behavioral",
        "behavioral",
        "mediator",
        "Mediator",
        "Centralise communication between objects so they don't refer to each other.",
    ),
    _p(
        "Behavioral",
        "behavioral",
        "memento",
        "Memento",
        "Capture and restore an object's state without breaking encapsulation.",
    ),
    _p(
        "Behavioral",
        "behavioral",
        "observer",
        "Observer",
        "Notify dependents automatically when a subject's state changes.",
    ),
    _p(
        "Behavioral",
        "behavioral",
        "state",
        "State",
        "Change an object's behaviour when its internal state changes.",
    ),
    _p(
        "Behavioral",
        "behavioral",
        "strategy",
        "Strategy",
        "Make a family of algorithms interchangeable at runtime.",
    ),
    _p(
        "Behavioral",
        "behavioral",
        "template_method",
        "Template Method",
        "Define an algorithm's skeleton and let subclasses fill in steps.",
    ),
    _p(
        "Behavioral",
        "behavioral",
        "visitor",
        "Visitor",
        "Add operations to an object structure without changing its classes.",
    ),
    # --- Architectural / enterprise --------------------------------------------------------
    _p(
        "Architectural",
        "architectural",
        "repository",
        "Repository",
        "Mediate between the domain and data mapping with a collection-like interface.",
    ),
    _p(
        "Architectural",
        "architectural",
        "unit_of_work",
        "Unit of Work",
        "Track changes in a business transaction and commit them atomically.",
    ),
    _p(
        "Architectural",
        "architectural",
        "specification",
        "Specification",
        "Encapsulate composable business rules as predicate objects.",
    ),
    _p(
        "Architectural",
        "architectural",
        "dependency_injection",
        "Dependency Injection",
        "Supply an object's collaborators from outside instead of creating them inside.",
    ),
    _p(
        "Architectural",
        "architectural",
        "cqrs",
        "CQRS",
        "Separate the write model (commands) from the read model (queries).",
    ),
    _p(
        "Architectural",
        "architectural",
        "event_sourcing",
        "Event Sourcing",
        "Store state as an append-only sequence of events and rebuild it by replay.",
    ),
    _p(
        "Architectural",
        "architectural",
        "publish_subscribe",
        "Publish-Subscribe",
        "Decouple message senders from receivers through topics on a broker.",
    ),
    _p(
        "Architectural",
        "architectural",
        "mvc",
        "Model-View-Controller",
        "Split an application into model, view and controller responsibilities.",
    ),
    _p(
        "Architectural",
        "architectural",
        "null_object",
        "Null Object",
        "Replace None checks with an object that does nothing.",
    ),
    _p(
        "Architectural",
        "architectural",
        "object_pool",
        "Object Pool",
        "Reuse expensive objects from a bounded pool instead of recreating them.",
    ),
    # --- Resilience / cloud ----------------------------------------------------------------
    _p(
        "Resilience",
        "resilience",
        "circuit_breaker",
        "Circuit Breaker",
        "Stop calling a failing dependency and let it recover before trying again.",
    ),
    _p(
        "Resilience",
        "resilience",
        "retry",
        "Retry with Backoff",
        "Retry transient failures with exponential backoff and jitter.",
    ),
    _p(
        "Resilience",
        "resilience",
        "bulkhead",
        "Bulkhead",
        "Isolate resources per dependency so one overload can't sink the rest.",
    ),
    _p(
        "Resilience",
        "resilience",
        "timeout",
        "Timeout and Fallback",
        "Bound how long a call may take and fall back when it doesn't finish.",
    ),
    _p(
        "Resilience",
        "resilience",
        "rate_limiter",
        "Rate Limiter",
        "Cap request throughput with a token bucket.",
    ),
    _p(
        "Resilience",
        "resilience",
        "cache_aside",
        "Cache-Aside",
        "Load data into a cache on demand and invalidate it on writes.",
    ),
    # --- Distributed / microservices -------------------------------------------------------
    _p(
        "Distributed",
        "distributed",
        "saga_orchestration",
        "Saga (Orchestration)",
        "Run a distributed transaction as local steps with compensations, driven centrally.",
    ),
    _p(
        "Distributed",
        "distributed",
        "saga_choreography",
        "Saga (Choreography)",
        "Run a distributed transaction as services reacting to each other's events.",
    ),
    _p(
        "Distributed",
        "distributed",
        "transactional_outbox",
        "Transactional Outbox",
        "Write state and outgoing messages in one local transaction, then relay them.",
    ),
    _p(
        "Distributed",
        "distributed",
        "idempotent_consumer",
        "Idempotent Consumer",
        "Process at-least-once messages exactly once by deduplicating on message id.",
    ),
    _p(
        "Distributed",
        "distributed",
        "api_gateway",
        "API Gateway",
        "Give clients one entry point that routes, authenticates and aggregates.",
    ),
    _p(
        "Distributed",
        "distributed",
        "strangler_fig",
        "Strangler Fig",
        "Migrate a legacy system incrementally by routing features to the new one.",
    ),
    _p(
        "Distributed",
        "distributed",
        "anti_corruption_layer",
        "Anti-Corruption Layer",
        "Translate between a legacy model and your domain model at the boundary.",
    ),
    _p(
        "Distributed",
        "distributed",
        "service_discovery",
        "Service Discovery",
        "Find healthy service instances through a registry and balance across them.",
    ),
    _p(
        "Distributed",
        "distributed",
        "producer_consumer",
        "Producer-Consumer",
        "Decouple producers from competing consumers with a bounded queue.",
    ),
)


def find(slug: str) -> Pattern:
    key = slug.strip().lower().replace("-", "_").replace(" ", "_")
    for pattern in CATALOG:
        if pattern.slug == key:
            return pattern
    raise KeyError(f"unknown pattern {slug!r}; run 'design-patterns list' to see them all")
