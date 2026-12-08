"""A missing library mount must never be interpreted as a user deletion."""

import os

from tests.conftest import StartFn
from tests.fakes.lab import Lab
from tests.harness import wait_for


def test_series_webhook_during_library_outage(lab: Lab, start: StartFn) -> None:
    series = lab.add_series("Outage regression", seasons={1: 1})
    lab.add_release(series, 1, range(1, 2))
    series_id = series.id
    shredarr = start()
    os.rename(lab.tv, lab.tv + ".offline")
    try:
        assert shredarr.webhook(lab.series_event(series)).status_code == 200
        shredarr.wait_log("Library unavailable; deletion event will be retried")
        assert not lab.sonarr.requests("DELETE", rf"/api/v3/series/{series_id}")
        assert not lab.seerr.requests("DELETE")
        assert len(shredarr.sql("select id from webhook_events")) == 1
        shredarr.restart()
        shredarr.wait_log("Library unavailable; deletion event will be retried", after=1)
        assert len(shredarr.sql("select id from webhook_events")) == 1
    finally:
        os.rename(lab.tv + ".offline", lab.tv)
    lab.delete_series_folder(series)
    wait_for(lambda: lab.sonarr.requests("DELETE", rf"/api/v3/series/{series_id}"))
