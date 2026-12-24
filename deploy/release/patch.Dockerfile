# Build only against the reviewed Debian 13 base images.
FROM postgres:17 AS database
RUN apt-get -o APT::Update::Error-Mode=any update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --only-upgrade \
       libc-bin libc-l10n libc6 libssl3t64 locales login.defs openssl openssl-provider-legacy passwd \
    && rm -rf /var/lib/apt/lists/*

FROM nginx:stable AS proxy
RUN apt-get -o APT::Update::Error-Mode=any update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --only-upgrade \
       libc-bin libc6 login.defs passwd \
    && rm -rf /var/lib/apt/lists/*
