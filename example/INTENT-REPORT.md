# jrpcx checked against its intent

## 1. In short

15 of the 25 entries hold and 10 hold only partly; none fails completely. What matters most is that jrpcx does not check replies well enough, so a wrong or incomplete reply can pass as a result. Next come server errors lost behind an HTTP status, a README example that drops the bearer token, and timeouts that are accepted and ignored. All 319 tests pass, but none would notice if timeouts, headers, login details or network errors stopped working.

## 2. What matters most

**1. A reply that is wrong or incomplete is returned as if it were a result, or fails with an ordinary Python error.**
- A reply with another call's id is accepted. A reply with neither `result` nor `error` returns the internal value `UNSET`.
- An error without a `code` raises `KeyError`. An `error` that is text or `null` raises `TypeError`. `except jrpcx.JSONRPCError` catches neither.
- In a batch, an answer with neither field is in neither `successes` nor `errors`. If an answer is missing, `values()` is simply shorter, with no sign of which call it belongs to. An empty reply to a batch of calls looks like an empty batch.
- Against: entries 6, 4 and 13 (`INTENT.md:17`, `INTENT.md:13`, `INTENT.md:31`). Code: `src/jrpcx/_models.py:50-56`, `src/jrpcx/_models.py:112-132`, `src/jrpcx/_client.py:380-383`, `src/jrpcx/_batch.py:56-65`, `src/jrpcx/_batch.py:146`, `src/jrpcx/_batch.py:300-303`.
- **Wrong side:** `code`. For missing batch answers `not decided` (question 4 of the intent).
- **How sure:** `read`

**2. If the server sends its JSON-RPC error with an HTTP status such as 400 or 500, the user never sees the error's code, message or data.**
- Only `HTTPStatusError` with the status arrives, and the reply body is dropped. `except jrpcx.InvalidParamsError` does not catch it, and `retry_codes` does not see the code.
- Against: entry 3 (`INTENT.md:11`). Entry 5 (`INTENT.md:15`) asks for `HTTPStatusError`, so the two entries conflict here. Code: `src/jrpcx/_transports/_http.py:47-57`, `src/jrpcx/_transports/_http.py:99-109`.
- **Wrong side:** `not decided`
- **How sure:** `read`

**3. The README's configuration example does not send its bearer token.**
- It gives both an `Authorization` header and `auth=("user", "pass")`. httpx then replaces the header with the user name and password, without a warning.
- Against: `README.md:93-98` and entry 9 (`INTENT.md:23`). Code: `src/jrpcx/_transports/_http.py:33-37`; the replacement is in `BasicAuth.auth_flow` of the installed httpx (`httpx/_auth.py:135-137`).
- **Wrong side:** `document`
- **How sure:** `read`

**4. Timeouts that the user sets are ignored, and without one a call can hang forever.**
- `call(..., timeout=...)` is accepted and never used, in both clients.
- `Timeout(connect=5)` sets no limit at all. `Timeout(connect=1, read=60)` waits up to 60 seconds to connect, because only `read` is passed on.
- With no timeout the client waits without limit, so `except jrpcx.TimeoutError` in the README's example (`README.md:106-112`) can never run.
- Against: entry 8 (`INTENT.md:21`). Code: `src/jrpcx/_client.py:363-383`, `src/jrpcx/_client.py:519-539`, `src/jrpcx/_client.py:328-338`, `src/jrpcx/_client.py:482-492`.
- **Wrong side:** `code`. For the missing default `not decided` (question 1 of the intent).
- **How sure:** `read`

**5. A dataclass given as `result_type` gets the whole result in its first field, and a Pydantic model refuses it.**
- In the README example `result.content` is the whole dictionary, although the comment says "str, not dict". A dataclass with two required fields raises `TypeError`.
- Against: entry 17 (`INTENT.md:39`) and `README.md:308-324`. Code: `src/jrpcx/_client.py:382`, `src/jrpcx/_client.py:538`.
- **Wrong side:** `code`. `test_result_type_with_dataclass` hides this by passing `lambda d: User(**d)` (`tests/test_result_type.py:32`, also `tests/test_result_type.py:70`).
- **How sure:** `read`

**6. Batches silently ignore the client's encoder, decoder and hooks.**
- A `Decimal` that works in a single call raises `TypeError` in a batch. With a decoder that reads numbers as `Decimal`, a batch returns plain `float` without a warning.
- A batch that fails reaches no `error` hook, and its calls appear in no log.
- Against: entries 22 and 20 (`INTENT.md:49`, `INTENT.md:45`), which name no exception for batches. Code: `src/jrpcx/_client.py:420-422`, `src/jrpcx/_batch.py:137`, `src/jrpcx/_batch.py:297-298`, `src/jrpcx/_batch.py:377-380`.
- **Wrong side:** `not decided` (question 3 of the intent)
- **How sure:** `read`

