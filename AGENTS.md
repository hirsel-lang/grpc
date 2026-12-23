# Working on hirsel.ai/grpc

- Write "Hirsel" in prose. Commits use the maintainer's identity only and carry no AI
  attribution or trailers.
- Check every change with `hirsel test . --all --frozen --grant Tasks --grant Net`, and the same
  for `server`. `grpc` must reach only Net, Clock and Tasks; what needs Cores or Stderr
  belongs in `server/` (`hirsel.ai/grpc_server`). CI
  (`.github/workflows/laws.yml`) runs the laws, audits a packed consumer with the
  shared consumer tool, then installs grpc-go, tonic and grpcurl at their pins and runs
  `tools/interop`.
- grpc sits on `hirsel.ai/h2`. Keepalive PINGs, PING-abuse strikes, the stream deadline,
  the reset of a cancelled handler and the answer to a failed handler are h2's. Do not
  build a PING loop, a reset watcher or a task per call here.
- The API is bytes. Typed stubs come from `protoc-gen-hirsel --hirsel_opt=grpc`
  (hirsel-lang/proto), and the files under `examples/interop` beside `main.hirsel` are its
  output. After a generator change, raise the proto `ref` in the interop job of `laws.yml` and
  regenerate with `tools/check-generated <protoc> <plugin> --write`. Never edit or format
  them by hand.
- Module `wire` must stay pure: no capability, handle or function value in any exported
  signature.
- Laws: a new law must catch a real bug that no existing law catches, and must take its
  expected values from the protocol document (PROTOCOL-HTTP2), grpc-go's tables or a hand
  derivation. Never from this code. Add cases to the three harnesses (`laws/wire_laws`,
  `client_laws`, `server_laws`) or to the interop cases, and do not start new files.
- Interop behaviour is settled by the peers. When the protocol document leaves an answer
  open, do what grpc-go does and say so where the answer is given.
- Reference material (grpc-go, tonic, the protocol documents) is read from clones outside
  the repository and never committed.
