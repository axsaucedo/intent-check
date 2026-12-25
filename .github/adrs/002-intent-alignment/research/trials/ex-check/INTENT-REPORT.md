# Check of jrpcx against its intent

## 1. In short

Of the 25 entries, 14 hold, 11 hold partly, and none fails completely. What matters most is that wrong or incomplete replies can reach the user as ordinary results, above all in batches, and that timeouts and login details can be dropped without a word. No test would notice if timeouts, headers, login or the handling of network errors stopped working.

## 2. What matters most

**1. A batch can hand over the wrong results, or none, without an error.**
`values()` returns the answers in the order of the server's reply, so if the server answers in another order, `a, b = batch.results.values()` is swapped. A missing answer is left out. If the reply to a batch of calls is empty, `values()` is `[]` and `has_errors` is false.
- Against: entries 13 and 14 (`INTENT.md:31`, `INTENT.md:33`) in spirit, and `README.md:174`, which shows the values in the order of the calls. Code: `src/jrpcx/_batch.py:56-65`, `src/jrpcx/_batch.py:299-303`, `src/jrpcx/_batch.py:381-384`. `by_id()` does work correctly, and the intent leaves the order open (question 4).
- **Wrong side:** not decided
- **How sure:** read

**2. One malformed item in a batch reply throws away all the good answers.**
An error without a `code`, or an item that is not an object, raises `KeyError` or `TypeError` as the `with` block ends. `batch.results` is then unavailable, although the server has already done the work. If the server refuses the whole batch with one error object, its message is lost too: the user sees only "Expected JSON array".
- Against: entry 13 (`INTENT.md:31`) and entry 4 (`INTENT.md:13`). Code: `src/jrpcx/_batch.py:141-146`, `src/jrpcx/_models.py:50-56`.
- **Wrong side:** code
- **How sure:** read

**3. Invalid replies are returned as results, or fail with an error that `except jrpcx.JSONRPCError` does not catch.**
- Returned as a result: a reply with another call's id, with no id, or with neither result nor error (the user gets the internal `UNSET`).
- Raised as a plain `KeyError` or `TypeError`: an error without `code` or `message`, an error that is a string, a non-numeric code, and `"error": null` next to a good result.
- Against: entry 6 (`INTENT.md:17`) and entry 4 (`INTENT.md:13`). Code: `src/jrpcx/_models.py:50-56`, `src/jrpcx/_models.py:112-132`, `src/jrpcx/_client.py:371-383`.
- **Wrong side:** code. The test `tests/test_models.py:188-191` also accepts a result with a null id.
- **How sure:** read

**4. Time limits are ignored without a word.**
`call(..., timeout=1)` has no effect. `Timeout(connect=5)` sets no limit at all, and `Timeout(connect=1, read=60)` uses 60 for all four limits. Without a `timeout` the client waits forever; the plan says 30 seconds, and the intent leaves that open (question 1).
- Against: entry 8 (`INTENT.md:21`). Code: `src/jrpcx/_client.py:363-383`, `src/jrpcx/_client.py:519-539` (never read), `src/jrpcx/_client.py:328-338`, `src/jrpcx/_client.py:482-492` (only `read` is passed on).
- **Wrong side:** code. The tests check only the unused helper `_resolve_timeout` and stored attributes (`tests/test_client.py:109-132`, `tests/test_client.py:332-338`).
- **How sure:** read

**5. Login details can be dropped without a word.**
- With `Client(url, headers=..., auth=..., transport=jrpcx.HTTPTransport(url))`, the headers, login and timeout given to the client are never used. `HTTPTransport(url, headers=..., auth=..., client=...)` drops them in the same way.
- The README's configuration example passes a bearer token and `auth=("user", "pass")` together. httpx's basic login overwrites the `Authorization` header, so the token is never sent.
- Against: entry 9 (`INTENT.md:23`) and `README.md:95-96`. Code: `src/jrpcx/_client.py:325-338`, `src/jrpcx/_client.py:479-492`, `src/jrpcx/_transports/_http.py:28-38`.
- **Wrong side:** code for the dropped values, document for the example
- **How sure:** read

