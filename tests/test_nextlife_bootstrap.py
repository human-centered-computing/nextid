import json
from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[1]
bootstrap = runpy.run_path(str(ROOT / 'scripts/bootstrap-nextlife-local.py'))['bootstrap']


class NextLifeBootstrapTest(unittest.TestCase):
    def test_seed_has_no_users_or_secrets_and_uses_one_product_realm(self):
        realm = json.loads((ROOT / 'realm-config/nextlife-realm.json').read_text())
        self.assertEqual((realm['realm'], realm['displayName']), ('nextlife', 'NextLife'))
        self.assertEqual(realm['users'], [])
        self.assertEqual([realm[k] for k in ('loginTheme', 'accountTheme', 'adminTheme')], ['nextid'] * 3)
        self.assertEqual([g['name'] for g in realm['groups']], ['NextLife Administrators', 'NextLife Members'])
        self.assertNotIn('roles', realm)
        self.assertTrue(all('realmRoles' not in g and 'clientRoles' not in g for g in realm['groups']))

    def check_bootstrap(self, occupied=False):
        calls = []
        created = {'id': 'one-account', 'username': 'chosen-admin', 'enabled': False}
        def api(method, path, payload=None):
            calls.append((method, path, payload))
            if path.startswith('/users?'):
                return [created] if any(m == 'POST' and p == '/users' for m, p, _ in calls) else []
            if path.startswith('/clients?clientId='):
                name = path.split('=')[-1]
                return [{'id': name, 'clientId': name}]
            if path.startswith('/clients/'):
                return {'name': path.rsplit('/', 1)[-1]}
            if path.startswith('/groups?'):
                return [{'id': 'admins', 'name': 'NextLife Administrators'}]
            if path == '/groups/admins/members?max=1':
                return [{'id': 'existing-admin'}] if occupied else []
            if method == 'GET' and path == '/users/one-account':
                return {**created, 'enabled': True}
        if occupied:
            with self.assertRaisesRegex(ValueError, 'already exists'):
                bootstrap(api, 'chosen-admin', 'fixture-password')
            self.assertFalse(any(m != 'GET' for m, _, _ in calls))
        else:
            bootstrap(api, 'chosen-admin', 'fixture-password')
            writes = [(p, body) for method, p, body in calls if method != 'GET']
            self.assertEqual([p for p, _ in writes], [
                '/users', '/users/one-account/groups/admins',
                '/users/one-account/role-mappings/clients/realm-management',
                '/users/one-account/role-mappings/clients/account', '/users/one-account',
            ])
            self.assertEqual(writes[0][1]['requiredActions'], ['UPDATE_PASSWORD', 'CONFIGURE_TOTP'])
            self.assertFalse(writes[0][1]['enabled'])

    def test_new_realm_creates_one_protected_administrator(self):
        self.check_bootstrap()

    def test_repeated_setup_does_not_create_another_administrator(self):
        self.check_bootstrap(occupied=True)


if __name__ == '__main__':
    unittest.main()
