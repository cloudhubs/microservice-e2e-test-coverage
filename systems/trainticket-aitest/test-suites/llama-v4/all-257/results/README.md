# Test coverage of the full v4 Llama 3.1 8B API test set on train-ticket-aitest

**257 scenarios, 1,028 requests**: the same 257 scenarios as the Qwen v5 set, with tests written by Llama 3.1 8B.

## Summary

- **Reproduction:** all 1,028 HTTP statuses match the team's result file (913 passed, 115 not).
- **Reachability:** the tests ran **555 of the 655 methods (84.7%)** that can be reached through the public API routes. The Qwen set ran 534 (81.5%).
- **Branches:** inside those 655 methods they took **345 of 1,286 branch outcomes (26.8%)**. As with Qwen, the tests get into most methods but take few of the paths inside them.
- **Over the whole code base:** 555 of 1,705 methods (32.6%) and 346 of 3,786 branch outcomes (9.1%).
- **Llama and Qwen together** ran 558 of the 655 reachable methods (85.2%), only 3 more than Llama alone.

## Reachability graph

### Three ways to count what is reachable

| Denominator | Methods run | Share |
|---|---|---|
| All controller, service and repository methods | 555 of 1,705 | 32.6% |
| Reachable in the static call graph from any controller | 554 of 914 | 60.6% |
| **Reachable through the public API routes** | **555 of 655** | **84.7%** |

The third measure follows the gateway's route list (first match wins) and each service's `ServiceResolverImpl` redirects (`tools/reachability_routing.py`). The second one counts copies of code that requests to the public API never go to. For example, station requests are served by the contacts service, so `ts-station-service` (88 methods) receives no traffic. Calls inside one service still come from the static analyzer.

### Reachable through the public routes, by layer

| Layer | Run | Reachable | Share |
|---|---|---|---|
| Controller | 240 | 258 | 93.0% |
| Service | 248 | 316 | 78.5% |
| Repository | 67 | 81 | 82.7% |
| **Total** | **555** | **655** | **84.7%** |

Repository operations in the same graph: retrieve 62 of 70, create/update (`save`) 20 of 23, delete 7 of 16.

### The reachability graph and what was observed

| In the reachable graph | Total | Observed at run time |
|---|---|---|
| Methods | 655 | 555 (84.7%) |
| Call links | 769 | 505 (65.7%) |
| Call links between services | 121 | 49 (40.5%) |

### By service

| Service | Methods: run / reachable | Branch outcomes in reachable methods |
|---|---|---|
| ts-admin-service | 38 / 42 (90.5%) | none |
| ts-assurance-service | 14 / 19 (73.7%) | 40.6% |
| ts-auth-service | 13 / 14 (92.9%) | 50.0% |
| ts-cancel-service | 9 / 13 (69.2%) | 10.0% |
| ts-config-service | 14 / 14 (100%) | 53.6% |
| ts-consign-service | 26 / 26 (100%) | 40.9% |
| ts-contacts-service | 39 / 41 (95.1%) | 50.0% |
| ts-delivery-service | 38 / 39 (97.4%) | 34.2% |
| ts-food-service | 44 / 53 (83.0%) | 22.7% |
| ts-notification-service | 9 / 27 (33.3%) | 1.1% |
| ts-order-related-service | 22 / 22 (100%) | 42.3% |
| ts-order-service | 29 / 38 (76.3%) | 18.8% |
| ts-preserve-service | 68 / 72 (94.4%) | 25.3% |
| ts-price-service | 14 / 16 (87.5%) | 33.3% |
| ts-rebook-service | 95 / 121 (78.5%) | 26.3% |
| ts-route-service | 27 / 35 (77.1%) | 22.5% |
| ts-security-service | 31 / 32 (96.9%) | 57.7% |
| ts-station-service | receives no requests | none |
| ts-travel-service | 6 / 11 (54.5%) | 11.1% |
| ts-user-service | 19 / 20 (95.0%) | 62.5% |

### Reachable but not covered

**100 methods** did not run, and **414 lines** in methods that did run have a branch never taken. All are listed in `reachable_not_covered.csv`. Its last column says whether a row is where something first stops or follows from an earlier row. It is filled in automatically and is not a manual judgement.

### How the reachability model was checked

