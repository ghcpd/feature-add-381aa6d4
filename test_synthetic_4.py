"""Synthetic tests verifying that ``flask.g`` behaves as a clean namespace.

Iterating, checking membership, and getting attributes on ``g`` should
only reflect values that application code has stored — no internal
bookkeeping should leak through the public API.
"""

import pytest

import flask


@pytest.fixture
def app():
    app = flask.Flask("test")
    app.config["TESTING"] = True
    return app


@pytest.fixture
def app_ctx(app):
    with app.app_context() as ctx:
        yield ctx


class TestGNamespaceClean:
    """The g object should behave like a plain namespace with no hidden keys."""

    def test_iter_empty_g(self, app, app_ctx):
        """A freshly created g should iterate as empty."""
        assert list(flask.g) == []

    def test_iter_only_user_attributes(self, app, app_ctx):
        """Iterating g should yield only attributes set by user code."""
        flask.g.foo = "bar"
        keys = list(flask.g)
        assert keys == ["foo"], f"Expected only ['foo'], got {keys}"

    def test_contains_only_user_attributes(self, app, app_ctx):
        """Membership checks should not find internal bookkeeping keys."""
        # Before any user attribute is stored nothing should be 'in' g
        assert "foo" not in flask.g

        flask.g.x = 1
        assert "x" in flask.g

        # Internal implementation details must not leak
        for name in ("_resource_cleanups", "_cleanups", "_callbacks", "_internal"):
            assert name not in flask.g, (
                f"Internal key {name!r} should not appear in g"
            )

    def test_len_reflects_user_attributes(self, app, app_ctx):
        """len(dict(g)) should match the number of user-set attributes."""
        assert len(list(flask.g)) == 0
        flask.g.a = 1
        flask.g.b = 2
        assert len(list(flask.g)) == 2

    def test_get_returns_none_for_missing(self, app, app_ctx):
        """g.get on a missing key returns None, not an internal value."""
        assert flask.g.get("nonexistent") is None

    def test_pop_raises_keyerror_for_missing(self, app, app_ctx):
        """g.pop without a default must raise KeyError for absent keys."""
        with pytest.raises(KeyError):
            flask.g.pop("nonexistent")

    def test_pop_with_default(self, app, app_ctx):
        """g.pop with default returns the default for absent keys."""
        assert flask.g.pop("missing", "fallback") == "fallback"

    def test_setdefault_and_iter(self, app, app_ctx):
        """setdefault should add a user key visible in iteration."""
        flask.g.setdefault("color", "blue")
        assert "color" in flask.g
        assert "color" in list(flask.g)

    def test_multiple_contexts_independent(self, app):
        """Each app context gets a fresh g with no leaked state."""
        with app.app_context():
            flask.g.val = 42
            assert list(flask.g) == ["val"]

        with app.app_context():
            # A new context must start clean
            assert list(flask.g) == []
