# Test coverage of the full v5 Qwen API test set on train-ticket-aitest

**257 scenarios, 1,033 requests** (the earlier 97 scenarios, unchanged, plus 160 new ones).

## Summary

- **Reproduction:** all 1,033 HTTP statuses match the team's result file (892 passed, 141 not).
- **Reachability:** the tests ran **534 of the 655 methods (81.5%)** that can be reached through the public API routes.
- **Branches:** inside those 655 methods they took **337 of 1,286 branch outcomes (26.2%)**. The tests get into most methods but take few of the paths inside them.
- **Over the whole code base:** 534 of 1,705 methods (31.3%) and 338 of 3,786 branch outcomes (8.9%).

## Reachability

### Three ways to count what is reachable

| Denominator | Methods run | Share |
|---|---|---|
| All controller, service and repository methods | 534 of 1,705 | 31.3% |
| Reachable in the static call graph from any controller | 533 of 914 | 58.3% |
| **Reachable through the public API routes** | **534 of 655** | **81.5%** |

The third measure is new. The second one counts copies of code that requests to the public API never go to:

- The gateway sends each `/api/v1/...` path to the **first** route that matches. For example, station requests go to the contacts service, so `ts-station-service` (88 methods) receives no traffic.
- Services call each other through the gateway, and each service's `ServiceResolverImpl` redirects service names (station to contacts, order to preserve, and so on).

The new measure follows both (`tools/reachability_routing.py`). Calls inside one service still come from the static analyzer.

### Reachable through the public routes, by layer

| Layer | Run | Reachable | Share |
|---|---|---|---|
| Controller | 232 | 258 | 89.9% |
| Service | 238 | 316 | 75.3% |
| Repository | 64 | 81 | 79.0% |
| **Total** | **534** | **655** | **81.5%** |

Repository operations in the same graph: retrieve 60 of 70, create/update (`save`) 20 of 23, delete 7 of 16.

### The reachability graph and what was observed

| In the reachable graph | Total | Observed at run time |
|---|---|---|
| Methods | 655 | 534 (81.5%) |
| Call links | 769 | 477 (62.0%) |
| Call links between services | 121 | 49 (40.5%) |

### By service

| Service | Methods: run / reachable | Branch outcomes in reachable methods |
|---|---|---|
| ts-admin-service | 38 / 42 (90.5%) | none |
| ts-assurance-service | 12 / 19 (63.2%) | 31.2% |
| ts-auth-service | 13 / 14 (92.9%) | 50.0% |
| ts-cancel-service | 9 / 13 (69.2%) | 10.0% |
| ts-config-service | 14 / 14 (100%) | 53.6% |
| ts-consign-service | 22 / 26 (84.6%) | 36.4% |
| ts-contacts-service | 39 / 41 (95.1%) | 54.8% |
| ts-delivery-service | 38 / 39 (97.4%) | 40.8% |
| ts-food-service | 40 / 53 (75.5%) | 19.3% |
| ts-notification-service | 8 / 27 (29.6%) | 1.1% |
| ts-order-related-service | 19 / 22 (86.4%) | 34.6% |
| ts-order-service | 29 / 38 (76.3%) | 10.9% |
| ts-preserve-service | 58 / 72 (80.6%) | 19.9% |
| ts-price-service | 14 / 16 (87.5%) | 37.5% |
| ts-rebook-service | 95 / 121 (78.5%) | 26.8% |
| ts-route-service | 30 / 35 (85.7%) | 31.2% |
| ts-security-service | 31 / 32 (96.9%) | 57.7% |
| ts-station-service | receives no requests | none |
| ts-travel-service | 6 / 11 (54.5%) | 8.3% |
| ts-user-service | 19 / 20 (95.0%) | 62.5% |

### Reachable but not covered

**121 methods** did not run (26 controller, 78 service, 17 repository), and **377 lines** in methods that did run have a branch never taken. All are listed in `reachable_not_covered.csv`. Its last column says whether a row is where something first stops or follows from an earlier row. It is filled in automatically and is not a manual judgement.

### How the reachability model was checked

- No method that ran, in this set or any earlier one, is marked unreachable.
- All 364 calls between services found in the source match an endpoint.
- Routing matches what happened for all 1,033 requests: 1,021 agree with `servedBy` in the team's file. The other 12 are `executeservice` sub-paths, listed there as the consign service; the traces show the route service handled them.
- 49 of the 51 calls between services seen at run time are in the model. The other 2 are not HTTP calls made by the code (a RabbitMQ message and the JWT filter).

## Comparison with the earlier 97 scenarios

