#!/bin/zsh
# D1/D2: no plug-in under ~/claude holds its own copy of the look, and there are at most three finishes.
cd "${0:A:h}/.."
bad=$(find ~/claude -name LeverLook.h -not -path "$PWD/*" -not -path "*/build/*" -not -path "*/third_party/lever-design/*" 2>/dev/null)   # a pinned submodule is the same repo, not a copy
[[ -z "$bad" ]] && echo "PASS no copies of LeverLook.h" || { echo "FAIL copies:"; echo "$bad"; exit 1; }
bad=$(find ~/claude -name "plate-alu@2x.png" -not -path "$PWD/*" -not -path "*/build/*" -not -path "*/third_party/lever-design/*" 2>/dev/null)
[[ -z "$bad" ]] && echo "PASS no copies of the materials" || { echo "FAIL copies:"; echo "$bad"; exit 1; }
n=$(grep -o "enum class Finish {[^}]*}" LeverLook.h | tr ',' '\n' | wc -l | tr -d ' ')
(( n <= 3 )) && echo "PASS $n finishes" || { echo "FAIL $n finishes (D2: two or three)"; exit 1; }
