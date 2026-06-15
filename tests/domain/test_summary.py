import pytest

from feed_summarize.domain.summary import Summary


class TestSummaryIsValueObject:
    def test_equal_when_fields_are_the_same(self):
        a = Summary(title="T", summary="S", url="https://example.com")
        b = Summary(title="T", summary="S", url="https://example.com")
        assert a == b

    def test_immutable(self):
        s = Summary(title="T", summary="S", url="https://example.com")
        with pytest.raises(Exception):
            s.title = "changed"
