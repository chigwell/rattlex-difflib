#!/bin/sh
# Compile the public library and a separate consumer, without C or Python.
set -eu
cd "$(dirname "$0")/.."
rx=${RX_ROOT:-../rattlex/rattlex}
compiler=${RATTLEX:-$rx/build/rattlex}
out=.build/release
mkdir -p "$out"

# At -O3, build can consume the interfaces and bodies from tools/build.sh std.
# A fresh checkout, including the compiler-only Docker image, also works.
lib=$rx/library
set --
for crate in core os access heap global alloc std; do
    if [ ! -s "$out/$crate.rti" ] || [ ! -s "$out/$crate.rtb" ]; then
        set -- "core=$lib/core/src/lib.rt" "os=$lib/os/src/lib.rt,core" \
            "access=$lib/access/src/lib.rt,core,os" "heap=$lib/heap/src/lib.rt,core,access,os" \
            "global=$lib/global/src/lib.rt,core" "alloc=$lib/alloc/src/lib.rt,core,global" \
            "std=$lib/std/src/lib.rt,core,access,alloc,global,heap,os"
        break
    fi
    set -- "$@" "$crate=$out/$crate.rti"
done
"$compiler" build --unproved -O3 --crate-name smoke --output "$out/smoke" \
    --library-crates core,os,access,heap,global,alloc,std "$@" \
    rattlex_difflib=src/lib.rt,core,std smoke=integration/main.rt,core,std,rattlex_difflib
exec "$out/smoke"
