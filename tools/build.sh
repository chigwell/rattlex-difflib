#!/usr/bin/env bash
# Build the CPython image with the v0.0.2 compiler. This is a runtime
# build only. The AnTT target is independent of the C/Python link.
set -euo pipefail
cd "$(dirname "$0")/.."
rx=${RX_ROOT:-../rattlex/rattlex}
compiler=${RATTLEX:-$rx/build/rattlex}
lib=$rx/library
py=${PYTHON:-python3}
mode=${MODE:-dev}
out=.build/$mode
mkdir -p "$out"
flags=()
case $mode in
  release) flags+=(-O3) ;;
  dev) ;;
  *) exit 2 ;;
esac
options=(--library-crates core,os,access,heap,global,alloc,std)
bodies=()
objects=()
compile() {
    local name=$1 src=$2 dep
    shift 2
    local base=$out/$name
    local args=("${options[@]}" --crate-name "$name")
    for dep; do
        args+=(--interface "$out/$dep.rti" --codegen-interface "$out/$dep.rtc")
    done
    if [[ $name == rxdiff || ! -s $base.rto || $compiler -nt $base.rto || $src -nt $base.rto ]]; then
        "$compiler" interface "${args[@]}" --output "$base.rti" --codegen-output "$base.rtc" "$src"
        "$compiler" bodies "${args[@]}" --output "$base.rtb" "$src"
        "$compiler" object "${options[@]}" --crate-name "$name" --output "$base.rto" "${flags[@]}" "$base.rtb" "${bodies[@]}"
    fi
    bodies+=("$base.rtb")
    objects+=("$base.rto")
}
compile core "$lib/core/src/lib.rt"
compile os "$lib/os/src/lib.rt" core
compile access "$lib/access/src/lib.rt" core os
compile heap "$lib/heap/src/lib.rt" core access os
compile global "$lib/global/src/lib.rt" core
compile alloc "$lib/alloc/src/lib.rt" core global
compile std "$lib/std/src/lib.rt" core access alloc global heap os
if [[ ${1:-} == std ]]; then exit 0; fi
compile rxdiff src/extension.rt core std
"$compiler" imports "${options[@]}" --crate-name rxdiff --output "$out/imports.o" "${objects[@]}"
inc=$("$py" -c 'import sysconfig; print(sysconfig.get_path("include"))')
suffix=$("$py" -c 'import sysconfig; print(sysconfig.get_config_var("EXT_SUFFIX"))')
gcc -std=c11 -Wall -Werror -O3 -shared -fPIC -I"$inc" bindings/module.c "$out/imports.o" \
    -Wl,-z,nodelete -Wl,--version-script=bindings/exports.map -pthread -o "$out/image.so"
"$compiler" link --unproved "${options[@]}" --crate-name rxdiff --output "$out/joined.so" --image "$out/image.so" "${objects[@]}"
install -m 755 "$out/joined.so" "bindings/python/rattlex_difflib/_native$suffix"
gcc -shared -Wl,-z,nodelete -pthread "$out/imports.o" -o "$out/native-image.so"
"$compiler" link --unproved "${options[@]}" --crate-name rxdiff --output "$out/libdifflib.so" --image "$out/native-image.so" "${objects[@]}"
