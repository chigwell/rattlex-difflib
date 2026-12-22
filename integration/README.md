# Native Rattlex consumer

`main.rt` imports the public `rattlex_difflib` crate. It checks matching,
ranking, patch rendering, restoration and HTML escaping. No Python extension,
interpreter or C compiler is needed to build or run the executable.

From the package root on x86-64 Linux, with Rattlex v0.0.2 installed at
`../rattlex/rattlex`, run `tools/native.sh`. The script reuses the interfaces
and bodies from `MODE=release tools/build.sh std` when available. Otherwise it
compiles the standard library from source. Run `.build/release/smoke` again
to repeat the assertions without rebuilding.

With a local copy of the compiler image, use the following command from
the package root.

```sh
docker run --rm --pull=never --network none --platform linux/amd64 \
  --user "$(id -u):$(id -g)" -v "$PWD:/work" -w /work \
  -e RX_ROOT=/opt/rattlex -e RATTLEX=/usr/local/bin/rattlex \
  --entrypoint /bin/sh rattlex/rattlex:v0.0.2 tools/native.sh
```

The same consumer is a separate Bazel module. With the sibling toolchain
installed, run these commands from the package root.

```sh
rpack check
cd integration
rpack check
bazel run //:smoke
```

The executable tests runtime behavior. Run `bazel build //verify:all` from
the package root for the separate AnTT checks.
