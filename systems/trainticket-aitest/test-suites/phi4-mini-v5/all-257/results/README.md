# Test coverage of the full v5 Phi-4 mini API test set on train-ticket-aitest

**257 scenarios, 1,159 requests in the team's file, 744 of them sent.** The same 257 scenarios as the Qwen v5 and Llama sets, with tests written by Phi-4 mini instruct.

## Summary

- **415 of the 1,159 cases could not be sent.** Each is a GET request with a body (`{}`), which the runner cannot send. They cover **95 scenarios that have no sent request at all**, so those scenarios add nothing to the coverage. This is a limit of the generated tests, not a finding about the system.
- **Reproduction:** all 744 sent requests have the same status as the team's result file (511 passed, 233 failed). The 415 unsent cases are exactly the ones the file marks as "not sent".
- **Reachability:** the tests ran **296 of the 655 methods (45.2%)** that can be reached through the public API routes. Qwen ran 534 (81.5%) and Llama 555 (84.7%).
- **Branches:** inside those 655 methods they took **165 of 1,286 branch outcomes (12.8%)**.
- **Over the whole code base:** 296 of 1,705 methods (17.4%) and 166 of 3,786 branch outcomes (4.4%).
- **Combined with Qwen:** 544 of the 655 reachable methods (83.1%). Phi-4 ran 10 methods that Qwen did not.

## Reachability graph

### Three ways to count what is reachable

| Denominator | Methods run | Share |
|---|---|---|
| All controller, service and repository methods | 296 of 1,705 | 17.4% |
| Reachable in the static call graph from any controller | 295 of 914 | 32.3% |
| **Reachable through the public API routes** | **296 of 655** | **45.2%** |

The third measure follows the gateway's route list (first match wins) and each service's `ServiceResolverImpl` redirects (`tools/reachability_routing.py`). The second one counts copies of code that requests to the public API never go to. For example, station requests are served by the contacts service, so `ts-station-service` (88 methods) receives no traffic. Calls inside one service still come from the static analyzer.

### Reachable through the public routes, by layer

| Layer | Run | Reachable | Share |
|---|---|---|---|
| Controller | 112 | 258 | 43.4% |
| Service | 144 | 316 | 45.6% |
| Repository | 40 | 81 | 49.4% |
| **Total** | **296** | **655** | **45.2%** |

Repository operations in the same graph: retrieve 35 of 70, create/update (`save`) 13 of 23, delete 6 of 16.

### The reachability graph and what was observed

| In the reachable graph | Total | Observed at run time |
|---|---|---|
| Methods | 655 | 296 (45.2%) |
| Call links | 769 | 271 (35.2%) |
| Call links between services | 121 | 19 (15.7%) |

### By service

| Service | Methods: run / reachable | Branch outcomes in reachable methods |
|---|---|---|
| ts-admin-service | 17 / 42 (40.5%) | none |
| ts-assurance-service | 5 / 19 (26.3%) | 12.5% |
| ts-auth-service | 7 / 14 (50.0%) | 5.6% |
| ts-cancel-service | 0 / 13 (0.0%) | 0.0% |
| ts-config-service | 7 / 14 (50.0%) | 14.3% |
| ts-consign-service | 13 / 26 (50.0%) | 22.7% |
| ts-contacts-service | 24 / 41 (58.5%) | 33.3% |
| ts-delivery-service | 18 / 39 (46.2%) | 11.8% |
| ts-food-service | 24 / 53 (45.3%) | 11.4% |
| ts-notification-service | 4 / 27 (14.8%) | 4.5% |
| ts-order-related-service | 16 / 22 (72.7%) | 23.1% |
| ts-order-service | 22 / 38 (57.9%) | 7.8% |
| ts-preserve-service | 27 / 72 (37.5%) | 6.5% |
| ts-price-service | 10 / 16 (62.5%) | 20.8% |
| ts-rebook-service | 60 / 121 (49.6%) | 17.7% |
| ts-route-service | 14 / 35 (40.0%) | 8.8% |
| ts-security-service | 21 / 32 (65.6%) | 30.8% |
| ts-station-service | receives no requests | none |
| ts-travel-service | 0 / 11 (0.0%) | 0.0% |
| ts-user-service | 7 / 20 (35.0%) | 18.8% |

The cancel service and the travel service were not reached at all.

### Reachable but not covered

**359 methods** did not run, and **242 lines** in methods that did run have a branch never taken. All are listed in `reachable_not_covered.csv`. Its last column says whether a row is where something first stops or follows from an earlier row. It is filled in automatically and is not a manual judgement.

### How the reachability model was checked

