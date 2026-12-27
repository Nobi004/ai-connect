"""Tests for formdesk.store (SQLite run-once save)."""

from formdesk import store


def test_save_twice_writes_once(env):
    record, already = store.save_claim_record("form-a", {"policy_number": "CL-100"})
    assert already is False
    assert record["fields"] == {"policy_number": "CL-100"}
    assert record["already_saved"] is False

    record2, already2 = store.save_claim_record("form-a", {"policy_number": "CL-999"})
    assert already2 is True
    assert record2["fields"] == {"policy_number": "CL-100"}  # original preserved
    assert record2["already_saved"] is True


def test_get_claim_record(env):
    assert store.get_claim_record("form-a") == {"form_id": "form-a", "exists": False}
    store.save_claim_record("form-a", {"amount": "100.00"})
    got = store.get_claim_record("form-a")
    assert got["exists"] is True
    assert got["fields"] == {"amount": "100.00"}
    assert got["form_id"] == "form-a"
