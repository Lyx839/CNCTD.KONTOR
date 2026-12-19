"""Datenorte von STOCK müssen nach der Umbenennung erhalten bleiben."""
from cnctd_stock import paths


def test_stock_profile(tmp_path, monkeypatch):
    monkeypatch.delenv("CNCTD_STOCK_DATA_DIR")
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setattr(paths, "_is_writable", lambda _: False)
    assert paths._resolve_data_dir() == tmp_path / "CNCTD.STOCK"
    assert paths.DB_PATH.name == "cnctd_stock.db"


def test_portable_and_override(tmp_path, monkeypatch):
    monkeypatch.delenv("CNCTD_STOCK_DATA_DIR")
    monkeypatch.setattr(paths, "app_dir", lambda: tmp_path)
    assert paths._resolve_data_dir() == tmp_path / "data"
    monkeypatch.setenv("CNCTD_STOCK_DATA_DIR", str(tmp_path / "mandant"))
    assert paths._resolve_data_dir() == tmp_path / "mandant"
