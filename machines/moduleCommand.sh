# Defines the module command in a shell that lacks it (a non-interactive ssh shell); fails without it.
if ! type module > /dev/null 2>&1; then
  source /etc/profile > /dev/null 2>&1
fi
type module > /dev/null 2>&1 || { echo "no module command, even after /etc/profile" >&2; return 1; }