**7. A server's error message is logged in full, line breaks included, so one response can fill many log lines.**
- Only parameters and results are shortened; the error message is written as it came. A server can therefore write lines of its own into the user's log.
- Tokens and passwords in parameters are logged readably, up to the 80-character limit. The intent promises no redaction (question 6).
- Against: entry 21 (`INTENT.md:47`). Code: `src/jrpcx/_logging.py:51-57`; for parameters `src/jrpcx/_logging.py:28-29`.
- **Wrong side:** `code`. For the secrets `not decided`.
- **How sure:** `read`

**8. No test would notice if headers, login details, timeouts or network errors stopped working.**
- Headers: the tests send `X-Custom` and compare only the echoed parameters (`tests/test_client.py:322-330`, `tests/test_client.py:348-357`).
- Login: the test compares a private attribute and sends nothing (`tests/test_client.py:340-346`).
- Timeouts: the tests check stored values and `_resolve_timeout`, which no call uses (`tests/test_client.py:109-132`, `tests/test_client.py:332-338`). The test server's `slow` method is never called (`tests/conftest.py:57-64`).
- Network errors: only the class hierarchy and a hand-made `HTTPStatusError` are tested (`tests/test_exceptions.py:39-43`, `tests/test_exceptions.py:109-112`). Nothing exercises the translation in `src/jrpcx/_transports/_http.py:48-59` and `src/jrpcx/_transports/_http.py:100-111`.
- Against: entries 5, 8 and 9 (`INTENT.md:15`, `INTENT.md:21`, `INTENT.md:23`).
- **Wrong side:** `test`
- **How sure:** `read`

**9. Several tests do not compare the thing they are named after.**
- `test_request_modification` changes the method name, then checks only that the result is `None`, which is also true without the change (`tests/test_middleware.py:60-72`).
- `test_batch_with_middleware` never checks that the batch bypassed the middleware (`tests/test_cross_feature_integration.py:299-322`).
- `test_custom_decoder` uses a decoder that behaves like the normal one (`tests/test_serialization.py:59-73`).
- `test_mixed_params_raises` does not check that nothing was sent (`tests/test_proxy.py:73-81`).
- The three `test_build_request...` tests check `_build_request_bytes`, which no call uses (`tests/test_client.py:47-68`, `src/jrpcx/_client.py:99-113`).
- Against: entries 19, 22, 15 and 1 (`INTENT.md:43`, `INTENT.md:49`, `INTENT.md:35`, `INTENT.md:7`).
- **Wrong side:** `test`
- **How sure:** `read`

**10. Several README examples fail or find nothing when copied.**
- `client.call("tools/call", name=..., arguments=...)` raises `TypeError`, already in the Quick Start (`README.md:22`, `README.md:55`, `README.md:75`; `src/jrpcx/_client.py:358-365`).
- `client.notify.log_event("user_login", user_id=42)` raises `TypeError` (`README.md:147`, `README.md:157`; `src/jrpcx/_client.py:217-221`).
- `json_encoder=decimal_encoder` makes every single call raise `TypeError`, because a class is needed, not a function (`README.md:296-305`; `src/jrpcx/_client.py:55`, `src/jrpcx/_client.py:352-354`).
- `batch.results.by_id("1")` returns `None`, because the ids are numbers (`README.md:177`; `src/jrpcx/_id_generators.py:13-21`).
- `jrpcx.BatchContext` and `jrpcx.BatchResults` do not exist (`README.md:386-387`; `src/jrpcx/__init__.py:38-75`).
- Against: the README lines above; the code agrees with entries 2, 15, 22 and 14 (`INTENT.md:9`, `INTENT.md:35`, `INTENT.md:49`, `INTENT.md:33`).
- **Wrong side:** `document`. For named arguments to `call` `not decided` (question 2 of the intent).
- **How sure:** `read`

## 3. Smaller things

Code and intent:

