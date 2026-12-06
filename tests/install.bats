#!/usr/bin/env bats
setup() { REPO="$(cd "$BATS_TEST_DIRNAME/.." && pwd)"; }
@test "install help is available without Fedora or privileges" {
  run bash "$REPO/install.sh" --help
  [ "$status" -eq 0 ]
  [[ "$output" == *--skip-windows* ]]
}
@test "unknown option fails before installation" {
  run bash "$REPO/install.sh" --not-valid
  [ "$status" -ne 0 ]
  [[ "$output" == *"Opcion desconocida"* ]]
}
@test "uninstall help describes retained dependencies" {
  run bash "$REPO/uninstall.sh" --help
  [ "$status" -eq 0 ]
  [[ "$output" == *"No elimina paquetes"* ]]
}
@test "verified SHA256 accepts valid data and rejects mismatch" {
  run bash -c 'source "$1/scripts/common.sh"; verify_sha256 "$(sha256sum "$1/VERSION" | cut -d" " -f1)" "$1/VERSION"' _ "$REPO"
  [ "$status" -eq 0 ]
  run bash -c 'source "$1/scripts/common.sh"; verify_sha256 invalid "$1/VERSION"' _ "$REPO"
  [ "$status" -ne 0 ]
}
