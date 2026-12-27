"""An address in a domain reserved for tests and documentation (RFC 2606/6761) belongs to nobody."""

import pytest

from pbd.security.privacy import scan_text

RESERVED = ["shop.test", "a.b.test", "shop.invalid", "shop.example", "mail.example.com"]
REAL = ["shop.com", "contest.com", "test.com.br", "example.com.br", "myexample.com"]


@pytest.mark.parametrize("domain", RESERVED)
def test_a_reserved_domain_is_not_a_person(domain):
    assert scan_text(f"sign in as owner@{domain} today") == []


@pytest.mark.parametrize("domain", REAL)
def test_a_domain_that_only_looks_reserved_is_still_found(domain):
    # written with (at): this repository scans its own files
    found = scan_text(f"write to person(at){domain}".replace("(at)", "@"))
    assert [f.rule for f in found] == ["email_address"]