| Measure | 97 scenarios | 257 scenarios |
|---|---|---|
| Requests | 393 | 1,033 |
| Method, reachable through public routes (of 655) | 281 (42.9%) | **534 (81.5%)** |
| Method, controller + service + repository (of 1,705) | 281 (16.5%) | 534 (31.3%) |
| Method, all methods the tracing can record (of 2,360) | 304 (12.9%) | 564 (23.9%) |
| Method, reachable from any controller, static (of 914) | 280 (30.6%) | 533 (58.3%) |
| Method, behind the controllers the tests reached | 280 / 410 (68.3%) | 533 / 687 (77.6%) |
| Controller methods (of 363) | 106 (29.2%) | 232 (63.9%) |
| Path, static call edges (of 2,311) | 289 (12.5%) | 541 (23.4%) |
| Path, call edges between services (of 217) | 14 (6.5%) | 28 (12.9%) |
| Path, static call chains (of 2,036) | 105 (5.2%) | 251 (12.3%) |
| Entities that have a repository (of 92) | 21 (22.8%) | 25 (27.2%) |
| Branch outcomes (of 3,786) | 167 (4.4%) | 338 (8.9%) |
| Decisions reached (of 1,660) | 134 | 258 |
| ... of those, both sides taken | 14 (10%) | 37 (14%) |

The 257 run ran every method the 97 scenarios ran.

## Data entities and database operations

Tables touched by real SQL statements:

| Operation | 97 scenarios | 257 scenarios |
|---|---|---|
| Read (`SELECT`) | 22 | 28 |
| Create (`INSERT`) | 13 | 19 |
| Update (`UPDATE`) | 3 | 4 |
| Delete (`DELETE`) | 3 | 4 |

Only 4 requests removed any row: `DELETE` on a price (admin), `DELETE` on an auth user (admin), and `PUT /api/v1/userservice/users` as admin and as anonymous.

## Test findings

- **Allowed requests that reach a controller:** 484 of 579 (84%). **29 of 257 scenarios reach no controller with any role.**
- **Success status, failed operation:** by the team's file, 179 requests returned 200 with `status 0` in the body. This is likely one reason branch coverage stays low.
- **The 141 not-passed cases:** 96 never reach a controller and 45 do. By the team's causes: 83 bad test data, 27 the scenario disagrees with the service's rule, 23 unclear (empty 403), 7 system issues, 1 real authorization hole (`failing_cases.csv`).
- **Wrongly allowed (8, all returned 200 and ran controller code):**
  - anonymous on 5 station endpoints, including `DELETE /api/v1/stationservice/stations/{id}` (no row was removed: the id did not exist);
  - `ROLE_USER` on 3 `executeservice` endpoints.
  - 2 of the 8 are `welcome` endpoints.
- **Flagged downstream inconsistencies:** of 20 over-permissive cases, 18 were refused (403) and 2 returned 200. All 3 under-permissive cases and the 1 policy exposure returned 403.

## Corrections to the earlier report

- It gave the station service's 0% as "the gateway has no business methods". The real reason is that station requests are served by the contacts service.
- Its "reachable from any endpoint" figure counts copies that the public routes never lead to. It is kept above for comparison.

## What was run

- **System:** `cloudhubs/train-ticket-aitest` at `a84716f160`, runner `cloudhubs/aitest-scripts` at `c85885e898`, full telemetry stack on the Azure VM.
- **One run** on a fresh database, in the order in `../run-order.txt` (the earlier sets were each run twice).
- **Traces:** 1,033 of 1,033 found. No controller or service method that JaCoCo saw run is missing from the traces.

## Limits

- Reachability is read from the code, so some methods counted as reachable may be impossible to trigger.
- The public-route measure is new and has not been reviewed by anyone else yet.
- The static analyzer's graph misses some calls that happen at run time (61 of 607 links seen in this run are not in the reachability graph).
- The 1,050 methods outside the public routes are not dead code: the gateway also exposes `/<service-name>/...` paths. 897 of them have a same-named `Class.method` that is reachable (names compared, not code).
- Branch coverage counts everything a service ran in the window, including runner logins.
- One system version, one VM.

## Files

| File | Content |
|---|---|
| `per_service.csv` | Methods, reachability, branches and entities per service |
| `per_scenario.csv` | What each scenario ran |
| `failing_cases.csv` | The 141 not-passed cases and what they ran |
| `reachable_not_covered.csv` | Methods not run and lines with missed branches |
| `branches.txt` | Branch coverage details |
| `reachability.txt` | Output of the reachability and CRUD scripts |
| `v5_all257_coverage_results.pdf` | This report as a PDF |