- No method that ran is marked unreachable.
- All 364 calls between services found in the source match an endpoint.
- Routing matches what happened for 1,016 of the 1,028 requests (`servedBy` in the team's file). The other 12 are `executeservice` sub-paths, listed there as the consign service; the traces show the route service handled them (the same 12 as in the Qwen set).
- 49 of the 52 calls between services seen at run time are in the model. The other 3 are not HTTP calls made by the code (a RabbitMQ message and the JWT filter) or call a utility method.

## Comparison

| Measure | Llama, 84 scenarios | **Llama, 257** | Qwen, 257 |
|---|---|---|---|
| Requests | 336 | 1,028 | 1,033 |
| Passed the team's check | 303 | 913 | 892 |
| Method, reachable through public routes (of 655) | 265 (40.5%) | **555 (84.7%)** | 534 (81.5%) |
| Method, controller + service + repository (of 1,705) | 265 (15.5%) | 555 (32.6%) | 534 (31.3%) |
| Method, all methods the tracing can record (of 2,360) | 288 (12.2%) | 586 (24.8%) | 564 (23.9%) |
| Method, reachable from any controller, static (of 914) | 264 (28.9%) | 554 (60.6%) | 533 (58.3%) |
| Controller methods (of 363) | 98 (27.0%) | 240 (66.1%) | 232 (63.9%) |
| Path, static call edges (of 2,311) | 267 (11.6%) | 566 (24.5%) | 541 (23.4%) |
| Path, call edges between services (of 217) | 6 (2.8%) | 24 (11.1%) | 28 (12.9%) |
| Path, static call chains (of 2,036) | 92 (4.5%) | 267 (13.1%) | 251 (12.3%) |
| Entities that have a repository (of 92) | 21 (22.8%) | 25 (27.2%) | 25 (27.2%) |
| Branch outcomes (of 3,786) | 164 (4.3%) | 346 (9.1%) | 338 (8.9%) |
| Decisions reached (of 1,660) | 133 | 268 | 258 |
| ... of those, both sides taken | 12 (9%) | 30 (11%) | 37 (14%) |
| Allowed requests that reach a controller | not computed | 507 of 579 (88%) | 484 of 579 (84%) |
| Scenarios that reach no controller | not computed | 21 | 29 |
| Reachable methods not run | not computed | 100 | 121 |

Llama and Qwen differ by 21 methods in a total of 555 and 534. Llama ran 24 methods that Qwen did not, and Qwen ran 3 that Llama did not. Examples of the 24: `TrainController.create`, the consign `queryByAccountId` and `queryByOrderId`, and two `FoodDeliveryController` endpoints. Qwen's tests took more call edges between services (28 against 24) and more decisions with both sides (37 against 30).

## Data entities and database operations

Tables touched by real SQL statements:

| Operation | Llama, 84 | **Llama, 257** | Qwen, 257 |
|---|---|---|---|
| Read (`SELECT`) | 21 | 28 | 28 |
| Create (`INSERT`) | 13 | 19 | 19 |
| Update (`UPDATE`) | 1 | 1 | 4 |
| Delete (`DELETE`) | 1 | 1 | 4 |

Only 3 requests removed any row, all `PUT /api/v1/userservice/users` (as admin, as user and as anonymous), which deletes the user row and inserts it again.

## Test findings

- **Allowed requests that reach a controller:** 507 of 579 (88%). **21 of 257 scenarios reach no controller with any role.**
- **Success status, failed operation:** by the team's file, 200 requests returned 200 with `status 0` in the body (Qwen: 179). This is likely one reason branch coverage stays low.
- **The 115 not-passed cases:** 72 never reach a controller and 43 do. By the team's causes: 47 bad test data, 26 the scenario disagrees with the service's rule, 30 unclear (empty 403), 7 system issues, 4 data clashes with earlier tests, 1 real authorization hole (`failing_cases.csv`). The two biggest groups of bad test data are 28 cases that send one object where the endpoint takes a JSON list, and 13 whose body is the prompt's list of field names instead of JSON.
- **Wrongly allowed (8, all returned 200 and ran controller code),** the same endpoints as in the Qwen set:
  - anonymous on 5 station endpoints, including `DELETE /api/v1/stationservice/stations/{id}` (no row was removed: the id did not exist);
  - `ROLE_USER` on 3 `executeservice` endpoints.
  - 2 of the 8 are `welcome` endpoints.
- **Flagged downstream inconsistencies:** 19, all over-permissive. 17 were refused (403) and 2 returned 200. Qwen's set has 24 flagged (20 over-permissive, 3 under-permissive, 1 policy exposure).

## What was run

- **System:** `cloudhubs/train-ticket-aitest` at `a84716f160`, runner `cloudhubs/aitest-scripts` at `c85885e898`, full telemetry stack on the Azure VM, rebuilt from source on 2026-12-20.
- **One run** on a fresh database, in the order in `../run-order.txt`.
- **Traces:** 1,028 of 1,028 found. No controller or service method that JaCoCo saw run is missing from the traces.
- The Llama 84-scenario column comes from the earlier run of that set (a different, smaller set of Llama tests than the 257).

## Limits

- Reachability is read from the code, so some methods counted as reachable may be impossible to trigger.
- The public-route measure is new and has not been reviewed by anyone else yet.
- The static analyzer's graph misses some calls that happen at run time (62 of 636 links seen in this run are not in the reachability graph).
- The 1,050 methods outside the public routes are not dead code: the gateway also exposes `/<service-name>/...` paths. 897 of them have a same-named `Class.method` that is reachable (names compared, not code).
- Branch coverage counts everything a service ran in the window, including runner logins.
- One system version, one VM, one run per set.

## Files

| File | Content |
|---|---|
| `per_service.csv` | Methods, reachability, branches and entities per service |
| `per_scenario.csv` | What each scenario ran |
| `failing_cases.csv` | The 115 not-passed cases and what they ran |
| `reachable_not_covered.csv` | Methods not run and lines with missed branches |
| `branches.txt` | Branch coverage details |
| `reachability.txt` | Output of the reachability and CRUD scripts |
| `v4_llama_all257_coverage_results.pdf` | This report as a PDF |
