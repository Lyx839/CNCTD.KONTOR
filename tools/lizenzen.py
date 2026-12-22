"""Sammelt die Lizenztexte aller Fremdbausteine der gebauten CNCTD.KONTOR.

Aufruf (aus build.bat, nach PyInstaller):  python tools/lizenzen.py

Liest aus den PyInstaller-Listen, was WIRKLICH im Paket steckt, und schreibt
dist/CNCTD.KONTOR/THIRD_PARTY_NOTICES.txt samt Ordner Lizenzen/. Bricht ab, wenn
ein Lizenztext fehlt, eine Datei nicht zugeordnet ist oder etwas im Paket liegt,
das nicht weitergegeben werden darf.
"""

from __future__ import annotations

import ast
import importlib.metadata as md
import re
import shutil
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
DIST = WURZEL / "dist" / "CNCTD.KONTOR"
INTERN = DIST / "_internal"
BAU = WURZEL / "build" / "CNCTD.KONTOR"
TEXTE = WURZEL / "installer" / "lizenztexte"
ZIEL = DIST / "Lizenzen"

# Qt Virtual Keyboard: frei nur unter GPL. DarkGarden: GPL-Schrift aus reportlab.
# Der Rest sind Laufzeitdaten von KONTOR (Geschaeftsdaten!).
VERBOTEN = re.compile(r"virtualkeyboard|ffmpeg|DarkGarden|\.(db|db-journal|sqlite3?|log)$|(^|/)(setuptools|pkg_resources)/", re.I)
LAUFZEIT = re.compile(r"^(_\w+|pyexpat|select|unicodedata|winsound)\.pyd$|^(python3(\d\d)?|libcrypto-\d|libssl-\d|libffi-8"
                      r"|sqlite3|vcruntime140(_1)?|msvcp140(_\w+)?|ucrtbase|api-ms-win-.*)\.dll$", re.I)


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def paket_module() -> set[str]:
    """Oberste Modulnamen aus PYZ- und COLLECT-Liste."""
    namen: set[str] = set()

    def sammle(x: object) -> None:
        if isinstance(x, tuple) and len(x) == 3 and all(isinstance(i, str) or i is None for i in x):
            namen.add(re.split(r"[.\\/]", x[0] or "")[0])
        elif isinstance(x, (list, tuple)):
            for i in x:
                sammle(i)

    for liste in ("PYZ-00.toc", "COLLECT-00.toc"):
        sammle(ast.literal_eval((BAU / liste).read_text(encoding="utf-8")))
    return namen


def texte_von(d: md.Distribution) -> list[Path]:
    treffer = []
    for f in d.files or []:
        s = str(f).replace("\\", "/")
        if re.search(r"(licen[sc]es?|copying|notices?)[^/]*$", s, re.I) or "/licenses/" in s:
            p = Path(d.locate_file(f))
            if p.is_file() and p.suffix not in (".py", ".pyc", ".pyi") and not re.search("Commercial|DarkGarden", p.name):
                treffer.append(p)
    return treffer


def lizenz_von(d: md.Distribution) -> str:
    m = d.metadata
    if m.get("License-Expression"):
        return m["License-Expression"]
    klassen = [c.split("::")[-1].strip() for c in m.get_all("Classifier") or [] if c.startswith("License ::")]
    klassen = [k for k in klassen if k != "OSI Approved"]
    return " / ".join(klassen) or (m.get("License") or "siehe Lizenztext").splitlines()[0][:80]


