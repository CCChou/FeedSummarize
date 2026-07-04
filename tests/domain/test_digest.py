import pytest

from feed_summarize.domain.digest import Digest, KeyPoint


class TestDigest:
    def test_equal_when_fields_are_the_same(self):
        kp = KeyPoint(title="T", description="D", sources=("Feed|Title|https://x.com",))
        a = Digest(overall_summary="S", key_points=(kp,), watch_worthy="W")
        b = Digest(overall_summary="S", key_points=(kp,), watch_worthy="W")
        assert a == b

    def test_immutable(self):
        kp = KeyPoint(title="T", description="D", sources=())
        d = Digest(overall_summary="S", key_points=(kp,), watch_worthy="W")
        with pytest.raises(Exception):
            d.overall_summary = "changed"

    def test_key_point_immutable(self):
        kp = KeyPoint(title="T", description="D", sources=())
        with pytest.raises(Exception):
            kp.title = "changed"
