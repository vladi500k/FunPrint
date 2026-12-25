# Changelog

All notable changes to FunPrintBridge are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · [SemVer](https://semver.org/).

## [1.4.0] - 2026-12-25

### Added
- "Where to buy" section (README EN/BG + GitHub Pages EN/BG): a Flipkart listing for the
  FunPrint MX06 (printer + 5 paper rolls) with marketplace photos in `photos/marketplace/`
  (source and rights note in `photos/marketplace/README.md`).
- `scripts/make_promo_banner.py` - 384-dot promo banner with a QR code (segno) in English and
  Bulgarian: `photos/promo-banner.png`, `photos/promo-banner-bg.png`; printed on the MX06 itself
  (`python bridge.py --image photos\promo-banner.png`).
- FAQ entry "Where can I buy the FunPrint MX06 / FunPrint Mini?" (visible + JSON-LD FAQPage).
- `.shots` two-column photo grid in the site CSS.

## [1.3.0] - 2026-12-25

### Added
- Bilingual documentation site (GitHub Pages): EN (`docs/index.html`) + BG (`docs/bg/index.html`),
  SEO meta, Open Graph/Twitter cards, JSON-LD (`SoftwareApplication`, `FAQPage`), `sitemap.xml`,
  `robots.txt`, `.nojekyll`, 404 page.
- Bilingual README (English + Български) with architecture image, real print samples and FAQ.
- `scripts/make_docs_images.py` - generates all documentation images locally (no external photos):
  spec card, architecture diagram, print sample, console log, OG image.
- `tests/test_render.py` - PDF -> print rows regression test (no printer, no IrfanView needed).
- `scripts/irfanview_probe.py`, `scripts/inspect_probe.py`, `scripts/probe_preview.py`,
  `scripts/make_test_graphic.py` - offline print-setting probes.
- `install.ps1`: admin check, `-PrinterName`, `-SpoolDir`, `-Uninstall`, paired-device check.
- `CHANGELOG.md`, GitHub Actions CI, bug-report issue template.

### Fixed
- IrfanView / single-bitmap pages were resampled (thin lines turned into dots, 6992 rows instead of 8000):
  `bridge.native_page_image()` now extracts the embedded bitmap at native resolution (1:1 dots).
- Vector pages narrower than the print head are rendered clipped at the exact zoom
  (`MAX_RENDER_ZOOM = 16`) instead of being upscaled afterwards.
- Ghostscript no longer downsamples images (`-dDownsampleColorImages` / `-dColorImageResolution`
  removed), so embedded bitmaps keep their full height.

### Changed
- `prep_img()` crops to the exact content bbox (keeps the aspect ratio of narrow content).
- `Start_FunPrint.bat` uses `py -3`/`python`, `chcp 65001`, unbuffered output, resolves its own folder.

## [1.2.0] - 2026-12-25

### Added
- `active.lock` heartbeat so `watcher.pyw` never starts a second bridge while one is printing.
- Landscape heuristic only for real photos (`w > h * 1.2 and h >= 120`).
- E2E test report (Windows spool -> Ghostscript -> PyMuPDF -> BLE -> thermal paper).

### Fixed
- `UnicodeEncodeError` (cp1252) when stdout is redirected to a log file - UTF-8 reconfiguration.
- Cancelled/torn print jobs no longer block the spool file handling.

## [1.1.0] - 2026-12-25

### Added
- Continuous (endless) printing: multi-page stitching with `FPB_CONTINUOUS=1`,
  arbitrary-height strips streamed row by row (3000 rows ~ 37.5 cm verified).
- BLE detection via advertising UUID `0000af30-...` in addition to the name "MX06".

## [1.0.0] - 2026-12-25

### Added
- Initial public release: Windows PostScript printer bridge for the FunPrint MX06 / FunPrint Mini
  (58 mm BLE thermal printer), protocol `0x51 0x78`, CRC8, 384 dots, docs and tests.

[1.4.0]: https://github.com/vladi500k/FunPrint/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/vladi500k/FunPrint/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/vladi500k/FunPrint/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/vladi500k/FunPrint/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/vladi500k/FunPrint/releases/tag/v1.0.0