def main() -> int:
    fehler: list[str] = []
    shutil.rmtree(ZIEL, ignore_errors=True)
    if (DIST / "data").exists():
        fehler.append("Ordner 'data' (Geschaeftsdaten) liegt im Paket")
    dateien = [p.relative_to(INTERN).as_posix() for p in INTERN.rglob("*") if p.is_file()]
    fehler += [f"darf nicht ins Paket: {f}" for f in dateien if VERBOTEN.search(f)]
    ZIEL.mkdir(parents=True)

    zeilen = ["CNCTD.KONTOR - Hinweise zu Fremdbausteinen", "=" * 42, "",
              "CNCTD.KONTOR enthaelt freie Software anderer Urheber. Fuer jeden Baustein gilt",
              "seine eigene Lizenz. Die vollstaendigen Texte liegen im Ordner 'Lizenzen'.", "",
              "Qt und PySide6 (LGPL-3.0) liegen unveraendert als eigene DLL-Dateien im Ordner",
              "'_internal\\PySide6'. Sie duerfen diese Dateien durch eine eigene, passende",
              "Fassung ersetzen und das Programm dafuer untersuchen (Reverse Engineering).", "",
              "PYTHON-PAKETE", "-------------"]

    zuordnung = md.packages_distributions()
    pakete = {norm(n): n for m in paket_module() for n in zuordnung.get(m, [])}
    if "setuptools" in pakete:
        fehler.append("darf nicht ins Paket: setuptools")
    for schluessel in sorted(pakete):
        d = md.distribution(pakete[schluessel])
        name, lizenz = d.metadata["Name"], lizenz_von(d)
        if schluessel.startswith(("pyside6", "shiboken6")):
            lizenz = "LGPL-3.0-only (gewaehlt)"
            quellen = [TEXTE / "LGPL-3.0-only.txt", TEXTE / "GPL-3.0-only.txt"]
        else:
            quellen = texte_von(d)
        if not quellen or not all(q.is_file() for q in quellen):
            fehler.append(f"kein Lizenztext: {name}")
            continue
        ordner = ZIEL / name
        ordner.mkdir(exist_ok=True)
        for i, q in enumerate(quellen):
            ziel = ordner / q.name
            if ziel.exists():
                ziel = ordner / f"{i}_{q.name}"
            shutil.copyfile(q, ziel)
        zeilen.append(f"{name} {d.version}  |  {lizenz}  |  https://pypi.org/project/{name}/{d.version}/")

    qt = sorted((TEXTE / "Qt6").glob("*.txt"))
    if not qt:
        fehler.append("Lizenztexte der Fremdteile von Qt fehlen")
    shutil.copytree(TEXTE / "Qt6", ZIEL / "Qt6-Fremdteile")

    erlaubt = {m.lower() for m, n in zuordnung.items() if any(norm(x) in pakete for x in n)}
    for f in dateien:
        if not re.search(r"\.(dll|pyd|exe|woff2?|ttf|otf|pfb)$", f, re.I):
            continue
        if not LAUFZEIT.match(f) and f.split("/")[0].split(".")[0].lower() not in erlaubt:
            fehler.append(f"Datei nicht zugeordnet: {f}")

    (ZIEL / "Python").mkdir()
    shutil.copyfile(Path(sys.base_prefix) / "LICENSE.txt", ZIEL / "Python" / "LICENSE.txt")
    (ZIEL / "PyInstaller").mkdir()
    shutil.copyfile(texte_von(md.distribution("pyinstaller"))[0], ZIEL / "PyInstaller" / "COPYING.txt")
    qt_version = md.version("PySide6-Essentials")
    zeilen += ["", "LAUFZEIT", "--------",
               f"Qt {qt_version}  |  LGPL-3.0-only  |  https://download.qt.io/official_releases/qt/",
               f"PySide6 {qt_version} Quelltext  |  https://download.qt.io/official_releases/QtForPython/",
               "   Fremdteile von Qt: Lizenzen\\Qt6-Fremdteile",
               "Mesa (opengl32sw.dll, falls vorhanden)  |  MIT  |  https://www.mesa3d.org",
               f"Python {sys.version.split()[0]}  |  PSF-2.0 (Text nennt auch OpenSSL, libffi, bzip2, zlib)",
               "SQLite  |  Public Domain  |  https://www.sqlite.org",
               "Microsoft Visual C++ Runtime  |  Microsoft-Laufzeit (Weitergabe mit Programmen erlaubt)",
               "PyInstaller-Startprogramm  |  GPL-2.0 mit Ausnahme fuer gebaute Programme"]

    (DIST / "THIRD_PARTY_NOTICES.txt").write_text("\n".join(zeilen) + "\n", encoding="utf-8-sig")
    shutil.copyfile(WURZEL / "LICENSE", DIST / "LICENSE.txt")
    print(f"{len(pakete)} Python-Pakete, {len(dateien)} Dateien geprueft")
    for f in fehler:
        print("FEHLER:", f)
    return 1 if fehler else 0


if __name__ == "__main__":
    raise SystemExit(main())