**6. The logging helpers write secrets to the log.**
`log_request` logs parameters as they are, only cut to 80 characters, so a token or password in a call ends up in the log. The README recommends the helper without a warning.
- Against: no entry. The plan asks for redaction (`docs/research/FEATURES_ROADMAP.md:932`), and the intent leaves it open (question 6). Code: `src/jrpcx/_logging.py:28-29`, `src/jrpcx/_logging.py:68-73`. Document: `README.md:253-270`.
- **Wrong side:** not decided
- **How sure:** read

**7. Batches ignore the client's encoder, decoder and hooks.**
A `Decimal` that works in a single call raises `TypeError` in a batch. A custom decoder is skipped, so values arrive in a different type without an error. The hooks, and with them the logging helpers, see nothing of a batch, not even its failure.
- Against: entry 22 (`INTENT.md:49`) and entry 20 (`INTENT.md:45`), neither of which makes an exception for batches. The intent leaves it open (question 3). Code: `src/jrpcx/_client.py:420-422`, `src/jrpcx/_client.py:576-578`, `src/jrpcx/_batch.py:137`, `src/jrpcx/_batch.py:297-298`, `src/jrpcx/_batch.py:377-380`.
- **Wrong side:** not decided
- **How sure:** read

**8. A dataclass or Pydantic model as `result_type` does not work as documented.**
The type is called with the whole dictionary as its one argument. In the README example `result.content` is then the whole dictionary, without an error. A dataclass with two required fields raises `TypeError`, and a Pydantic model refuses the argument.
- Against: entry 17 (`INTENT.md:39`) and `README.md:308-324`. Code: `src/jrpcx/_client.py:381-382`, `src/jrpcx/_client.py:537-538`.
- **Wrong side:** code. The tests go around it with `lambda d: User(**d)` (`tests/test_result_type.py:32`, `tests/test_result_type.py:71`) or a hand-written `__init__` (`tests/test_cross_feature_integration.py:26-33`).
- **How sure:** read

**9. No test would notice if network errors, headers or login broke.**
- No test causes a timeout, a failed connection or a bad HTTP status. The test server has a `slow` method (`tests/conftest.py:57`) that no test calls. The exception tests only build the classes themselves.
- The header tests send `X-Custom` but check only the echoed parameters (`tests/test_client.py:322-330`, `tests/test_client.py:348-357`). The login test compares a private attribute with what was passed in (`tests/test_client.py:340-346`).
- Against: entry 5 (`INTENT.md:15`) and entry 9 (`INTENT.md:23`).
- **Wrong side:** test
- **How sure:** read

**10. Several README examples fail when copied, the first one in the Quick Start.**
- `client.call("tools/call", name=..., arguments=...)` raises `TypeError` (`README.md:22`, `README.md:55`, `README.md:75`; code `src/jrpcx/_client.py:358-365`).
- `client.notify.log_event("user_login", user_id=42)` raises `TypeError` (`README.md:147`, `README.md:157`; code `src/jrpcx/_client.py:217-221`).
- `json_encoder=decimal_encoder` passes a function where a class is needed, so every call raises `TypeError`, even without a `Decimal` (`README.md:296-304`; code `src/jrpcx/_client.py:352-354`).
- `by_id("1")` returns `None`, because ids are numbers (`README.md:177`; code `src/jrpcx/_id_generators.py:13-21`).
- `jrpcx.BatchContext` and `jrpcx.BatchResults` do not exist (`README.md:386-387`; code `src/jrpcx/__init__.py:38-75`).
- **Wrong side:** document. For the first one the owner still has to decide (question 2).
- **How sure:** read

## 3. Smaller things

Code:

