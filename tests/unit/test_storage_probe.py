from __future__ import annotations

from types import SimpleNamespace

from shredarr.services.library import Library


def test_backend_read_failure_blocks_cleanup(tmp_path, monkeypatch):
    library = object.__new__(Library)
    library.roots_complete = True
    library.root_dirs = lambda: [str(tmp_path)]
    sentinel = tmp_path / "ready"
    sentinel.write_bytes(b"ready")
    monkeypatch.setenv("SHREDARR_STORAGE_SENTINEL", str(sentinel))
    monkeypatch.setenv("SHREDARR_STORAGE_REMOTE", "media-crypt:ready")
    monkeypatch.setattr("shredarr.services.library.subprocess.run", lambda *a, **k: SimpleNamespace(returncode=1))
    assert not library.roots_readable()
    monkeypatch.setattr("shredarr.services.library.subprocess.run", lambda *a, **k: SimpleNamespace(returncode=0))
    assert library.roots_readable()
    sentinel.unlink()
    assert not library.roots_readable()
