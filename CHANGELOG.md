# Changelog

All notable changes to this project are documented in this file. From 3.0.0
onwards it is maintained by [release-please](https://github.com/googleapis/release-please)
from [Conventional Commits](https://www.conventionalcommits.org/).

## [3.0.5](https://github.com/antoniopaya22/go-rest-template/compare/v3.0.4...v3.0.5) (2026-12-29)


### Bug Fixes

* **auth:** revoke refresh tokens reliably under parallel requests ([#45](https://github.com/antoniopaya22/go-rest-template/issues/45)) ([f6ef6c8](https://github.com/antoniopaya22/go-rest-template/commit/f6ef6c8e0513e30f3c6895c280f94ce82223e0d3))

## [3.0.4](https://github.com/antoniopaya22/go-rest-template/compare/v3.0.3...v3.0.4) (2026-12-23)


### Bug Fixes

* **database:** answer 400 when PostgreSQL cannot store a text ([#38](https://github.com/antoniopaya22/go-rest-template/issues/38)) ([781d05d](https://github.com/antoniopaya22/go-rest-template/commit/781d05d279e7db5c89d79ae025354db012ab8b80))
* **middleware:** send the Allow header with a 405 ([#39](https://github.com/antoniopaya22/go-rest-template/issues/39)) ([5a55a01](https://github.com/antoniopaya22/go-rest-template/commit/5a55a01c421e9c833a2057e6fd4a07f54a9d1304))

## [3.0.3](https://github.com/antoniopaya22/go-rest-template/compare/v3.0.2...v3.0.3) (2026-12-22)


### Documentation

* document PostgreSQL without bundled deployment tools ([#31](https://github.com/antoniopaya22/go-rest-template/issues/31)) ([00aa06d](https://github.com/antoniopaya22/go-rest-template/commit/00aa06d47361ea612fd49d0a4e731a255354a009))

## [3.0.2](https://github.com/antoniopaya22/go-rest-template/compare/v3.0.1...v3.0.2) (2026-12-18)


### Bug Fixes

* **deps:** bump golang.org/x/net to v0.64.0 for GO-2026-7051 ([#29](https://github.com/antoniopaya22/go-rest-template/issues/29)) ([5d5493f](https://github.com/antoniopaya22/go-rest-template/commit/5d5493f7fcf0bd3fbfb409421b828c10e24c66c7))


### Documentation

* add pkg.go.dev badge and pin the coverage badge to main ([#18](https://github.com/antoniopaya22/go-rest-template/issues/18)) ([4fb0722](https://github.com/antoniopaya22/go-rest-template/commit/4fb07225dd71f446728fa6c51529963eb834a3b8))
* compare a local and a team project generated from v3.0.1 ([#28](https://github.com/antoniopaya22/go-rest-template/issues/28)) ([d950e0f](https://github.com/antoniopaya22/go-rest-template/commit/d950e0f86c527586a062956b065c9820122e6c40))
* state the CI scope as the nine generated variants ([#27](https://github.com/antoniopaya22/go-rest-template/issues/27)) ([5b58c9d](https://github.com/antoniopaya22/go-rest-template/commit/5b58c9da6a5724892bcbf3f5dc9f350c893dc69b))

## [3.0.1](https://github.com/antoniopaya22/go-rest-template/compare/v3.0.0...v3.0.1) (2026-11-23)


### Bug Fixes

* add the /v3 suffix to the module path ([#16](https://github.com/antoniopaya22/go-rest-template/issues/16)) ([b4bec0f](https://github.com/antoniopaya22/go-rest-template/commit/b4bec0f7272271f62091df778146ec12b6692428))

## [3.0.0](https://github.com/antoniopaya22/go-rest-template/compare/2.0.1...v3.0.0) (2026-11-16)


### ⚠ BREAKING CHANGES

* the HTTP API, the configuration variables and the database schema are not compatible with 2.x. See the migration guide.

### Features

* add the init tool and the resource generator ([122950b](https://github.com/antoniopaya22/go-rest-template/commit/122950b5bdc0fd6d91046eff68686228fbddaac9))
* rewrite the core around feature packages ([4247ac9](https://github.com/antoniopaya22/go-rest-template/commit/4247ac902b601918f446a293a019359f803fc6b4))


### Bug Fixes

* repair the Docker build and harden CI ([#12](https://github.com/antoniopaya22/go-rest-template/issues/12)) ([f06c837](https://github.com/antoniopaya22/go-rest-template/commit/f06c8378298dfb31f440b00a537a53d9bc850efe))
* return timestamps in UTC on every database driver ([b586f75](https://github.com/antoniopaya22/go-rest-template/commit/b586f752f82a04ac194f29101c549879178cbcca))


### Documentation

* add the project website ([0979ef7](https://github.com/antoniopaya22/go-rest-template/commit/0979ef7303b2a7a07ef1f093b19f4a8d72546300))
* rewrite the README for v3 and seed the changelog ([2fe3065](https://github.com/antoniopaya22/go-rest-template/commit/2fe306587f868f400f5a24dc7ca9e489fad741f8))

## 2.0.1 (2026-10-13)

Security release.

### Security

- The client IP is no longer taken from `X-Forwarded-For` or `X-Real-IP` headers that a client can forge ([GHSA-3fxj-6jh8-hvhx](https://github.com/advisories/GHSA-3fxj-6jh8-hvhx)). It comes from the TCP peer by default, or from the entry added by your own proxies when `HTTP_TRUSTED_PROXIES` is set.
- Direct dependencies with known vulnerabilities (chi, kin-openapi, pgx, x/text, x/crypto, x/sys) are upgraded.

### Tooling

- CI runs `govulncheck`. CodeQL, OpenSSF Scorecard and grouped Dependabot updates are enabled.

## 2.0.0 (2026-10-13)

A complete rewrite on modern Go: chi, `slog`, an OpenAPI 3.1 contract with
request and response validation, JWT authentication, PostgreSQL with SQLite
for local development, health endpoints and Prometheus metrics.

### Breaking changes

- Gin is replaced by chi; the HTTP layer, the project layout and the configuration are new.
- The module path is `github.com/antoniopaya22/go-rest-template`.

## 1.0.0 (2020-09-11)

The original Gin-based template.
