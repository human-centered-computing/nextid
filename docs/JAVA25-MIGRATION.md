# NextID Java 25 migration evidence

Date: 2026-12-04. AI-assisted local implementation; independent acceptance and release pending.

The requesting human authorized local standards updates and GitHub review candidates, with testing on their computer and no live-server rollout.

## Source provenance and changes

Keep Keycloak 26.8.2 and the reviewed Core lock unchanged: NextOpenSource revision `857048365d9a5265f43c10c0f1611409c00233ee`, source tree `6f439a9bda71c39bf725150cea5d50f149e423f6`. The official upstream tag resolves to `e514445f9dcdabc5bdcf67cab56c1e49655de067`; its complete Git tree is exactly the same hash as the locked Core subtree. This equality was verified before exporting the source for the local build. The unrelated older workstation Core copy was not used.

Core, source-distribution and listener build Dockerfiles use immutable official Maven 3.10.2/Temurin 25 images; runtime uses immutable Temurin 25.0.5.1+2 LTS. Invoke the pinned image Maven directly rather than a different upstream Maven Wrapper distribution. No vendor source or dependency lock is edited. The listener intentionally retains Java 17 bytecode for the vendor SPI while compiling on JDK 25; that bytecode target is distinct from the server's Java 25 runtime.

## Actual local checks

- Locked-equivalent Core source distribution build succeeded on Java 25/Maven 3.10.2 (53 reactor modules). The existing upstream command uses `-DskipTests`: this is not a claim that the full Keycloak test suite passed.
- Product listener compilation, provider installation, themes and optimized PostgreSQL build succeeded using that Core image.
- Final product image reported OpenJDK 25.0.5.1 LTS. Fresh PostgreSQL 18.7 schema/bootstrap/import and readiness returned UP.
- On an internal-only temporary Docker network, with no published host ports or existing volumes: OIDC discovery and JWKS, synthetic password login, login HTML, denied unauthenticated admin access, refresh and logout followed by rejection of the refresh token passed. No real users, credentials or audit endpoints were used.
- Temporary app/database/client containers and network were removed; PostgreSQL used tmpfs.

An initial test-harness readiness attempt incorrectly assumed curl was installed in the minimal runtime. The runtime started successfully; the probe was moved to a separate client without adding curl to the product. Final test results are in [the synthetic evidence record](JAVA25-SMOKE-RESULTS.json).

## Reproduce

Build Core with `docker build --build-arg KEYCLOAK_VERSION=26.8.2 -f identity/nextid/Dockerfile.core -t nextroadmap-check/nextid-core:java25 .nextid-core` after the existing source acquisition/verification process. Then `docker build --build-arg CORE_IMAGE=nextroadmap-check/nextid-core:java25 -f identity/nextid/Dockerfile -t nextroadmap-check/nextid:java25 .` and `python3 scripts/verify-java25.py`. The test uses a digest-pinned official Python client; no NextDeveloper service is required. The alternative Dockerfile.source private-repository fetch path was not separately executed locally.

## Limits and rollback

Existing PostgreSQL 16 Compose storage and institutional deployment pins are unchanged. The tested fresh PostgreSQL 18.7 instance is not a 16→18 data migration or recovery rehearsal. Preserve existing volumes, verify dump/restore and rollback, then review database selection separately. Full vendor tests, browser/mobile/RTL/theme acceptance, end-to-end audit delivery, security review and independent acceptance remain pending. HTTP is limited to the isolated synthetic test; no production configuration is inferred.

Revert to the previous reviewed image/source for new-instance rollback. Existing databases require a tested backup/restore plan before major changes. No existing image tags were overwritten by the local tests: they use the `nextroadmap-check` namespace.

Official compatibility: [Keycloak supported configurations](https://www.keycloak.org/server/supported-configurations) supports OpenJDK 25 and PostgreSQL 18; the [platform roadmap](https://github.com/human-centered-computing/nextroadmap/blob/main/NextLife-Framework/TECHNOLOGY-UPGRADE-PLAN.md) keeps implementation, local evidence, review and deployment separate.
