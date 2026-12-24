# Phase 8A package findings, 2026-12-24

Grype 0.124.0 package matches. Each row remains open for reachability and vendor review. A dash means no fixed version supplied. Review each fix against the supported image line, rebuild separately and rescan before deployment.

|Image|Severity|Advisory|Package|Installed|Fix|Review boundary|
|---|---|---|---|---|---|---|
postgres|Negligible|CVE-2011-3389|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-119586|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-148636|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-148636|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-148636|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-148636|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Critical|CVE-2026-151129|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Critical|CVE-2026-151129|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Critical|CVE-2026-151129|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Critical|CVE-2026-151129|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Critical|CVE-2026-151128|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Critical|CVE-2026-151128|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Critical|CVE-2026-151128|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Critical|CVE-2026-151128|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-137717|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-137717|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-137717|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-137717|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-144714|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-144714|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-144714|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-144714|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-74860|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|High|CVE-2026-95619|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-95619|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-95619|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-84785|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-84785|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-84785|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-150246|login.defs|1:4.17.4-2|1:4.17.5-0+deb13u1|Base package, reachability unconfirmed
postgres|High|CVE-2026-150246|passwd|1:4.17.4-2|1:4.17.5-0+deb13u1|Base package, reachability unconfirmed
postgres|High|CVE-2026-82560|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-82560|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-82560|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-82560|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-9538|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-9538|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-9538|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-9538|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2025-69720|libncursesw6|6.5+20250216-2|-|Base package, reachability unconfirmed
postgres|High|CVE-2025-69720|libtinfo6|6.5+20250216-2|-|Base package, reachability unconfirmed
postgres|High|CVE-2025-69720|ncurses-base|6.5+20250216-2|-|Base package, reachability unconfirmed
postgres|High|CVE-2025-69720|ncurses-bin|6.5+20250216-2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-124709|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-124709|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-124709|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-107494|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-107494|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-107494|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Negligible|CVE-2017-17740|libldap2|2.6.10+dfsg-1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-121481|libssl3t64|3.5.9-1~deb13u1|-|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-121481|openssl|3.5.9-1~deb13u1|-|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-121481|openssl-provider-legacy|3.5.9-1~deb13u1|-|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-114691|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-114691|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-114691|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-95692|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-95692|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-95692|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-102010|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-102010|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-102010|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-24882|dirmngr|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-24882|gnupg|2.4.7-21+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-24882|gnupg-l10n|2.4.7-21+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-24882|gpg|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-24882|gpg-agent|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-24882|gpgconf|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-24882|gpgsm|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Critical|CVE-2026-6653|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Medium|CVE-2026-131917|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-131917|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-131917|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-131917|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-144713|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-144713|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-144713|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-144713|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-127040|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-107708|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-107708|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-107708|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-107708|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-107778|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-107778|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-107778|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-107778|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-154740|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-107496|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-107496|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-107496|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-120664|libssl3t64|3.5.9-1~deb13u1|-|Runtime component, prioritize applicability review
postgres|High|CVE-2026-120664|openssl|3.5.9-1~deb13u1|-|Runtime component, prioritize applicability review
postgres|High|CVE-2026-120664|openssl-provider-legacy|3.5.9-1~deb13u1|-|Runtime component, prioritize applicability review
postgres|High|CVE-2026-154739|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2018-20796|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2018-20796|libc-l10n|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2018-20796|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2018-20796|locales|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-119378|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-107161|libsasl2-2|2.1.28+dfsg1-9|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-107161|libsasl2-modules-db|2.1.28+dfsg1-9|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-5704|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-119374|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-3184|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-3184|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-3184|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-3184|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-3184|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-3184|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-3184|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-3184|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-3184|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-144716|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-144716|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-144716|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-144716|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-40558|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-40558|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-40558|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-40558|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Negligible|CVE-2015-3276|libldap2|2.6.10+dfsg-1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-146837|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-146837|libc-l10n|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-146837|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-146837|locales|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-88823|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-88823|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-88823|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-119373|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-119591|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-121482|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-84786|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-121482|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-84786|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-121482|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-84786|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-138338|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-138338|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-138338|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-138338|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-124024|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-124024|libc-l10n|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-124024|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-124024|locales|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Low|CVE-2026-124851|libzstd1|1.5.7+dfsg-1|1.5.7+dfsg-1+deb13u1|Base package, reachability unconfirmed
postgres|Low|CVE-2026-124851|zstd|1.5.7+dfsg-1|1.5.7+dfsg-1+deb13u1|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-120666|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-120666|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-120666|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-121758|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-121758|libc-l10n|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-121758|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-121758|locales|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|High|CVE-2026-95691|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-95691|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-95691|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-127039|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-119379|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-121757|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-121757|libc-l10n|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-121757|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-121757|locales|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-154742|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-137068|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|High|CVE-2026-84243|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|High|CVE-2026-84243|libc-l10n|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|High|CVE-2026-84243|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|High|CVE-2026-84243|locales|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-127231|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-119375|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-119376|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2005-2541|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-54411|libpam-modules|1.7.0-5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-54411|libpam-modules-bin|1.7.0-5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-54411|libpam-runtime|1.7.0-5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-54411|libpam0g|1.7.0-5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-156328|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-156329|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-115456|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-115456|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-115456|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-156332|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78408|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78408|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78408|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78408|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78408|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78408|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78408|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78408|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78408|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-136270|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|High|CVE-2026-136270|libc-l10n|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|High|CVE-2026-136270|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|High|CVE-2026-136270|locales|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-88822|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-88822|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-88822|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-131918|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-131918|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-131918|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-131918|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-156334|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-95690|libssl3t64|3.5.9-1~deb13u1|-|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-95690|openssl|3.5.9-1~deb13u1|-|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-95690|openssl-provider-legacy|3.5.9-1~deb13u1|-|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-156182|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|High|CVE-2026-76642|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-76642|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-76642|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-76642|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-76642|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-76642|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-76642|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-76642|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-76642|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-119371|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78409|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78409|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78409|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78409|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78409|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78409|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78409|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78409|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78409|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-156335|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-156327|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010022|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010022|libc-l10n|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010022|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010022|locales|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010024|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010024|libc-l10n|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010024|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010024|locales|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-154741|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010023|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010023|libc-l10n|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010023|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010023|locales|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-86143|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|High|CVE-2026-146838|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-146838|libc-l10n|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-146838|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-146838|locales|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2024-7883|libllvm19|1:19.1.7-3+b1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78410|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78410|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78410|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78410|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78410|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78410|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78410|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78410|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-78410|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-145576|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-126765|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Low|CVE-2026-126765|libc-l10n|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Low|CVE-2026-126765|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Low|CVE-2026-126765|locales|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-137067|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Medium|CVE-2026-135901|login.defs|1:4.17.4-2|1:4.17.4-2+deb13u1|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-135901|passwd|1:4.17.4-2|1:4.17.4-2+deb13u1|Base package, reachability unconfirmed
postgres|High|CVE-2026-86144|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Low|CVE-2024-56433|login.defs|1:4.17.4-2|-|Base package, reachability unconfirmed
postgres|Low|CVE-2024-56433|passwd|1:4.17.4-2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-115819|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-115819|libc-l10n|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-115819|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-115819|locales|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-152923|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-137072|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Medium|CVE-2026-156330|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-156333|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2010-4756|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2010-4756|libc-l10n|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2010-4756|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2010-4756|locales|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-91094|dpkg|1.22.22|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-156331|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-35190|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-35190|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-35190|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Low|CVE-2026-145112|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-145112|libc-l10n|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-145112|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-145112|locales|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2020-15719|libldap2|2.6.10+dfsg-1|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-100290|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Low|CVE-2026-100290|libc-l10n|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Low|CVE-2026-100290|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Low|CVE-2026-100290|locales|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
postgres|Low|CVE-2026-148716|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-148716|libc-l10n|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-148716|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-148716|locales|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-125709|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-125709|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-125709|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-139842|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139842|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139842|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139842|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Negligible|CVE-2019-1010025|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010025|libc-l10n|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010025|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-1010025|locales|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-9192|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-9192|libc-l10n|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-9192|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2019-9192|locales|2.41-12+deb13u5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2015-9019|libxslt1.1|1.1.35-1.2+deb13u3|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-86140|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|High|CVE-2026-86142|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Medium|CVE-2026-145754|less|668-1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-13757|libp11-kit0|0.25.5-3|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-107493|libssl3t64|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-107493|openssl|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|High|CVE-2026-107493|openssl-provider-legacy|3.5.9-1~deb13u1|3.5.10-1~deb13u1|Runtime component, prioritize applicability review
postgres|Medium|CVE-2026-137082|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|High|CVE-2026-54369|libacl1|2.3.2-2+b1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-114690|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-114690|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-114690|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-119372|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-137069|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Medium|CVE-2026-139843|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139843|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139843|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139843|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2025-10911|libxslt1.1|1.1.35-1.2+deb13u3|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2025-6141|libncursesw6|6.5+20250216-2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2025-6141|libtinfo6|6.5+20250216-2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2025-6141|ncurses-base|6.5+20250216-2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2025-6141|ncurses-bin|6.5+20250216-2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2018-5709|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2018-5709|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2018-5709|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2018-5709|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|High|CVE-2026-86138|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Low|CVE-2025-11731|libxslt1.1|1.1.35-1.2+deb13u3|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2018-6829|libgcrypt20|1.11.0-7+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-18508|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-15534|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-15534|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-15534|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-15534|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-15059|libsystemd-shared|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-15059|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-15059|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-15059|systemd|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2021-45346|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-137075|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Medium|CVE-2026-139841|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139841|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139841|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139841|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-54371|libattr1|1:2.5.2-3|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-76781|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Medium|CVE-2026-139845|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139845|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139845|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Medium|CVE-2026-139845|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|High|CVE-2026-54370|libacl1|2.3.2-2+b1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-42250|libbz2-1.0|1.0.8-6|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-18938|libp11-kit0|0.25.5-3|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2011-3374|apt|3.0.4|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2011-3374|libapt-pkg7.0|3.0.4|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2025-68972|dirmngr|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2025-68972|gnupg|2.4.7-21+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2025-68972|gnupg-l10n|2.4.7-21+deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2025-68972|gpg|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2025-68972|gpg-agent|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2025-68972|gpgconf|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2025-68972|gpgsm|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-50812|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-50813|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2024-2236|libgcrypt20|1.11.0-7+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2024-26461|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2024-26461|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2024-26461|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2024-26461|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-119377|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-18477|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2007-5686|login.defs|1:4.17.4-2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2007-5686|passwd|1:4.17.4-2|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-145577|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-105712|dirmngr|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-105712|gnupg|2.4.7-21+deb13u1|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-105712|gnupg-l10n|2.4.7-21+deb13u1|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-105712|gpg|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-105712|gpg-agent|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-105712|gpgconf|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-105712|gpgsm|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-57062|dirmngr|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-57062|gnupg|2.4.7-21+deb13u1|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-57062|gnupg-l10n|2.4.7-21+deb13u1|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-57062|gpg|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-57062|gpg-agent|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-57062|gpgconf|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-57062|gpgsm|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2024-26458|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2024-26458|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2024-26458|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2024-26458|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Low|CVE-2026-86141|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Medium|CVE-2026-16742|libsystemd-shared|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-16742|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-16742|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Medium|CVE-2026-16742|systemd|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-115455|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-115455|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-115455|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2011-4116|libperl5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Negligible|CVE-2011-4116|perl|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Negligible|CVE-2011-4116|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Negligible|CVE-2011-4116|perl-modules-5.40|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
postgres|Negligible|CVE-2025-70873|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-129483|libsasl2-2|2.1.28+dfsg1-9|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-129483|libsasl2-modules-db|2.1.28+dfsg1-9|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2013-4392|libsystemd-shared|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2013-4392|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2013-4392|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2013-4392|systemd|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-0563|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-0563|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-0563|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-0563|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-0563|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-0563|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-0563|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-0563|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-0563|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31439|libsystemd-shared|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31439|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31439|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31439|systemd|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2017-18018|coreutils|9.7-3|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2017-14159|libldap2|2.6.10+dfsg-1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31437|libsystemd-shared|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31437|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31437|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31437|systemd|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31438|libsystemd-shared|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31438|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31438|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2023-31438|systemd|257.13-1~deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2025-5278|coreutils|9.7-3|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-3219|dirmngr|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-3219|gnupg|2.4.7-21+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-3219|gnupg-l10n|2.4.7-21+deb13u1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-3219|gpg|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-3219|gpg-agent|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-3219|gpgconf|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2022-3219|gpgsm|2.4.7-21+deb13u1+b5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-53910|diffutils|1:3.10-4|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-95184|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-137074|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Negligible|CVE-2026-137073|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Negligible|CVE-2026-88647|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-137898|libpam-modules|1.7.0-5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-137898|libpam-modules-bin|1.7.0-5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-137898|libpam-runtime|1.7.0-5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-137898|libpam0g|1.7.0-5|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-88648|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-95210|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-67693|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-22185|libldap2|2.6.10+dfsg-1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-13574|libllvm19|1:19.1.7-3+b1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-11979|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
postgres|Negligible|CVE-2026-56392|coreutils|9.7-3|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-56391|coreutils|9.7-3|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-13573|libllvm19|1:19.1.7-3+b1|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-102474|dash|0.5.12-12|-|Base package, reachability unconfirmed
postgres|Negligible|CVE-2026-102473|dash|0.5.12-12|-|Base package, reachability unconfirmed
postgres|Unknown|CVE-2026-144715|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Unknown|CVE-2026-144715|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Unknown|CVE-2026-144715|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
postgres|Unknown|CVE-2026-144715|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2011-3389|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2009-4487|nginx|1.30.9-1~trixie|-|Runtime component, prioritize applicability review
nginx|High|CVE-2026-119586|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-141133|nginx|1.30.9-1~trixie|-|Runtime component, prioritize applicability review
nginx|High|CVE-2026-92391|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-92391|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-86409|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-86409|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-148636|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|High|CVE-2026-92387|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-92387|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-87862|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-87862|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-137663|nginx|1.30.9-1~trixie|-|Runtime component, prioritize applicability review
nginx|Medium|CVE-2026-141132|nginx|1.30.9-1~trixie|-|Runtime component, prioritize applicability review
nginx|Critical|CVE-2026-151129|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|High|CVE-2026-124334|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-124334|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-151128|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|Medium|CVE-2026-141128|nginx|1.30.9-1~trixie|-|Runtime component, prioritize applicability review
nginx|Critical|CVE-2026-19931|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-19931|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-11856|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-11856|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-87863|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-92386|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-87863|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-92386|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-87864|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-87864|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-137992|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-92388|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-92388|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-141595|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-137717|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-137717|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-137717|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-137717|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-86414|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-86414|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-144714|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-144714|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-144714|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-144714|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-86410|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-86410|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-141596|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-92389|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-92389|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-10536|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-10536|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-107928|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-107928|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-9079|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-9079|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-74860|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|High|CVE-2026-107929|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-107929|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-18924|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-18924|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-141135|nginx|1.30.9-1~trixie|-|Runtime component, prioritize applicability review
nginx|Critical|CVE-2026-52490|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-111951|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-125700|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-111951|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-125700|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-95619|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-95619|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-95619|libgomp1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-95619|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-111878|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-111878|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-111954|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-111954|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-92390|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-92390|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-111950|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-111950|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-94266|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-94266|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-117610|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-8926|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-8926|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-150246|login.defs|1:4.17.4-2|1:4.17.5-0+deb13u1|Base package, reachability unconfirmed
nginx|High|CVE-2026-150246|passwd|1:4.17.4-2|1:4.17.5-0+deb13u1|Base package, reachability unconfirmed
nginx|High|CVE-2026-82560|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|High|CVE-2026-9538|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|High|CVE-2026-87865|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-87865|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2025-69720|libtinfo6|6.5+20250216-2|-|Base package, reachability unconfirmed
nginx|High|CVE-2025-69720|ncurses-base|6.5+20250216-2|-|Base package, reachability unconfirmed
nginx|High|CVE-2025-69720|ncurses-bin|6.5+20250216-2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-118370|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-115506|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-137951|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-80229|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-80229|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-113351|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-139881|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-13608|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-13608|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-80255|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-80255|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2017-17740|libldap2|2.6.10+dfsg-1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-121481|libssl3t64|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
nginx|Medium|CVE-2026-121481|openssl|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
nginx|Medium|CVE-2026-121481|openssl-provider-legacy|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
nginx|Medium|CVE-2026-114691|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-114691|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-114691|libgomp1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-114691|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-102010|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-102010|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-102010|libgomp1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-102010|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Critical|CVE-2026-6653|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Medium|CVE-2026-131917|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-131917|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-131917|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-131917|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-144713|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-144713|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-144713|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-144713|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-127040|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-107708|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-107708|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-107708|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-107708|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-107778|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-107778|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-107778|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-107778|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-12064|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-12064|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-154740|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-120664|libssl3t64|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
nginx|High|CVE-2026-120664|openssl|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
nginx|High|CVE-2026-120664|openssl-provider-legacy|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
nginx|High|CVE-2026-111952|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-111952|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-8932|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-8932|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-154739|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-134703|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2018-20796|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2018-20796|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-119378|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-82209|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-82209|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-107161|libsasl2-2|2.1.28+dfsg1-9|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-107161|libsasl2-modules-db|2.1.28+dfsg1-9|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-111480|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-111481|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-111482|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-111480|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-111481|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-111482|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-80230|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-80230|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-5704|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-119374|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2017-16232|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-3184|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-3184|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-3184|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-3184|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-3184|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-3184|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-3184|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-3184|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-3184|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-144716|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-144716|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-144716|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-144716|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-40558|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|Negligible|CVE-2015-3276|libldap2|2.6.10+dfsg-1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-146837|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-146837|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-119373|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-119591|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-138338|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-138338|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-138338|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-138338|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-124024|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-124024|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Low|CVE-2026-124851|libzstd1|1.5.7+dfsg-1|1.5.7+dfsg-1+deb13u1|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-121758|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-121758|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-127039|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-9545|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-9545|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-119379|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-141138|nginx|1.30.9-1~trixie|-|Runtime component, prioritize applicability review
nginx|High|CVE-2026-9080|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-9080|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-121757|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-121757|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-8458|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-8458|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-154742|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-137068|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|High|CVE-2026-84243|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|High|CVE-2026-84243|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-127231|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-119375|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-119376|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-124317|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2005-2541|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-54411|libpam-modules|1.7.0-5|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-54411|libpam-modules-bin|1.7.0-5|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-54411|libpam-runtime|1.7.0-5|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-54411|libpam0g|1.7.0-5|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-156328|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-156329|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-115456|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-115456|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-115456|libgomp1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-115456|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-156332|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78408|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78408|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78408|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78408|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78408|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78408|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78408|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78408|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78408|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-136270|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|High|CVE-2026-136270|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-131918|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-131918|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-131918|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-131918|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-156334|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-95690|libssl3t64|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
nginx|Medium|CVE-2026-95690|openssl|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
nginx|Medium|CVE-2026-95690|openssl-provider-legacy|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
nginx|Medium|CVE-2026-156182|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|High|CVE-2026-76642|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-76642|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-76642|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-76642|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-76642|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-76642|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-76642|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-76642|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-76642|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-119371|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78409|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78409|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78409|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78409|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78409|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78409|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78409|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78409|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78409|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-156335|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-156327|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2019-1010022|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2019-1010022|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2019-1010024|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2019-1010024|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-154741|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2019-1010023|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2019-1010023|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-86143|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|High|CVE-2026-146838|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-146838|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-88806|libx11-6|2:1.8.12-1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-88806|libx11-data|2:1.8.12-1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78410|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78410|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78410|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78410|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78410|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78410|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78410|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78410|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-78410|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-145576|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2017-9937|libjbig0|2.1-6.1+b2|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-126765|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Low|CVE-2026-126765|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-137067|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Medium|CVE-2026-135901|login.defs|1:4.17.4-2|1:4.17.4-2+deb13u1|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-135901|passwd|1:4.17.4-2|1:4.17.4-2+deb13u1|Base package, reachability unconfirmed
nginx|High|CVE-2026-86144|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Low|CVE-2024-56433|login.defs|1:4.17.4-2|-|Base package, reachability unconfirmed
nginx|Low|CVE-2024-56433|passwd|1:4.17.4-2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-115819|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-115819|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-152923|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-137072|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Medium|CVE-2026-156330|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-156333|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2010-4756|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2010-4756|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-91094|dpkg|1.22.22|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-156331|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-145112|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-145112|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2020-15719|libldap2|2.6.10+dfsg-1|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-100290|libc-bin|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Low|CVE-2026-100290|libc6|2.41-12+deb13u5|2.41-12+deb13u6|Base package, reachability unconfirmed
nginx|Low|CVE-2026-148716|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-148716|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-125709|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-125709|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-125709|libgomp1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-125709|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-139842|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|Negligible|CVE-2019-1010025|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2019-1010025|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-94283|libx11-6|2:1.8.12-1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-94283|libx11-data|2:1.8.12-1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2019-9192|libc-bin|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2019-9192|libc6|2.41-12+deb13u5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2015-9019|libxslt1.1|1.1.35-1.2+deb13u3|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-86140|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|High|CVE-2026-86142|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Medium|CVE-2026-13757|libp11-kit0|0.25.5-3|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-137082|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Medium|CVE-2025-66382|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-54369|libacl1|2.3.2-2+b1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2013-0337|nginx|1.30.9-1~trixie|-|Runtime component, prioritize applicability review
nginx|Medium|CVE-2026-114690|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-114690|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-114690|libgomp1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-114690|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-119372|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-137069|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Medium|CVE-2026-139843|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|Medium|CVE-2025-10911|libxslt1.1|1.1.35-1.2+deb13u3|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2025-6141|libtinfo6|6.5+20250216-2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2025-6141|ncurses-base|6.5+20250216-2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2025-6141|ncurses-bin|6.5+20250216-2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2018-5709|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2018-5709|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2018-5709|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2018-5709|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-86138|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Low|CVE-2025-11731|libxslt1.1|1.1.35-1.2+deb13u3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2022-1210|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2018-10126|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2018-6829|libgcrypt20|1.11.0-7+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-18508|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-15534|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|Medium|CVE-2026-15059|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-15059|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2021-45346|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-137075|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Medium|CVE-2026-139841|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|Medium|CVE-2026-54371|libattr1|1:2.5.2-3|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-76781|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Medium|CVE-2026-18495|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-139845|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|Medium|CVE-2026-94285|libx11-6|2:1.8.12-1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-94285|libx11-data|2:1.8.12-1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-94284|libx11-6|2:1.8.12-1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-94284|libx11-data|2:1.8.12-1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-94287|libxpm4|1:3.5.17-1+deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-128241|libexpat1|2.9.0-1~deb13u1|-|Base package, reachability unconfirmed
nginx|High|CVE-2026-54370|libacl1|2.3.2-2+b1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-42250|libbz2-1.0|1.0.8-6|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-18938|libp11-kit0|0.25.5-3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2011-3374|apt|3.0.4|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2011-3374|libapt-pkg7.0|3.0.4|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-50812|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-50813|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2024-2236|libgcrypt20|1.11.0-7+deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2024-26461|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2024-26461|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2024-26461|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2024-26461|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-119377|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-18477|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2007-5686|login.defs|1:4.17.4-2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2007-5686|passwd|1:4.17.4-2|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-145577|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-124335|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-124335|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2024-26458|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2024-26458|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2024-26458|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2024-26458|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Low|CVE-2026-86141|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Medium|CVE-2026-16742|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Medium|CVE-2026-16742|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-15079|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-15079|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2021-4214|libpng16-16t64|1.6.48-1+deb13u6|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-115455|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-115455|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-115455|libgomp1|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-115455|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2011-4116|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
nginx|Negligible|CVE-2025-15224|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-15224|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-87866|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-87866|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-70873|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-129483|libsasl2-2|2.1.28+dfsg1-9|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-129483|libsasl2-modules-db|2.1.28+dfsg1-9|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2013-4392|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2013-4392|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2022-0563|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2022-0563|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2022-0563|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2022-0563|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2022-0563|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2022-0563|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2022-0563|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2022-0563|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2022-0563|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-10966|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-10966|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-115528|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-115528|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-9547|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-9547|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-8177|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2023-31439|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2023-31439|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2017-18018|coreutils|9.7-3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2017-14159|libldap2|2.6.10+dfsg-1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2023-31437|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2023-31437|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2023-31438|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2023-31438|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-5278|coreutils|9.7-3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-8176|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-61144|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-82208|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-82208|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-53910|diffutils|1:3.10-4|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-95184|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-137074|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Negligible|CVE-2026-137073|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Negligible|CVE-2026-88647|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-137898|libpam-modules|1.7.0-5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-137898|libpam-modules-bin|1.7.0-5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-137898|libpam-runtime|1.7.0-5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-137898|libpam0g|1.7.0-5|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-88648|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-8534|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-95210|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-67693|libgnutls30t64|3.8.9-3+deb13u4|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-22185|libldap2|2.6.10+dfsg-1|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-61145|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-3713|libpng16-16t64|1.6.48-1+deb13u6|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-11979|libxml2|2.12.7+dfsg+really2.9.14-2.1+deb13u3|-|Check XML parsing paths
nginx|Negligible|CVE-2026-56392|coreutils|9.7-3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-52491|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-61143|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-56391|coreutils|9.7-3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-52492|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-14017|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2025-14017|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-102474|dash|0.5.12-12|-|Base package, reachability unconfirmed
nginx|Negligible|CVE-2026-102473|dash|0.5.12-12|-|Base package, reachability unconfirmed
nginx|Unknown|CVE-2026-124333|curl|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Unknown|CVE-2026-124333|libcurl4t64|8.14.1-2+deb13u7|-|Base package, reachability unconfirmed
nginx|Unknown|CVE-2026-144715|libgssapi-krb5-2|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Unknown|CVE-2026-144715|libk5crypto3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Unknown|CVE-2026-144715|libkrb5-3|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Unknown|CVE-2026-144715|libkrb5support0|1.21.3-5+deb13u2|-|Base package, reachability unconfirmed
nginx|Unknown|CVE-2026-36849|libtiff6|4.7.0-3+deb13u3|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-119586|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-107784|python|3.14.11|3.16.0|Runtime component, prioritize applicability review
awim-local|High|CVE-2026-148636|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|Critical|CVE-2026-151129|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|Critical|CVE-2026-151128|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|High|CVE-2026-95619|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-95619|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-95619|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-147483|python|3.14.11|3.16.0|Runtime component, prioritize applicability review
awim-local|High|CVE-2026-150246|login.defs|1:4.17.4-2|1:4.17.5-0+deb13u1|Base package, reachability unconfirmed
awim-local|High|CVE-2026-150246|passwd|1:4.17.4-2|1:4.17.5-0+deb13u1|Base package, reachability unconfirmed
awim-local|High|CVE-2026-82560|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|High|CVE-2026-9538|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|High|CVE-2025-69720|libncursesw6|6.5+20250216-2|-|Base package, reachability unconfirmed
awim-local|High|CVE-2025-69720|libtinfo6|6.5+20250216-2|-|Base package, reachability unconfirmed
awim-local|High|CVE-2025-69720|ncurses-base|6.5+20250216-2|-|Base package, reachability unconfirmed
awim-local|High|CVE-2025-69720|ncurses-bin|6.5+20250216-2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-121481|libssl3t64|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
awim-local|Medium|CVE-2026-121481|openssl|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
awim-local|Medium|CVE-2026-121481|openssl-provider-legacy|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
awim-local|Medium|CVE-2026-114691|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-114691|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-114691|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-102010|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-102010|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-102010|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-154740|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-120664|libssl3t64|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
awim-local|High|CVE-2026-120664|openssl|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
awim-local|High|CVE-2026-120664|openssl-provider-legacy|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
awim-local|High|CVE-2026-154739|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2018-20796|libc-bin|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2018-20796|libc6|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-119378|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-5704|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-119374|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-3184|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-3184|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-3184|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-3184|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-3184|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-3184|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-3184|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-3184|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-3184|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-40558|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|High|CVE-2026-146837|libc-bin|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-146837|libc6|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-119373|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-119591|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2025-15367|python|3.14.11|3.15.0a6|Runtime component, prioritize applicability review
awim-local|High|CVE-2026-119379|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-154742|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-119375|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-119376|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2005-2541|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-54411|libpam-modules|1.7.0-5|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-54411|libpam-modules-bin|1.7.0-5|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-54411|libpam-runtime|1.7.0-5|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-54411|libpam0g|1.7.0-5|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-156328|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-156329|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2026-115456|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2026-115456|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2026-115456|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-156332|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78408|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78408|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78408|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78408|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78408|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78408|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78408|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78408|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78408|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-156334|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-95690|libssl3t64|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
awim-local|Medium|CVE-2026-95690|openssl|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
awim-local|Medium|CVE-2026-95690|openssl-provider-legacy|3.5.10-1~deb13u1|-|Runtime component, prioritize applicability review
awim-local|High|CVE-2026-76642|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-76642|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-76642|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-76642|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-76642|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-76642|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-76642|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-76642|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-76642|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-115559|python|3.14.11|3.16.0|Runtime component, prioritize applicability review
awim-local|Medium|CVE-2026-119371|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78409|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78409|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78409|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78409|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78409|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78409|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78409|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78409|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78409|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-156335|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-156327|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2019-1010022|libc-bin|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2019-1010022|libc6|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2019-1010024|libc-bin|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2019-1010024|libc6|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-154741|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-116566|python|3.14.11|3.16.0|Runtime component, prioritize applicability review
awim-local|Negligible|CVE-2019-1010023|libc-bin|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2019-1010023|libc6|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-146838|libc-bin|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-146838|libc6|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78410|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78410|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78410|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78410|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78410|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78410|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78410|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78410|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|High|CVE-2026-78410|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-145576|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-135901|login.defs|1:4.17.4-2|1:4.17.4-2+deb13u1|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-135901|passwd|1:4.17.4-2|1:4.17.4-2+deb13u1|Base package, reachability unconfirmed
awim-local|Low|CVE-2024-56433|login.defs|1:4.17.4-2|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2024-56433|passwd|1:4.17.4-2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-152923|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-156330|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-156333|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2010-4756|libc-bin|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2010-4756|libc6|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-91094|dpkg|1.22.22|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-156331|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2026-145112|libc-bin|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2026-145112|libc6|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2026-148716|libc-bin|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2026-148716|libc6|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-125709|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-125709|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-125709|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-139842|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|Medium|GHSA-rr9w-vmjp-9cg9|pillow|13.0.0|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2019-1010025|libc-bin|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2019-1010025|libc6|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2019-9192|libc-bin|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2019-9192|libc6|2.41-12+deb13u6|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2026-16052|python|3.14.11|3.16.0|Runtime component, prioritize applicability review
awim-local|High|CVE-2026-54369|libacl1|2.3.2-2+b1|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2026-103995|python|3.14.11|3.16.0|Runtime component, prioritize applicability review
awim-local|Medium|CVE-2026-114690|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-114690|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-114690|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-119372|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-139843|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|Medium|CVE-2025-6141|libncursesw6|6.5+20250216-2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2025-6141|libtinfo6|6.5+20250216-2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2025-6141|ncurses-base|6.5+20250216-2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2025-6141|ncurses-bin|6.5+20250216-2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-18508|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-115791|python|3.14.11|3.16.0|Runtime component, prioritize applicability review
awim-local|Medium|CVE-2026-15534|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|Medium|CVE-2026-15059|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-15059|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2021-45346|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-139841|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|Medium|CVE-2026-54371|libattr1|1:2.5.2-3|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-139845|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|High|CVE-2026-54370|libacl1|2.3.2-2+b1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-42250|libbz2-1.0|1.0.8-6|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2011-3374|apt|3.0.4|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2011-3374|libapt-pkg7.0|3.0.4|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-50812|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-50813|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2026-119377|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-18477|tar|1.35+dfsg-3.1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2007-5686|login.defs|1:4.17.4-2|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2007-5686|passwd|1:4.17.4-2|-|Base package, reachability unconfirmed
awim-local|Low|CVE-2026-145577|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-16742|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Medium|CVE-2026-16742|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-115455|gcc-14-base|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-115455|libgcc-s1|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-115455|libstdc++6|14.2.0-19|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2011-4116|perl-base|5.40.1-6+deb13u1|-|Interpreter use unconfirmed
awim-local|Negligible|CVE-2025-70873|libsqlite3-0|3.46.1-7+deb13u2|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2013-4392|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2013-4392|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2022-0563|bsdutils|1:2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2022-0563|libblkid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2022-0563|liblastlog2-2|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2022-0563|libmount1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2022-0563|libsmartcols1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2022-0563|libuuid1|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2022-0563|login|1:4.16.0-2+really2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2022-0563|mount|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2022-0563|util-linux|2.41.5-0+deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2023-31439|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2023-31439|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2017-18018|coreutils|9.7-3|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2023-31437|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2023-31437|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-19552|python|3.14.11|3.16.0a2|Runtime component, prioritize applicability review
awim-local|Negligible|CVE-2023-31438|libsystemd0|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2023-31438|libudev1|257.13-1~deb13u1|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2025-5278|coreutils|9.7-3|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-53910|diffutils|1:3.10-4|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-137898|libpam-modules|1.7.0-5|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-137898|libpam-modules-bin|1.7.0-5|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-137898|libpam-runtime|1.7.0-5|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-137898|libpam0g|1.7.0-5|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-56392|coreutils|9.7-3|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-56391|coreutils|9.7-3|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-102474|dash|0.5.12-12|-|Base package, reachability unconfirmed
awim-local|Negligible|CVE-2026-102473|dash|0.5.12-12|-|Base package, reachability unconfirmed