- A batch opened before `close()` and finished after it is still sent if the user supplied the transport or httpx client; entry 10 promises `RuntimeError` (`src/jrpcx/_client.py:419`, `src/jrpcx/_batch.py:291-298`).
- Using the same batch object in a second `with` block sends the first block's calls again (`src/jrpcx/_batch.py:240`, `src/jrpcx/_batch.py:297`).
- A call added to a batch after its block has ended is never sent, without an error (`src/jrpcx/_batch.py:243-253`).
- If the server refuses a whole batch with one error object, its message is lost and `InvalidResponseError` is raised (`src/jrpcx/_batch.py:141-144`).
- A subclass of the user's own error class that sets no `CODE` inherits it and takes over that code, so the parent is no longer raised (`src/jrpcx/_exceptions.py:131-133`).
- Server errors -32700 and -32600 raise `ProtocolError` classes, so `except ServerError` misses them; entry 4 wants the two told apart, while the tests ask for this (`src/jrpcx/_exceptions.py:182-183`, `tests/test_exceptions.py:120-121`).
- An error code that is not a number, and not a registered one, raises `TypeError` (`src/jrpcx/_exceptions.py:191`).
- A user's own `Content-Type` header is always replaced by `application/json`; entry 9 names no exception (`src/jrpcx/_transports/_http.py:45`, `src/jrpcx/_transports/_http.py:97`).
- An `async def` hook on `AsyncClient` is accepted but never runs, because it is not awaited (`src/jrpcx/_client.py:86-90`).
- A notification whose values cannot be encoded does not reach the `error` hook, while a call does (`src/jrpcx/_client.py:392-399`, `src/jrpcx/_client.py:371-378`).
- Over HTTP a notification still waits for the HTTP reply, so it lasts as long as the method if the server runs it first; README says "fire-and-forget" (`README.md:141`, `src/jrpcx/_client.py:396`).
- Retries also repeat timeouts and HTTP errors such as 401 (`src/jrpcx/middleware/_retry.py:86-87`; question 7).
- A negative `max_retries` sends nothing and raises `RuntimeError("Retry exhausted without result")` (`src/jrpcx/middleware/_retry.py:94`, `src/jrpcx/middleware/_retry.py:119`).

Not in the intent or in a document for users:

- `headers`, `auth` and `timeout` are silently ignored when `transport=` is given (`src/jrpcx/_client.py:325-338`), and likewise in `HTTPTransport` when `client=` is given (`src/jrpcx/_transports/_http.py:29-31`).
- Requests, including login details, go through a proxy named in the environment, because httpx does so by default (`src/jrpcx/_transports/_http.py:33`).
- `client.send` and `client.send_request` raise `AttributeError` although neither exists; the README names only `close` as reserved (`src/jrpcx/_client.py:37-39`, `README.md:61-66`).
- `retry` also takes `jitter` and `retry_on` (`src/jrpcx/middleware/_retry.py:67-68`).
- The client takes an `id_generator`, but the ready-made ones are not public (`src/jrpcx/_client.py:49`; question 10).
- `Response.elapsed` is public but never filled in (`src/jrpcx/_models.py:90`).

Documents:

- "All exceptions carry request/response context" is wrong: both are always `None` (`src/jrpcx/_exceptions.py:3`, `src/jrpcx/_models.py:105-109`).
- `raise_for_error` and `values` promise a `ServerError`, but codes -32700 and -32600 raise something else (`src/jrpcx/_models.py:101`, `src/jrpcx/_batch.py:59`).
- `Timeout` promises "granular control" that it does not give (`src/jrpcx/_config.py:10`).
- `retry_codes=[...]` works, but the declared type is a set, so a type checker rejects it (`README.md:234`, `src/jrpcx/middleware/_retry.py:69`).
- "Test your code without a server" does not cover batches, which make `MockTransport` raise `TypeError` (`README.md:41`, `src/jrpcx/_transports/_mock.py:28-30`; question 8).
- "First-class support" for MCP and A2A has nothing behind it in the code (`README.md:3`; question 9).

Tests:

- The tests depend on their order: running `tests/test_typed_errors.py` before `tests/test_exceptions.py` makes `test_server_error_range` fail, because error classes stay registered (`tests/test_typed_errors.py:19-20`, `tests/test_exceptions.py:125`). Seen.
- `test_from_dict_null_id` wants a result without an id to be accepted, which JSON-RPC 2.0 does not allow and entry 6 rules out (`tests/test_models.py:188-191`).
- `test_multiple_backoff_strategies` checks only that `retry` returns something callable (`tests/test_cross_feature_integration.py:366-371`).
- `test_reserved_name_via_call` calls `echo`, which is not reserved; `test_reserved_close_via_call` does cover it (`tests/test_proxy.py:47-50`).

## 4. The entries

