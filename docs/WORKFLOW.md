# NextID · Identity-to-module access

[English](WORKFLOW.md) · [Türkçe](WORKFLOW.tr.md) · [Module page](../README.md)

NextID provides shared authentication. NextRole defines approved permissions; each module enforces access. Neither a sign-in nor a menu entry grants a role.

![Workflow stages and stop condition](../assets/workflow.en.svg)

## Algorithm

1. **Initialize the reviewed identity build.** Build from the committed Core lock or select a reviewed image. Keep installation-specific realm data and secrets outside this public source.
2. **Authenticate in the correct institution.** Enter the applicable realm; the identity service handles authentication and session state. Refuse unknown realm, unhealthy identity or untrusted trust data.
3. **Use the approved role mapping.** Apply only the authorized institution, client and NextRole mappings. A successful login alone is not evidence of authorization.
4. **Enforce access in the target module.** The module verifies the session or scoped token and checks the operation and institution. Display a separate denied or unavailable state as needed.
5. **End or revoke the session.** Follow the authorized session lifecycle; test denial for an expired token or revoked access under the module policy.

## Stop conditions

Fail closed if the service is unavailable or identity and audience cannot be verified. Never copy account data, original realm data, credentials or configuration into public support evidence.

## Proposed acceptance checks

- A fresh synthetic realm starts with no real user data.
- A signed-in synthetic user without the module role is denied.
- A disabled optional module does not interrupt the identity service.

This documentation change is not evidence of a new runtime test or deployment.

## Sources and scope

- Reviewed `main` commit: `91ee6ba51c6e3a7037f9c3f963b1abf30ce7cbef`.
- [Build and pilot scope](BUILD.md)
- [NextRole](https://github.com/human-centered-computing/nextrole)
