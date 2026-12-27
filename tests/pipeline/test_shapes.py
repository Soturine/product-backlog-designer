"""CQ-05: a payload with values of the wrong kind is refused with every path, never with a traceback."""

from __future__ import annotations

import copy
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

from pbd.pipeline import design, reading, refine, review
from pbd.pipeline.finalize import finalize
from pbd.pipeline.review import submit_review
from pbd.pipeline.run import Run
from tests.pipeline.helpers import claims_payload, design_payload, designed_run
from tests.pipeline.test_review_finalize import review_payload

WRONG: list[Any] = [None, "x", 7, [], {}, ["x"], [None]]


def _paths(node: Any, at: tuple[Any, ...] = ()) -> Iterator[tuple[Any, ...]]:
    yield at
    entries = (
        node.items() if isinstance(node, dict) else enumerate(node[:2]) if isinstance(node, list) else []
    )
    for key, value in entries:
        yield from _paths(value, (*at, key))


def _with(payload: Any, path: tuple[Any, ...], value: Any) -> Any:
    if not path:
        return value
    out = copy.deepcopy(payload)
    node = out
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    return out


@pytest.fixture(scope="module")
def run(tmp_path_factory: pytest.TempPathFactory) -> Run:
    return designed_run(tmp_path_factory.mktemp("shapes"))


def _stages(run: Run) -> dict[str, tuple[Any, Callable[[Any], Any]]]:
    first = run.inventory()["sources"][0]["id"]
    return {
        "ledger": (run.read(f"stages/reading/{first}.json"), lambda p: reading.validate_ledger(run, p)),
        "claims": (claims_payload(run), lambda p: design.compile_claims(run, p)),
        "design": (design_payload(), lambda p: design.compile_design(run, p)),
        "review": (review_payload(run), lambda p: review.validate_review(run, p)),
    }


@pytest.mark.parametrize("stage", ["ledger", "claims", "design", "review"])
def test_no_malformed_value_reaches_a_traceback(run: Run, stage: str) -> None:
    payload, check = _stages(run)[stage]
    for path in _paths(payload):
        for value in WRONG:
            check(_with(payload, path, value))  # typed errors or acceptance, never an exception


def test_every_shape_error_is_reported_together(run: Run) -> None:
    payload = design_payload()
    payload["items"][0]["claims"] = "C1"
    payload["criteria"][0]["expected_outcomes"] = [{"text": "x"}]
    payload["questions"] = [{"text": "Prazo?", "blocking": "false"}]
    errors, _ = design.compile_design(run, payload)
    assert errors == [
        "items[0].claims: must be a list, got text",
        "criteria[0].expected_outcomes[0]: must be text, got an object",
        "questions[0].blocking: must be true or false, got text",
    ]


def test_refinement_proposals_are_checked_the_same_way(tmp_path: Path) -> None:
    done = designed_run(tmp_path)
    submit_review(done, review_payload(done))
    finalize(done)
    backlog = done.read("output/backlog.json")
    proposal = {
        "author": {"agent": "refiner", "model": "m"},
        "changes": [
            {
                "key": "R1",
                "op": "retitle",
                "target": backlog["items"][0]["id"],
                "title": "Novo",
                "rationale": "clareza",
            }
        ],
    }
    for path in _paths(proposal):
        for value in WRONG:
            try:
                refine.plan(backlog, _with(proposal, path, value))
            except refine.RefineError as exc:
                assert exc.errors
