# hirsel.ai/grpc_server

gRPC server groups for Hirsel: [`hirsel.ai/grpc`](../README.md) in bounded units on several cores,
through [`hirsel.ai/h2_server`](https://github.com/hirsel-lang/h2/tree/main/server). It needs
`Cores` and `Stderr` besides the rights of `grpc`.

A program adds three packages: this one, [`grpc`](../README.md#which-package-to-add) for its
router and handlers, and `h2_server` for `ServerLimits` and `Control`. A client needs none of
this and adds `grpc` and `h2`.

```
pub fn serve[X: cross, S: shareable + send](take listeners: List[Listener], clock: Clock,
    tasks: Tasks, err: Stderr, take identities: List[std.https.Identity],
    limits: h2_server.ServerLimits, take control: h2_server.Control, take seeds: List[X],
    make: fn(take X, u64) -> Option[(grpc.ServerConfig, grpc.Router[S], S)] waits)
    -> Result[(), h2.conn.Error] waits
```

Give `serve` one seed for each HTTP/2 unit. The factory receives that seed and the
zero-based index and builds the configuration, router and state locally. Returning
`None` aborts startup for all units. Use the capacity-one ready and stop channels
in `h2_server.Control` to wait for all units and drain calls by a common deadline.
A program that calls `serve` declares a `Cores` entry parameter. Use `--grant Cores=0`
with `control.cores = None` or grant at least one core per dedicated unit.

An unhandled trap or exhausted handler budget returns INTERNAL, and `serve` writes its kind and
site to `err`, at most once per kind per second, without request data or failure text. No
connection waits for stderr.

Handlers, routers, `ServerConfig` and the room for large messages are those of
[`grpc`](../README.md#server).

## Capability row

```
("grpc_server", Published(package: "hirsel.ai/grpc_server", major: 2, root: "sha256:…", locator: …,
    authority: [Net, Clock, Tasks, Secret, Cores, Stderr])),
```
