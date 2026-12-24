"""A tool pinned to a version (`tool@v8.30.0`) is not an e-mail address: no address ends in a number."""

import pytest

from pbd.security.privacy import scan_text


@pytest.mark.parametrize(
    "text",
    [
        "go run example.test/tool/v8@v8.30.0",
        "corepack pnpm@10.1.0 install",
        "npx some-tool@1.2.3",
        "image@2.0.0-rc1",
    ],
)
def test_a_pinned_version_is_not_an_address(text):
    assert scan_text(text) == []


@pytest.mark.parametrize(
    "text",
    [
        "write to person(at)shop.com.br",
        "person(at)xn--exmpla-xta.xn--p1ai",
        "person(at)v8.tools",
        "person(at)shop.com.",
        "person(at)shop.com.5",
        "tool@1.2.3 by person(at)shop.com",
    ],
)
def test_an_address_is_still_found(text):
    # written with (at): this repository scans its own files
    assert [f.rule for f in scan_text(text.replace("(at)", "@"))] == ["email_address"]
