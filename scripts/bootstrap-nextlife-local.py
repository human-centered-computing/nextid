#!/usr/bin/env python3
"""Create the one first administrator for a fresh loopback-only NextLife realm."""
import argparse
import getpass
import json
import re
import urllib.error
import urllib.parse
import urllib.request


def bootstrap(request, username, password):
    existing = request('GET', '/users?' + urllib.parse.urlencode({'username': username, 'exact': 'true'}))
    if existing:
        raise ValueError('Selected account already exists; no change was made.')
    clients = {}
    for client_id, names in {'realm-management': ['realm-admin'],
                             'account': ['manage-account', 'view-profile']}.items():
        matches = request('GET', '/clients?' + urllib.parse.urlencode({'clientId': client_id}))
        if len(matches) != 1 or matches[0]['clientId'] != client_id:
            raise ValueError('Required identity client is missing or ambiguous.')
        cid = matches[0]['id']
        clients[cid] = [request('GET', f'/clients/{cid}/roles/{name}') for name in names]
    groups = [g for g in request('GET', '/groups?exact=true&search=NextLife+Administrators')
              if g['name'] == 'NextLife Administrators']
    if len(groups) != 1:
        raise ValueError('Standard administrator group is missing or ambiguous.')
    if request('GET', '/groups/' + groups[0]['id'] + '/members?max=1'):
        raise ValueError('A first administrator already exists; no additional account was created.')
    request('POST', '/users', {
        'username': username, 'enabled': False,
        'requiredActions': ['UPDATE_PASSWORD', 'CONFIGURE_TOTP'],
        'credentials': [{'type': 'password', 'value': password, 'temporary': True}],
    })
    created = request('GET', '/users?' + urllib.parse.urlencode({'username': username, 'exact': 'true'}))
    if len(created) != 1 or created[0]['username'] != username or created[0]['enabled']:
        raise ValueError('Could not verify the new disabled account; no permissions were assigned.')
    user = '/users/' + created[0]['id']
    request('PUT', user + '/groups/' + groups[0]['id'])
    for cid, roles in clients.items():
        request('POST', user + '/role-mappings/clients/' + cid, roles)
    request('PUT', user, {'enabled': True})
    if not request('GET', user)['enabled']:
        raise ValueError('The first account could not be enabled.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8080)
    parser.add_argument('--user', required=True)
    parser.add_argument('--bootstrap-user', default='nextid-admin')
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535 or not re.fullmatch(r'[a-z][a-z0-9._-]{2,63}', args.user) or args.user.startswith('service-account-'):
        parser.error('Use a valid loopback port and an ordinary lowercase username.')
    base = f'http://localhost:{args.port}'
    http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    admin_password = getpass.getpass('Internal bootstrap password: ')
    password = getpass.getpass('Temporary first administrator password: ')
    if len(password) < 16 or password == admin_password:
        parser.error('Use a distinct temporary password with at least 16 characters.')
    def exchange(path, data=None, method=None, headers=None):
        with http.open(urllib.request.Request(base + path, data=data, method=method, headers=headers or {}), timeout=15) as response:
            data = response.read()
            return json.loads(data) if data else None
    def form(path, params):
        return exchange(path, urllib.parse.urlencode(params).encode())
    token = None
    try:
        discovery = exchange('/realms/nextlife/.well-known/openid-configuration')
        if discovery.get('issuer') != base + '/realms/nextlife':
            raise ValueError('Issuer does not match the local NextLife realm.')
        token = form('/realms/master/protocol/openid-connect/token', {
            'client_id': 'admin-cli', 'grant_type': 'password',
            'username': args.bootstrap_user, 'password': admin_password,
        })
        def request(method, path, payload=None):
            return exchange('/admin/realms/nextlife' + path,
                            json.dumps(payload).encode() if payload is not None else None,
                            method, {'Authorization': 'Bearer ' + token['access_token'],
                                     'Content-Type': 'application/json'})
        bootstrap(request, args.user, password)
        print('The first NextLife administrator is ready; first login requires a new password and MFA.')
    except urllib.error.HTTPError as exc:
        raise SystemExit(f'Local NextID returned HTTP {exc.code}; do not retry over an existing user.') from None
    except (urllib.error.URLError, ValueError) as exc:
        raise SystemExit(str(exc)) from None
    finally:
        if token and 'refresh_token' in token:
            try:
                form('/realms/master/protocol/openid-connect/logout',
                     {'client_id': 'admin-cli', 'refresh_token': token['refresh_token']})
            except urllib.error.URLError:
                pass


if __name__ == '__main__':
    main()
