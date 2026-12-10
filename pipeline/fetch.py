"""Fetch German federal statutes from gesetze-im-internet.de (gii-toc.xml + xml.zip)."""

from __future__ import annotations

import concurrent.futures
import json
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

GII_TOC_URL = "https://www.gesetze-im-internet.de/gii-toc.xml"
USER_AGENT = "lean-german-law/0.1 (structural verification; +https://www.gesetze-im-internet.de)"

# Core German federal codes (Verfassungs-, Zivil-, Straf-, Verwaltungs-, Prozess-, Handels-, Steuerrecht)
CORE_SLUGS: tuple[str, ...] = (
    "gg",           # Grundgesetz
    "bverfgg",      # Bundesverfassungsgerichtsgesetz
    "bgb",          # Bürgerliches Gesetzbuch
    "bgbeg",        # Einführungsgesetz zum Bürgerlichen Gesetzbuche (EGBGB)
    "hgb",          # Handelsgesetzbuch
    "zpo",          # Zivilprozessordnung
    "gvg",          # Gerichtsverfassungsgesetz
    "stgb",         # Strafgesetzbuch
    "stpo",         # Strafprozessordnung
    "vwvfg",        # Verwaltungsverfahrensgesetz
    "vwgo",         # Verwaltungsgerichtsordnung
    "ao_1977",      # Abgabenordnung (AO)
    "estg",         # Einkommensteuergesetz (EStG)
    "gmbhg",        # GmbH-Gesetz
    "aktg",         # Aktiengesetz
    "inso",         # Insolvenzordnung
    "famfg",        # Gesetz über das Verfahren in Familiensachen
    "owig_1968",    # Ordnungswidrigkeitengesetz (OWiG)
    "sgb_1",        # SGB I - Allgemeiner Teil
    "sgb_10",       # SGB X - Sozialverwaltungsverfahren
)


@dataclass(frozen=True)
class TocEntry:
    slug: str
    title: str
    url: str


def _http_get(url: str, timeout: float = 30.0, retries: int = 3) -> bytes:
    https_url = url.replace("http://", "https://", 1)
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(https_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            last_err = err
            if attempt + 1 < retries:
                time.sleep(0.5 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {https_url} after {retries} attempts: {last_err}")


def _extract_slug(link: str) -> str:
    # Example: http://www.gesetze-im-internet.de/bgb/xml.zip -> bgb
    parts = [p for p in link.strip().split("/") if p]
    if len(parts) >= 2 and parts[-1].lower() == "xml.zip":
        return parts[-2]
    return parts[-1] if parts else ""


def fetch_toc(raw_dir: Path, refresh: bool = False) -> list[TocEntry]:
    """Download (or load cached) gii-toc.xml and return all catalog entries."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    toc_path = raw_dir / "gii-toc.xml"
    if refresh or not toc_path.exists():
        data = _http_get(GII_TOC_URL)
        toc_path.write_bytes(data)

    root = ET.fromstring(toc_path.read_bytes())
    entries: list[TocEntry] = []
    seen: set[str] = set()
    for item in root.findall("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        slug = _extract_slug(link)
        if not slug or slug in seen:
            continue
        seen.add(slug)
        entries.append(TocEntry(slug=slug, title=title, url=link.replace("http://", "https://", 1)))

    # Write convenient JSON cache of the TOC index
    (raw_dir / "toc_index.json").write_text(
        json.dumps([asdict(e) for e in entries], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return entries


def download_statutes(
    entries: Iterable[TocEntry],
    raw_dir: Path,
    *,
    refresh: bool = False,
    workers: int = 8,
) -> tuple[list[Path], list[tuple[str, str]]]:
    """Download xml.zip archives for the given TOC entries into raw_dir/zips/."""
    zip_dir = raw_dir / "zips"
    zip_dir.mkdir(parents=True, exist_ok=True)

    entry_list = list(entries)
    downloaded: list[Path] = []
    errors: list[tuple[str, str]] = []

    def _download_one(entry: TocEntry) -> tuple[str, Path | None, str | None]:
        dest = zip_dir / f"{entry.slug}.zip"
        if dest.exists() and not refresh and dest.stat().st_size > 0:
            return (entry.slug, dest, None)
        try:
            payload = _http_get(entry.url)
            dest.write_bytes(payload)
            return (entry.slug, dest, None)
        except Exception as exc:  # noqa: BLE001
            return (entry.slug, None, str(exc))

    total = len(entry_list)
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for slug, path, err in pool.map(_download_one, entry_list):
            done += 1
            if path is not None:
                downloaded.append(path)
            else:
                errors.append((slug, err or "unknown error"))
            if total >= 200 and (done % 500 == 0 or done == total):
                print(f"  [fetch] {done:,}/{total:,} processed (errors: {len(errors)})", flush=True)

    downloaded.sort()
    return downloaded, errors
