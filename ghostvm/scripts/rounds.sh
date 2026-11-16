# Sourced by vmx and build.sh. rounds KIND APP: logs one build or guest round for that .app, and when the same .app has
# had 3 or more builds or 6 or more guest jobs in the last 20 minutes, prints a hint to try the fix outside the app first.
# (One build and two or three films is a normal check, so it stays quiet.)
rounds() {
  [ -n "$2" ] || return 0
  log="${VMX_ROUNDS_LOG:-/tmp/vmx-rounds.log}"; now=$(date +%s)
  printf '%s\t%s\t%s\n' "$now" "$1" "$2" >> "$log" 2>/dev/null || return 0
  n=$(/usr/bin/awk -F'\t' -v t=$((now - 1200)) -v a="$2" -v k="$1" '$1 >= t && $3 == a && $2 == k' "$log" | wc -l | tr -d ' ')
  lim=3; [ "$1" = job ] && lim=6
  [ "$n" -ge $lim ] && echo "vmx: hint: $1 number $n on $(basename "$2") in 20 min. Each costs 20 to 60 s. While you are still looking for the fix, try it in your scratchpad first (a small script or a copy of the code, or \$S test --filter), and come back to the app only to confirm a fix." >&2
  [ $((now % 50)) = 0 ] && /usr/bin/awk -F'\t' -v t=$((now - 1200)) '$1 >= t' "$log" > "$log.$$" 2>/dev/null && mv "$log.$$" "$log"
  return 0
}
