#!/bin/sh
# Supply the host's CA trust to the unchanged canonical font toolchain.
if [ "$1" = run ]; then
  shift
  exec /usr/local/bin/docker run \
    --mount type=bind,source=/etc/ssl/certs/ca-certificates.crt,target=/audit-ca.crt,readonly \
    --env PIP_CERT=/audit-ca.crt "$@"
fi
exec /usr/local/bin/docker "$@"
