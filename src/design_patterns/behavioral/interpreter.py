"""Interpreter.

Intent: given a language, define a representation for its grammar along with an interpreter
that uses the representation to interpret sentences in the language.

A tiny arithmetic language with variables. Grammar (recursive descent)::

    expr   := term (("+" | "-") term)*
    term   := factor (("*" | "/") factor)*
    factor := NUMBER | NAME | "(" expr ")"
"""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass

Context = dict[str, float]


class Expression(ABC):
    @abstractmethod
    def interpret(self, ctx: Context) -> float: ...


@dataclass(frozen=True)
class Number(Expression):
    value: float

    def interpret(self, ctx: Context) -> float:
        return self.value


@dataclass(frozen=True)
class Variable(Expression):
    name: str

    def interpret(self, ctx: Context) -> float:
        if self.name not in ctx:
            raise NameError(f"undefined variable {self.name!r}")
        return ctx[self.name]


@dataclass(frozen=True)
class BinaryOp(Expression):
    op: str
    left: Expression
    right: Expression

    def interpret(self, ctx: Context) -> float:
        a, b = self.left.interpret(ctx), self.right.interpret(ctx)
        if self.op == "+":
            return a + b
        if self.op == "-":
            return a - b
        if self.op == "*":
            return a * b
        return a / b


_TOKEN = re.compile(r"\s*(?:(\d+\.?\d*)|([A-Za-z_]\w*)|(.))")


class Parser:
    def __init__(self, source: str) -> None:
        self._tokens: list[str] = [
            m.group(0).strip() for m in _TOKEN.finditer(source) if m.group(0).strip()
        ]
        self._pos = 0

    def _peek(self) -> str | None:
        return self._tokens[self._pos] if self._pos < len(self._tokens) else None

    def _take(self) -> str:
        token = self._peek()
        if token is None:
            raise SyntaxError("unexpected end of input")
        self._pos += 1
        return token

    def parse(self) -> Expression:
        expr = self._expr()
        if self._peek() is not None:
            raise SyntaxError(f"unexpected token {self._peek()!r}")
        return expr

    def _expr(self) -> Expression:
        node = self._term()
        while self._peek() in ("+", "-"):
            node = BinaryOp(self._take(), node, self._term())
        return node

    def _term(self) -> Expression:
        node = self._factor()
        while self._peek() in ("*", "/"):
            node = BinaryOp(self._take(), node, self._factor())
        return node

    def _factor(self) -> Expression:
        token = self._take()
        if token == "(":
            node = self._expr()
            if self._take() != ")":
                raise SyntaxError("expected ')'")
            return node
        if token[0].isdigit():
            return Number(float(token))
        if token[0].isalpha() or token[0] == "_":
            return Variable(token)
        raise SyntaxError(f"unexpected token {token!r}")


def evaluate(source: str, ctx: Context | None = None) -> float:
    return Parser(source).parse().interpret(ctx or {})


def demo() -> list[str]:
    ctx = {"price": 40.0, "qty": 3.0, "discount": 0.25}
    expressions = ["1 + 2 * 3", "(1 + 2) * 3", "price * qty * (1 - discount)"]
    return [f"{src} = {evaluate(src, ctx):g}" for src in expressions]
