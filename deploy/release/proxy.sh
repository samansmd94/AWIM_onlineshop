#!/bin/sh
set -eu
case "$AWIM_PROFILE" in
    local) AWIM_REALM=off ;;
    staging) test -s /certs/htpasswd && test -r /certs/htpasswd || exit 1
             AWIM_REALM=Restricted ;;
    *) exit 1 ;;
esac
export AWIM_REALM
envsubst '$AWIM_HOST $AWIM_PORT $AWIM_REALM' < /template > /tmp/nginx.conf
exec nginx -c /tmp/nginx.conf -g 'daemon off;'
