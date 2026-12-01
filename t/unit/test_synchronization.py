from unittest.mock import Mock

import pytest

from vine.promises import promise
from vine.synchronization import barrier


class test_barrier:

    def setup_method(self):
        self.m1, self.m2, self.m3 = Mock(), Mock(), Mock()
        self.ps = [promise(self.m1), promise(self.m2), promise(self.m3)]

    def test_evaluate(self):
        x = barrier(self.ps)
        x()
        assert not x.ready
        x()
        assert not x.ready
        x.add(promise())
        x()
        assert not x.ready
        x()
        assert x.ready
        x()
        x()

        with pytest.raises(ValueError):
            x.add(promise())

    def test_reverse(self):
        callback = Mock()
        x = barrier(self.ps, callback=promise(callback))
        for p in self.ps:
            p()
        assert x.ready
        callback.assert_called_with()

    def test_fires_when_promises_already_fulfilled(self):
        for p in self.ps:
            p()
        callback = Mock()
        x = barrier(self.ps, callback=promise(callback))
        assert x.ready
        callback.assert_called_once_with()

    def test_finalize_marks_ready_and_fires_once(self):
        callback = Mock()
        x = barrier()
        x.then(promise(callback))
        p = promise()
        x.add(p)
        p()
        assert not x.ready
        x.finalize()
        assert x.ready
        x.finalize()
        x()
        callback.assert_called_once_with()

    def test_cancel(self):
        x = barrier(self.ps)
        x.cancel()
        for p in self.ps:
            p()
        x.add(promise())
        x.throw(KeyError())
        assert not x.ready

    def test_throw(self):
        x = barrier(self.ps)
        with pytest.raises(KeyError):
            x.throw(KeyError(10))
