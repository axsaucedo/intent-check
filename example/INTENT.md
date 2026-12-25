# What jrpcx is meant to do

jrpcx is for Python developers who need to talk to a JSON-RPC 2.0 server, for example an MCP or A2A server. It lets them call remote methods as if they were ordinary Python methods, from normal or async code, and turns the server's errors into Python exceptions. It is a client only: it does not help anybody build a server.

## What a user can rely on

1. **A remote method is called like a Python method, and its result comes back.** `client.add(1, 2)` calls `add` and returns the plain result. Dotted names work too: `client.system.listMethods()` calls `system.listMethods`. (`README.md:50-58`, `src/jrpcx/_client.py:173-184`, `tests/test_client.py:148-177`)

2. **Any method name can be called with `client.call(name, params)`.** This covers names that are not valid Python, such as `tools/list`, and names the client uses itself, such as `close`. Parameters are given as one list or one dictionary. (`README.md:61-66`, `src/jrpcx/_client.py:358-365`, `tests/test_proxy.py:52-59`)

3. **An error from the server is raised, never returned as a result.** The exception carries the server's code, message and extra data. The standard codes have their own classes, such as `MethodNotFoundError` and `InvalidParamsError`. (`README.md:101-117`, `src/jrpcx/_models.py:100-109`, `src/jrpcx/_exceptions.py:178-193`, `tests/test_client.py:142-146`)

4. **One `except jrpcx.JSONRPCError` catches every failure that jrpcx reports about a call.** Below it, a user can tell apart a failed connection, a broken protocol and an error from the server. Wrong use of the library raises ordinary Python errors instead. (`README.md:360-376`, `src/jrpcx/_exceptions.py:24-133`, `tests/test_exceptions.py:38-56`)

5. **Network trouble arrives as a jrpcx exception.** A timeout raises `TimeoutError`, a failed connection `ConnectionError`, and a bad HTTP status `HTTPStatusError` with the status code. All three are `TransportError`s. (`README.md:362-365`, `src/jrpcx/_transports/_http.py:48-59`)

6. **A reply that is not valid JSON-RPC 2.0 raises an error and is not passed on as a result.** The error is a `ProtocolError`. (`docs/research/FEATURES_ROADMAP.md:1405`, `src/jrpcx/_client.py:129-143`, `src/jrpcx/_models.py:113-118`, `tests/test_client.py:89-97`)

7. **Everything works in both normal and async code.** `Client` and `AsyncClient` offer the same calls, notifications, batches, hooks, middleware and typed results. (`README.md:28`, `README.md:68-76`, `src/jrpcx/_client.py:293-598`)

8. **A user can limit how long a call may take.** `timeout` on the client applies to all its requests, and `timeout` on a single `call` replaces it for that call. `jrpcx.Timeout` sets separate limits for connecting, reading, writing and waiting for a free connection. (`README.md:97`, `docs/research/FEATURES_ROADMAP.md:630-642`, `src/jrpcx/_client.py:363`, `src/jrpcx/_config.py:9-28`)

9. **Headers and login details given to the client go out with every HTTP request.** This is how a user passes a bearer token, or a user name and password. (`README.md:93-98`, `src/jrpcx/_transports/_http.py:28-37`)

10. **A closed client stays closed.** A `with` block closes the client at the end, also after an error; without one, the user calls `close()` or `aclose()`. Closing twice is harmless, and any later call raises `RuntimeError`. (`README.md:78-86`, `src/jrpcx/_client.py:154-156`, `src/jrpcx/_client.py:431-441`, `tests/test_lifecycle.py:25-69`)

11. **A notification is sent without waiting for an answer from the method.** `client.notify.log_event(...)` returns nothing and sends no id. If the message cannot be delivered, that still raises. (`README.md:139-151`, `src/jrpcx/_client.py:385-399`, `tests/test_notifications.py:64-109`)

12. **Several calls can go out in one round trip.** Calls and notifications made inside `with client.batch() as batch:` are sent together when the block ends. If the block raises, nothing is sent, and an empty batch sends nothing. (`README.md:160-178`, `src/jrpcx/_batch.py:288-303`, `tests/test_batch.py:195-262`)

13. **One failed call in a batch does not hide the others.** `batch.results` lists successes and errors separately. Only `values()` raises, at the first error. (`README.md:174-176`, `src/jrpcx/_batch.py:37-65`, `tests/test_batch.py:264-273`)

14. **Each answer in a batch can be matched to its call.** Adding a call returns its id, and `batch.results.by_id(id)` gives the answer for it, or `None` if there is none. (`src/jrpcx/_batch.py:52-54`, `src/jrpcx/_batch.py:243-253`, `tests/test_batch.py:206-215`)