- A retry also repeats calls that timed out, so work the server has already done can be done twice, and it repeats HTTP errors such as 401 that will not change (`src/jrpcx/middleware/_retry.py:86-87`, `src/jrpcx/middleware/_retry.py:109-114`; question 7).
- Using the same batch object in a second `with` block sends the first calls again, because the list is never emptied (`src/jrpcx/_batch.py:291-303`, `src/jrpcx/_batch.py:371-384`).
- A batch opened before `close()` still sends afterwards if a custom transport does not refuse it; over HTTP, httpx raises `RuntimeError` (entry 10, `src/jrpcx/_batch.py:291-298`).
- `async def` hooks are accepted by `AsyncClient` but never awaited, so they do nothing (`src/jrpcx/_client.py:86-90`).
- A subclass of a user's error class that sets no `CODE` of its own inherits it and takes over the code: the server's error then raises the child class (entry 16, `src/jrpcx/_exceptions.py:129-133`).
- A user's subclass of `InvalidParamsError`, `MethodNotFoundError` or `InternalError` with its own `CODE` reports the standard code in `e.code` instead of the server's (entry 3, `src/jrpcx/_exceptions.py:139-169`).
- If the server sends a JSON-RPC error with a 4xx or 5xx status, the user gets only `HTTPStatusError`; the server's code and message are not on it (`src/jrpcx/_transports/_http.py:52-57`).
- `log_response` writes error messages at full length and with their line breaks, so an entry can be long and span several lines (entry 21, `src/jrpcx/_logging.py:51-57`).
- A `Content-Type` given by the user is always replaced by `application/json` (entry 9, `src/jrpcx/_transports/_http.py:45`, `src/jrpcx/_transports/_http.py:97`).
- `timeout` limits each network step, not the whole call, so a server that sends its reply slowly can take longer (entry 8, `src/jrpcx/_transports/_http.py:33-37`).
- `NaN` and `Infinity` are sent as such, which is not valid JSON (`src/jrpcx/_client.py:352-354`).
- `Response.elapsed` is public but never filled (`src/jrpcx/_models.py:90`).

Behaviour that no document mentions:

- `client.send(...)`, `client.send_request(...)`, and `client.aclose(...)` on the normal client, raise `AttributeError`, because the names are reserved although no such methods exist there (`src/jrpcx/_client.py:37-39`). `is_closed` is taken as well. The README names only `close` (`README.md:64`).
- Closing a client also closes a transport that the user passed in, even if another client shares it (`src/jrpcx/_client.py:431-435`, `src/jrpcx/_client.py:587-591`).
- The client takes an `id_generator`, and `retry` takes `jitter` and `retry_on`; the README mentions none of them (`src/jrpcx/_client.py:49`, `src/jrpcx/middleware/_retry.py:67-68`; question 10).

Documents:

- "Test your code without a server" (`README.md:41`) does not hold for batches: `MockTransport` raises `TypeError` on them (`src/jrpcx/_transports/_mock.py:27-33`; question 8).
- "First-class support" for MCP and A2A (`README.md:3`) has nothing behind it in `src/`. The client sends `Accept: */*` and cannot read event-stream replies, which MCP servers may send over HTTP (`src/jrpcx/_transports/_http.py:11-12`, `src/jrpcx/_client.py:131-136`; question 9).
- The README does not say that middleware, and so retry, skips batches and notifications (`README.md:191-251`; the intent says so in entry 19).
- The README passes `retry_codes` as a list (`README.md:234`); it works, but the declared type is a set (`src/jrpcx/middleware/_retry.py:69`).
- `jrpcx.middleware.retry` (`README.md:404-406`) fails after a plain `import jrpcx`, because the package does not import that module (`src/jrpcx/__init__.py:3-33`). `FixedBackoff` and `FibonacciBackoff` are missing from the same table.
- "All exceptions carry request/response context" (`src/jrpcx/_exceptions.py:3`) is wrong: both are always `None` (`src/jrpcx/_models.py:105-109`; question 5).
- The README and `pyproject.toml` name the MIT licence (`README.md:417`, `pyproject.toml:7`), but there is no licence file.

Tests that compare too little:

- `test_custom_decoder` uses a decoder that changes nothing, so it passes even if the decoder is ignored (`tests/test_serialization.py:59-73`).
- `test_request_modification` checks that the result is `None`, which is so with or without the change (`tests/test_middleware.py:60-72`).
- `test_batch_with_middleware` never checks whether the middleware saw the batch (`tests/test_cross_feature_integration.py:309-322`).
- `test_empty_batch` with the mock would pass even if the empty batch were sent (`tests/test_batch.py:256-262`); the one against the test server would notice (`tests/test_batch_integration.py:64-68`).
- `test_reserved_name_via_call` calls `echo`, which is not a reserved name (`tests/test_proxy.py:47-50`, `tests/test_proxy.py:123-128`); `test_reserved_close_via_call` does cover it.
- `test_multiple_backoff_strategies` checks only that something callable comes back (`tests/test_cross_feature_integration.py:366-371`).