| Entry | Holds | Tests about it | Would they notice? |
|---|---|---|---|
| 1. Remote method like a Python method | yes | `test_client.py`, `test_proxy.py`, `test_integration.py` | yes |
| 2. Any name with `call` | yes | `test_proxy.py:52-59`, `test_client.py:191-201`, `test_integration.py:67-71` | yes |
| 3. Server errors are raised | partly: lost behind a bad HTTP status | `test_client.py:142-146`, `test_typed_errors.py:42-79`, `test_models.py:141-152` | partly: no error with a bad HTTP status |
| 4. One `except` for every failure | partly: malformed errors raise `KeyError` or `TypeError` | `test_exceptions.py:38-56` | partly: class hierarchy only |
| 5. Network trouble as jrpcx exception | yes | `test_exceptions.py:39-43`, `test_exceptions.py:109-112` | no: no failing connection, status or timeout is tried |
| 6. Invalid replies raise | partly: only bad JSON, a non-object and a wrong version do | `test_client.py:89-97`, `test_models.py:178-186` | partly: nothing on ids, missing result or malformed errors |
| 7. Normal and async alike | yes | async classes in most test files | partly: no async test for retry codes, used-up retries or use of `notify` and `batch` after closing |
| 8. Time limits | partly: only one number on the client works | `test_client.py:109-132`, `test_client.py:332-338`, `test_config.py` | no: only stored values are compared |
| 9. Headers and login details | partly: `Content-Type` is replaced, `auth` replaces an `Authorization` header | `test_client.py:322-330`, `test_client.py:340-357` | no: nothing looks at what is sent |
| 10. Closed stays closed | partly: an open batch can still be sent | `test_lifecycle.py`, `test_batch.py:275-280`, `test_notifications.py:131-136` | partly: no batch that was opened before closing |
| 11. Notifications | yes | `test_notifications.py` | partly: nothing on a notification that cannot be delivered |
| 12. Batch in one round trip | yes | `test_batch.py:194-333`, `test_batch_integration.py` | partly: nothing on a block that raises; the async empty batch does not check that nothing was sent |
| 13. One failed call does not hide others | partly: an answer with neither field is in no list | `test_batch.py:35-72`, `test_batch.py:264-273`, `test_batch_integration.py:21-36` | partly: nothing on missing or incomplete answers |
| 14. Match answers by id | yes | `test_batch.py:55-63`, `test_batch.py:206-215`, `test_batch_integration.py:38-45` | yes |
| 15. List or object, never both | yes | `test_client.py:148-158`, `test_client.py:229-233`, `test_proxy.py:73-81`, `test_notifications.py:64-83` | partly: "sends nothing" is not checked, nor mixing in batches and notifications |
| 16. Own exception for a code | yes | `test_typed_errors.py`, `test_cross_feature_integration.py:202-213` | yes |
| 17. Result as the user's type | partly: only functions of the raw result work | `test_result_type.py`, `test_cross_feature_integration.py:219-236` | partly: no plain dataclass and no Pydantic model |
| 18. Retry | yes | `test_retry.py`, `test_cross_feature_integration.py:126-196` | partly: the wait actually used is not compared; async codes and used-up attempts are missing |
| 19. Middleware | yes | `test_middleware.py`, `test_cross_feature_integration.py:45-120`, `test_cross_feature_integration.py:298-364` | partly: changing a request and bypassing batches are not compared |
| 20. Hooks | yes, for single calls and notifications (batches: problem 6) | `test_hooks.py`, `test_notifications.py:118-129`, `test_logging_helpers.py:60-78` | partly: nothing checks that the `error` hook stays quiet on a server error |
| 21. Logging | partly: error messages are neither shortened nor kept on one line | `test_logging_helpers.py` | partly: nothing on shortening, on one line each or on the default level |
| 22. Encoder and decoder | partly: not in batches | `test_serialization.py`, `test_cross_feature_integration.py:249-259` | partly: the decoder test compares nothing useful; no batch |
| 23. Testing without a server | yes | `test_mock_transport.py`, used by many others | yes |
| 24. Own transport | yes | `test_transports.py:24-48`, `test_notifications.py:17-57`, `test_batch.py:105-188` | yes |
| 25. Python 3.12, only httpx, fully typed | yes: `mypy --strict` passes, seen | none in `tests/`; `.github/workflows/ci.yml:30-31` runs mypy | partly: CI checks types on 3.12 only; nothing guards the dependency list |

Not run: small scripts to try the problems above (the permission settings here refused them, so those points are marked `read`), a coverage measurement (also refused), `pip install jrpcx` (no installing, no network) and any Python newer than 3.12 (the project's environment has only 3.12).