15. **Positional arguments are sent as a list and named arguments as an object.** Mixing both in one method-style call raises `TypeError` and sends nothing, because JSON-RPC cannot express it. (`README.md:51-55`, `src/jrpcx/_client.py:212-226`, `tests/test_proxy.py:73-81`)

16. **A user can define an exception for a server's own error code.** A subclass of `jrpcx.ServerError` with a `CODE` is raised whenever the server returns that code. No other registration is needed. (`README.md:272-286`, `src/jrpcx/_exceptions.py:129-133`, `tests/test_typed_errors.py:42-79`)

17. **A result can be turned into the user's own type.** `result_type=` on `call` accepts a dataclass, a Pydantic model or any function that takes the raw result. (`README.md:308-324`, `src/jrpcx/_client.py:381-382`, `tests/test_result_type.py:28-61`)

18. **Failed calls can be retried automatically, if the user asks for it.** `retry` and `async_retry` repeat a call up to the chosen number of times, with a fixed, exponential or Fibonacci wait. They repeat transport failures by default, and server errors only for the codes the user lists. When the attempts run out, the last error is raised. (`README.md:221-251`, `src/jrpcx/middleware/_retry.py:63-119`, `tests/test_retry.py:64-166`)

19. **Middleware can change, answer or observe each single call.** It receives the request and may alter it, pass it on, or return its own response. Several run in the order given, the first one outermost. Notifications and batches do not pass through it. (`README.md:191-219`, `src/jrpcx/_middleware.py:25-37`, `tests/test_middleware.py:60-134`, `tests/test_cross_feature_integration.py:314-322`, `tests/test_cross_feature_integration.py:350-364`)

20. **Hooks let a user watch requests, responses and failures.** An error sent by the server reaches the `response` hook; the `error` hook is for calls that got no usable response. An unknown hook name is refused when the client is created. (`README.md:119-137`, `src/jrpcx/_client.py:72-90`, `src/jrpcx/_client.py:370-380`, `tests/test_hooks.py:63-106`)

21. **Requests and responses can be logged with one line each.** `log_request` and `log_response` write to the user's own logger, at debug level unless told otherwise, and shorten long values. (`README.md:253-270`, `src/jrpcx/_logging.py:12-73`, `tests/test_logging_helpers.py:18-78`)

22. **Values that JSON does not know can be sent with a custom encoder.** `json_encoder` takes a `json.JSONEncoder` subclass, for `Decimal` or dates for example. `json_decoder` does the same for replies. (`README.md:39`, `src/jrpcx/_client.py:55-56`, `src/jrpcx/_client.py:352-354`, `tests/test_serialization.py:28-73`)

23. **Code that uses jrpcx can be tested without a server.** `MockTransport` and `AsyncMockTransport` pass each single call to a function that the user writes, and no network is used. (`README.md:326-343`, `src/jrpcx/_transports/_mock.py:18-69`, `tests/test_mock_transport.py:22-83`)

24. **HTTP can be replaced by another way of sending messages.** A user subclasses `BaseTransport` or `AsyncBaseTransport` and writes one method that takes the request bytes and returns the reply bytes. (`README.md:345-356`, `src/jrpcx/_transports/__init__.py:12-41`, `tests/test_transports.py:24-48`)

25. **It needs Python 3.12 or newer, installs only httpx, and is fully typed.** Type checkers see the types of the package, which passes `mypy --strict`. (`pyproject.toml:6-10`, `pyproject.toml:32-36`, `.github/workflows/ci.yml:30-31`)

## Where documents, tests and code disagree

Code that does not do what is meant:

- **Timeout for one call (8):** the plan shows `client.call("slow_method", timeout=60.0)` (`docs/research/FEATURES_ROADMAP.md:639`), but `call` accepts `timeout` and never uses it (`src/jrpcx/_client.py:363-383`, `src/jrpcx/_client.py:519-539`). The tests check only a helper that no call uses (`tests/test_client.py:119-132`). The entry follows the plan.
- **Separate timeouts (8):** `Timeout` promises "granular control" (`src/jrpcx/_config.py:10`), but only `read` reaches HTTP, where it is used for all four limits (`src/jrpcx/_client.py:328-338`, `src/jrpcx/_client.py:482-492`). `Timeout(connect=5)` therefore sets no limit at all. The entry follows `Timeout`.
- **Dataclass and Pydantic results (17):** the README passes a dataclass directly (`README.md:322`), but the code calls it with the whole dictionary as its one argument (`src/jrpcx/_client.py:382`). In the README example, `result.content` would be the whole dictionary, without an error; a Pydantic model would refuse the argument. The test avoids this with `lambda d: User(**d)` (`tests/test_result_type.py:32`). The entry follows the README.
- **Invalid replies (6):** the plan says that invalid responses raise `ProtocolError` (`docs/research/FEATURES_ROADMAP.md:1405`). The code accepts a reply with neither result nor error and returns an internal `UNSET` value, accepts a reply with a different id, and fails with `KeyError` if an error has no code (`src/jrpcx/_models.py:50-56`, `src/jrpcx/_models.py:120-132`). The entry follows the plan.