## 4. The entries

| Entry | Holds | Tests about it | Would they notice |
|---|---|---|---|
| 1. Remote method like a Python method | yes | `test_client.py`, `test_proxy.py`, `test_integration.py` | yes |
| 2. Any name through `call` | yes | `test_client.py:191`, `test_proxy.py:52` | yes |
| 3. Server errors are raised | yes; see `e.code` in part 3 | `test_client.py:142`, `test_typed_errors.py`, `test_models.py:141` | yes |
| 4. One `except` catches all | partly: `KeyError` and `TypeError` escape | `test_exceptions.py:38` | partly: class tree only, no bad replies |
| 5. Network trouble as jrpcx exception | yes | none; `test_exceptions.py` only builds the classes | none |
| 6. Invalid reply raises | partly: wrong id and missing result pass | `test_client.py:89-97`, `test_models.py:178-186` | partly: bad JSON, non-object and version only |
| 7. Normal and async alike | yes | async classes in most files | partly: async encoder only against the test server, async network errors not at all |
| 8. Time limits | partly: only one number for the whole client works | `test_client.py:109-132`, `test_client.py:332`, `test_config.py` | no: stored values and an unused helper |
| 9. Headers and login go out | partly: dropped with a transport of one's own | `test_client.py:322-357` | no: nothing looks at what is sent |
| 10. Closed stays closed | partly: a batch opened earlier can still send | `test_lifecycle.py`, `test_batch.py:275`, `test_notifications.py:131` | partly: not whether the transport is closed, nor a batch opened earlier |
| 11. Notifications | yes | `test_notifications.py` | partly: no test for a failed delivery |
| 12. Batch in one round trip | yes | `test_batch.py:194-333`, `test_batch_integration.py` | partly: no test that a raising block sends nothing |
| 13. One failure does not hide others | partly: a malformed item loses all | `test_batch.py:35-72`, `test_batch.py:264` | partly: well-formed errors only |
| 14. Answers matched by id | yes | `test_batch.py:55-63`, `test_batch.py:206`, `test_batch_integration.py:38` | yes |
| 15. List or object, no mixing | yes | `test_client.py:148-158`, `test_client.py:229`, `test_proxy.py:73` | partly: not that nothing is sent |
| 16. Own exception for a code | partly: a child without `CODE` takes it over | `test_typed_errors.py` | partly: not for child classes |
| 17. Result as own type | partly: functions yes, dataclass and Pydantic no | `test_result_type.py`, `test_cross_feature_integration.py:219` | no for dataclass and Pydantic: tests go around it; yes for functions |
| 18. Retry | yes | `test_retry.py`, `test_cross_feature_integration.py:126` | partly: not async codes, async exhaustion or the length of the waits |
| 19. Middleware | yes | `test_middleware.py`, `test_cross_feature_integration.py:45-120`, `test_cross_feature_integration.py:298-364` | partly: not a changed request, nor that batches skip it |
| 20. Hooks | partly: batches fire none | `test_hooks.py`, `test_notifications.py:118` | partly: not that a server error skips the `error` hook |
| 21. Logging helpers | partly: error messages not shortened | `test_logging_helpers.py` | partly: not shortening, parameters or the default level |
| 22. Own encoder and decoder | partly: not in batches | `test_serialization.py`, `test_cross_feature_integration.py:249` | partly: encoder yes, decoder no, batches no |
| 23. Testing without a server | yes | `test_mock_transport.py`, and used in most files | yes |
| 24. Own transport | yes | `test_transports.py`, `test_batch.py:105-188` | yes: the batch mocks replace the method and run through the client |
| 25. Python 3.12, only httpx, typed | yes: `mypy --strict` ran without errors | none; CI runs mypy on 3.12 | partly: CI would notice type errors, nothing checks `py.typed` or the dependencies |

Not run: 78 of the 319 tests, because the sandbox does not let them open a local port (the other 241 passed); and all small trial scripts, because the session refused to run them, so every problem above was found by reading the code and the installed httpx, and none was seen happening.
