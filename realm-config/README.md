# Realm configuration

[English](README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [العربية](README.ar.md)

The initial `nextid-pilot-realm.json` is synthetic and contains no users, clients, secrets or institutional identifiers. Import only into an isolated local pilot. Production realm migration requires privacy, access, compatibility and security review; never commit live exports.

## Standard local installation

Each isolated installation imports exactly one application realm, `nextlife`,
displayed as NextLife. Keycloak's internal `master` realm is not an application
realm or a user entry point. The legacy pilot file remains for isolated legacy
tests only. Never reuse an existing deployment's database for a clean test.

Start a separate Compose project with a distinct loopback port and unique
database and internal bootstrap credentials, then run
`python3 scripts/bootstrap-nextlife-local.py --port <port> --user <username>`.
The tool prompts for passwords; the seed contains none. It creates one local
administrator, requires password change and MFA, and refuses a second account.
Set module clients and redirect URLs in the institution deployment before
connecting any modules. This command does not migrate users or enable those modules.

NextID owns user and group identities. The seed deliberately declares no module
permissions for these groups. Bind NextID user and group identifiers to
application roles in NextRole. NextID retains only its own identity-management
and self-account permissions for the first administrator.