README examples that do not work with the code:

- **Named arguments to `call` (2):** `client.call("tools/call", name=..., arguments=...)` (`README.md:22`, `README.md:55`, `README.md:75`) raises `TypeError`, because `call` takes one `params` value (`src/jrpcx/_client.py:358-365`). The entry follows the code.
- **Mixed arguments (15):** `client.notify.log_event("user_login", user_id=42)` (`README.md:147`, `README.md:157`) raises `TypeError` (`src/jrpcx/_client.py:217-221`). The entry follows the code and `tests/test_proxy.py:73-81`.
- **Encoder (22):** the README passes a function (`README.md:296-304`), but the code and the tests need a `JSONEncoder` class (`src/jrpcx/_client.py:55`, `tests/test_serialization.py:18-34`). The entry follows the code.
- **Batch ids (14):** the README looks up `by_id("1")` (`README.md:177`), but default ids are the numbers 1, 2, 3 (`src/jrpcx/_id_generators.py:13-21`), so this finds nothing. The entry follows the code.
- **Batch class names (13):** the README lists `jrpcx.BatchContext` and `jrpcx.BatchResults` (`README.md:386-387`). Neither exists; the package exports only `BatchResult` (`src/jrpcx/__init__.py:49`). The entries name neither.
- **Retry codes (18):** the README passes a list (`README.md:234`), while the declared type is a set (`src/jrpcx/middleware/_retry.py:69`). A list works, but a type checker rejects it. The entry does not say which.

Other differences:

- **Default timeout (8):** the plan promises 30 seconds (`docs/research/FEATURES_ROADMAP.md:63`), but without a `timeout` the client waits forever (`src/jrpcx/_client.py:301`, `src/jrpcx/_transports/_http.py:33-37`). The entry names no default.
- **Context on exceptions (3):** the module says that all exceptions carry the request and response (`src/jrpcx/_exceptions.py:3`), but they are always `None` (`src/jrpcx/_models.py:105-109`). The entry promises only code, message and data.
- **Secrets in logs (21):** the plan speaks of sanitised parameters and redaction (`docs/research/FEATURES_ROADMAP.md:930-932`), but parameters are logged as they are, only shortened (`src/jrpcx/_logging.py:28-29`, `src/jrpcx/_logging.py:68-73`). The entry promises no redaction.
- **Batch refused as a whole (13):** the plan asks for full JSON-RPC 2.0 compliance (`docs/research/FEATURES_ROADMAP.md:57`), under which a server may answer a bad batch with one error object. The code then raises `InvalidResponseError` and drops the server's message (`src/jrpcx/_batch.py:141-144`). The entry does not cover this case.
- **Testing batches (23):** the README says "Test your code without a server" (`README.md:41`), but `MockTransport` reads each message as a single call (`src/jrpcx/_transports/_mock.py:27-33`), and the project's own batch tests had to extend it (`tests/test_batch.py:105-145`). The entry promises single calls only.
- **MCP and A2A:** the README claims "First-class support" (`README.md:3`), but nothing in `src/` is specific to either; they appear only in examples (`README.md:18-22`). There is no entry for it.

## Questions for the owner

1. What should happen when no timeout is given: wait forever, as today, or stop after 30 seconds, as planned? (8)
2. Should `call` accept named arguments, as the README shows, or is the README wrong? (2)
3. Should batches also use the custom encoder, the hooks and the middleware? Today they use none of them, and a value that needs the encoder fails. (12, 19, 20, 22)
4. Should `values()` follow the order of the calls? Today it follows the order of the server's reply, which JSON-RPC leaves open, and a missing answer is not reported. (13, 14)
5. Should exceptions carry the request and response? (3)
6. Must the logging helpers hide secrets such as tokens? (21)
7. Should a retry repeat every transport failure? Today that includes a timeout, where the server may already have done the work, and HTTP errors such as 401 that will not change. (18)
8. Should `MockTransport` answer batches? (23)
9. Is "first-class support" for MCP and A2A a promise, and what does it include beyond plain JSON-RPC calls?
10. May users choose how ids are made? The client takes an `id_generator`, but the README does not mention it, and the ready-made generators are not public (`src/jrpcx/_client.py:49`, `src/jrpcx/_id_generators.py:13-33`).
