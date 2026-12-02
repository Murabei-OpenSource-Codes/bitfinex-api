# Changelog

All notable changes to this package are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/).
The version is the package tag produced by `build.sh` (beta tags on
branches other than `main`).

## [Unreleased]

## [0.0.3] - 2026-12-02

### Changed

- ``get_trade_candles`` — ``CANDLE_COLUMNS`` includes ``base_symbol`` and
  ``quote_symbol`` on every row.

## [0.0.2] - 2026-12-02

### Added

- ``BitfinexAPICandlesMixin.get_trade_candles`` — paginated trade ``/hist``
  with stall guard and ``CANDLE_COLUMNS`` contract.
- Config mixins: ``conf/pub:list:*``, ``conf/pub:map:*``, ``conf/pub:info:*``
  helpers returning pandas DataFrames.
- ``list_pair_with_info`` — pairs enriched with ``map_api_symbol_all``.
- ``TreatmentPairSymbols`` and ``PairSymbolsContract`` for pair parsing.
- Unit tests for HTTP error mapping (``tests/test__exceptions.py``).

### Changed

- ``BitfinexAPIRequestTreatment`` — typed errors, parsed JSON fallback
  payload.
- README — usage guide, expected DataFrame shapes, errors, and auth limits.
- Package and method docstrings aligned with auth and candle behaviour.

### Fixed

- ``BitfinexAPIRequestError.raise_by_code`` — safe fall-through on non-standard
  error JSON.
- Candle pagination — duplicate page append and cursor stall handling.

## [0.0.1] - 2026-11-27

### Added

- Initial package scaffold aligned with sibling crawler APIs.
- `BitfinexAPI` client with shared HTTP session, retries, and exceptions.
- Build, CI, and release tooling (`build.sh`, `pyproject_template.toml`).