- No method that ran is marked unreachable.
- All 364 calls between services found in the source match an endpoint.
- Routing matches what happened for 1,145 of the 1,159 requests (`servedBy` in the team's file). The other 14 are `executeservice` sub-paths, listed there as the consign service; the traces show the route service handled them (the same paths as in the other two sets).
- 19 of the 20 calls between services seen at run time are in the model. The other one is a RabbitMQ message, not an HTTP call.

## Comparison

| Measure | **Phi-4 mini, 257** | Llama, 257 | Qwen, 257 |
|---|---|---|---|
| Requests in the team's file | 1,159 | 1,028 | 1,033 |
| Requests sent | **744** | 1,028 | 1,033 |
| Passed the team's check | 511 | 913 | 892 |
| Method, reachable through public routes (of 655) | **296 (45.2%)** | 555 (84.7%) | 534 (81.5%) |
| Method, controller + service + repository (of 1,705) | 296 (17.4%) | 555 (32.6%) | 534 (31.3%) |
| Method, all methods the tracing can record (of 2,360) | 322 (13.6%) | 586 (24.8%) | 564 (23.9%) |
| Method, reachable from any controller, static (of 914) | 295 (32.3%) | 554 (60.6%) | 533 (58.3%) |
| Controller methods (of 363) | 112 (30.9%) | 240 (66.1%) | 232 (63.9%) |
| Path, static call edges (of 2,311) | 321 (13.9%) | 566 (24.5%) | 541 (23.4%) |
| Path, call edges between services (of 217) | 7 (3.2%) | 24 (11.1%) | 28 (12.9%) |
| Path, static call chains (of 2,036) | 137 (6.7%) | 267 (13.1%) | 251 (12.3%) |
| Entities that have a repository (of 92) | 24 (26.1%) | 25 (27.2%) | 25 (27.2%) |
| Branch outcomes (of 3,786) | 166 (4.4%) | 346 (9.1%) | 338 (8.9%) |
| Decisions reached (of 1,660) | 139 | 268 | 258 |
| ... of those, both sides taken | 11 (8%) | 30 (11%) | 37 (14%) |
| Allowed requests that reach a controller | 224 of 394 sent (57%) | 507 of 579 (88%) | 484 of 579 (84%) |
| Reachable methods not run | 359 | 100 | 121 |

Phi-4 ran 10 methods that Qwen did not (286 are shared, 248 only Qwen's). Examples are `BasicController.queryForTravel`, `AssuranceService.findAssuranceByOrderId` and `FoodDeliveryController.createFoodDeliveryOrder`. Its figures are lower mainly because fewer requests were sent, so the comparison with the other two models measures how many tests could be run, not only how good they are.

## Data entities and database operations

Tables touched by real SQL statements:

| Operation | **Phi-4 mini, 257** | Llama, 257 | Qwen, 257 |
|---|---|---|---|
| Read (`SELECT`) | 22 | 28 | 28 |
| Create (`INSERT`) | 12 | 19 | 19 |
| Update (`UPDATE`) | 1 | 1 | 4 |
| Delete (`DELETE`) | 0 | 1 | 4 |

No request removed any row.

## Test findings

- **Sent requests:** 162 of the 257 scenarios have at least one sent request. 52 of those 162 reach no controller with any role, and 95 scenarios have no sent request.
- **Allowed requests that reach a controller:** 224 of the 394 sent (57%), against 88% for Llama and 84% for Qwen.
- **Success status, failed operation:** 117 requests returned 200 with `status 0` in the body.
- **The 648 not-passed cases:** 415 were never sent. Of the 233 that were sent and failed (66 reach a controller): 104 bad test data (the largest groups: 38 send the prompt's `<value>` placeholder, 33 a wrong value type, 28 one object where the endpoint takes a list), 88 where the test disagrees with its own scenario (for example the scenario expects a denial for anonymous and the test expects 200), 8 extra cases on another endpoint, 18 unclear (empty 403), 11 where the scenario disagrees with the service rule, 3 system issues and 1 real authorization hole (`failing_cases.csv`).
- **"Wrongly allowed":** the team's file lists 40 cases. 38 of them are bad tests (33 disagree with their scenario, 5 are extra cases on another endpoint), so they are not system findings. The 2 real ones are anonymous requests to the station service: `DELETE /api/v1/stationservice/stations/{id}` and `GET .../stations/id/{id}`. Both also appear in the Qwen and Llama sets.
- **Flagged downstream inconsistencies:** 96 among the sent requests (67 under-permissive, 27 over-permissive, 2 policy exposure). Many come from the same disagreeing tests, so they should not be read as 96 system problems.

## What was run

- **System:** `cloudhubs/train-ticket-aitest` at `a84716f160`, runner `cloudhubs/aitest-scripts` at `c85885e898`, full telemetry stack on the Azure VM, rebuilt from source on 2026-12-20.
- **One run** on a fresh database, in the order in `../run-order.txt`.
- **Traces:** 744 of 744 sent requests found. No controller or service method that JaCoCo saw run is missing from the traces.
- **Links between services:** 5 of 486 could not be reconnected and were left out. They can change at most 5 of the 321 call edges.

## Limits

- Reachability is read from the code, so some methods counted as reachable may be impossible to trigger.
- The public-route measure is new and has not been reviewed by anyone else yet.
- The static analyzer's graph misses some calls that happen at run time (36 of 357 links seen in this run are not in the static graph).
- The 1,050 methods outside the public routes are not dead code: the gateway also exposes `/<service-name>/...` paths. 897 of them have a same-named `Class.method` that is reachable (names compared, not code).
- Branch coverage counts everything a service ran in the window, including runner logins.
- One system version, one VM, one run per set.

## Files

| File | Content |
|---|---|
| `per_service.csv` | Methods, reachability, branches and entities per service |
| `per_scenario.csv` | What each scenario ran |
| `failing_cases.csv` | The 648 not-passed cases and what they ran |
| `reachable_not_covered.csv` | Methods not run and lines with missed branches |
| `branches.txt` | Branch coverage details |
| `reachability.txt` | Output of the reachability and CRUD scripts |
| `v5_phi4_all257_coverage_results.pdf` | This report as a PDF |
