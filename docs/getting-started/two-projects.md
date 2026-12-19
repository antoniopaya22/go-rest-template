# Two projects from the same version

What does the init tool leave behind? This page generates two projects from the same
release, one for a single developer and one for a team, and records what each one keeps,
what it deletes and whether it passes `make check`. Every number below comes from the
commands on this page, run the same way on both projects. A third example shows what
the PostgreSQL project looks like with its optional deployment tools removed.

| | Local project | Team project |
|---|---|---|
| Template version | `v3.0.1` | `v3.0.1` |
| Database | SQLite | PostgreSQL |
| Example resource | removed, and the resource generator with it | kept |
| Metrics and tracing | removed | kept |
| Compose and Helm | removed, because both assume PostgreSQL | kept |

## Generate them

Each project starts from a fresh copy of the tag. The init tool deletes files, so never
run it twice on the same copy.

```sh
git clone --branch v3.0.1 --depth 1 https://github.com/antoniopaya22/go-rest-template notes
git clone --branch v3.0.1 --depth 1 https://github.com/antoniopaya22/go-rest-template billing
```

=== "Local project"

    ```sh
    cd notes
    go run ./tools/init -yes -module example.com/acme/notes \
      -db sqlite -example=false -metrics=false -tracing=false
    ```

    ```text
    notes is ready.

      module   example.com/acme/notes
      kept     dev container, rate limiting, sqlite
      removed  example resource, helm chart, metrics, observability stack, postgres, tracing

    Deleted 25 files and directories (template machinery and the options turned off).
    ```

=== "Team project"

    ```sh
    cd billing
    go run ./tools/init -yes -module example.com/acme/billing -db postgres
    ```

    ```text
    billing is ready.

      module   example.com/acme/billing
      kept     dev container, example resource, helm chart, metrics, observability stack, postgres, rate limiting, tracing
      removed  sqlite

    Deleted 17 files and directories (template machinery and the options turned off).
    ```

You did not ask the local project to drop Compose and Helm. `-db sqlite` removes them,
because both deploy PostgreSQL. The observability profile goes too: it needs PostgreSQL,
metrics and tracing. See [Create your project](create-your-project.md#options) for every
rule.

## What is left

Counted with `find`, `wc -l` and the `require` block of `go.mod`, on each project right
after the init tool ran.

| | Template `v3.0.1` | Team project | Local project |
|---|---:|---:|---:|
| Files | 154 | 97 | 67 |
| Go files | 54 | 52 | 44 |
| Lines of Go | 7,010 | 6,154 | 5,207 |
| Direct dependencies | 15 | 14 | 9 |
| Lines in `go.sum` | 192 | 164 | 109 |

Directories the local project has and the team project does not, and the other way round:

| Only in the team project | Only in the local project |
|---|---|
| `deployments/compose.yaml` | `migrations/sqlite` |
| `deployments/helm` | |
| `deployments/observability` | |
| `internal/tasks` | |
| `migrations/postgres` | |
| `tools/scaffold` | |

Direct dependencies only the team project needs: `github.com/jackc/pgx/v5`,
`github.com/prometheus/client_golang` and four OpenTelemetry modules
(`otel`, `otel/sdk`, `otlptracehttp`, `otelhttp`). The local project needs
`modernc.org/sqlite` instead.

## PostgreSQL with your own deployment tooling

This variant keeps PostgreSQL and the example resource, but leaves out the Helm
chart, observability stack and dev container. Start from a fresh copy of
`v3.0.2`; the first two examples above were measured on `v3.0.1`.

```sh
git clone --branch v3.0.2 --depth 1 https://github.com/antoniopaya22/go-rest-template orders
cd orders
go run ./tools/init -yes -module example.com/acme/orders -db postgres \
  -helm=false -observability=false -devcontainer=false
```

```text
orders is ready.

  module   example.com/acme/orders
  kept     example resource, metrics, postgres, rate limiting, tracing
  removed  dev container, helm chart, observability stack, sqlite

Deleted 20 files and directories (template machinery and the options turned off).
```

`deployments/compose.yaml` stays, with the API and PostgreSQL services and
`orders` as the default project and database name. The Prometheus, Grafana and
Tempo services are removed. Metrics and tracing support remain in the API;
tracing is off by default. If you enable tracing, supply your own collector
endpoint because the generated stack no longer runs Tempo.

`make compose-up` and `make compose-down` still manage the two-service stack.
`make obs-up` is removed, along with the Helm chart and dev container.
`make resource` is still available because the example was kept.

`make check` passed with `TEST_POSTGRES_DSN` pointing to PostgreSQL 17.7.
To repeat the check, start PostgreSQL and export the variable as shown in the
[testing guide](../guides/testing.md#databases).

## Add a resource to the team project

The team project kept the `tasks` example, so it can clone it into a new resource:

```sh
make resource name=invoice
```

```text
Created the invoices resource:
  internal/invoices/api_test.go
  internal/invoices/handler.go
  internal/invoices/repository.go
  internal/invoices/service.go
  internal/invoices/invoice.go
  migrations/postgres/00003_invoices.sql

Updated api/openapi.yaml, internal/app/app.go and internal/app/routes.go.
```

The local project cannot do this: `make resource` copies `internal/tasks`, which
`-example=false` deleted. If you might want the generator later, keep the example and
delete `internal/tasks` by hand after your first resource exists.

## Check them

```sh
make check   # tidy, vet, golangci-lint, go test -race
```

| | Result | Notes |
|---|---|---|
| Local project | passed | Tests run on SQLite. |
| Team project, with the `invoices` resource | passed | Run with `TEST_POSTGRES_DSN` set to a PostgreSQL 17 container. |

The team project has no SQLite to fall back on. Without `TEST_POSTGRES_DSN`, 11 of its
tests are skipped rather than failed; with it, none are. Set the variable before trusting
a green run, as the [testing guide](../guides/testing.md) explains.

CI runs the same kind of check on nine variants on every change, through `make test-init`.
This page shows two of them in detail; it does not replace that check.
