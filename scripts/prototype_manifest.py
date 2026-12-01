#!/usr/bin/env python3
"""Initialize or check a domain-neutral prototype mapping. Python standard library only."""

import argparse
import json
from pathlib import Path
import sys


def validate(data):
    errors = []

    def require(condition, message):
        if not condition:
            errors.append(message)
        return bool(condition)

    def string(value):
        return isinstance(value, str) and bool(value.strip())

    def records(key):
        items = data.get(key)
        if not require(isinstance(items, list), f'{key}: expected an array'):
            return {}
        result = {}
        for index, item in enumerate(items):
            loc = f'{key}[{index}]'
            if not require(isinstance(item, dict), f'{loc}: expected an object'):
                continue
            item_id = item.get('id')
            if not require(string(item_id), f'{loc}: missing nonempty id'):
                continue
            if not require(item_id not in result, f'{loc}: duplicate id {item_id}'):
                continue
            result[item_id] = item
        return result

    if not isinstance(data, dict):
        return ['Root must be an object']
    require(type(data.get('schemaVersion')) is int and data['schemaVersion'] == 1,
            'schemaVersion must be 1')
    require(string(data.get('title')), 'Missing project title')
    roles, pages, journeys = (records(key) for key in ('roles', 'pages', 'journeys'))
    require(bool(roles), 'At least one project-defined role is required')
    require(bool(pages), 'No pages yet: this is an unfilled scaffold')
    for role_id, role in roles.items():
        require(string(role.get('label')), f'role {role_id}: missing label')

    audiences = {}
    for page_id, page in pages.items():
        loc = f'page {page_id}'
        for key in ('title', 'entry'):
            require(string(page.get(key)), f'{loc}: missing {key}')
        require(page.get('kind') in ('normal', 'exception', 'candidate', 'sample'),
                f'{loc}: invalid kind')
        audience = page.get('roles')
        if not require(isinstance(audience, list) and bool(audience), f'{loc}: roles must be a nonempty array'):
            audience = []
        valid_roles = []
        for role_id in audience:
            if not require(string(role_id), f'{loc}: invalid role id'):
                continue
            require(role_id in roles, f'{loc}: unknown role {role_id}')
            require(role_id not in valid_roles, f'{loc}: repeated role {role_id}')
            valid_roles.append(role_id)
        audiences[page_id] = valid_roles
        help_by_role = page.get('help')
        if not require(isinstance(help_by_role, dict), f'{loc}: missing role-specific help'):
            help_by_role = {}
        for role_id in valid_roles:
            help_text = help_by_role.get(role_id)
            if not require(isinstance(help_text, dict), f'{loc}: missing help for {role_id}'):
                continue
            for key in ('when', 'task', 'next'):
                require(string(help_text.get(key)), f'{loc}/{role_id}: missing help.{key}')
        for role_id in help_by_role:
            require(role_id in valid_roles, f'{loc}: help for role outside page audience: {role_id}')

    coverage = set()
    for journey_id, journey in journeys.items():
        loc = f'journey {journey_id}'
        role_id = journey.get('role')
        valid_role = string(role_id) and role_id in roles
        require(valid_role, f'{loc}: unknown or invalid role')
        require(string(journey.get('title')), f'{loc}: missing title')
        steps = journey.get('steps')
        if not require(isinstance(steps, list) and bool(steps), f'{loc}: steps must be a nonempty array'):
            continue
        for index, step in enumerate(steps):
            where = f'{loc}/step {index + 1}'
            if not require(isinstance(step, dict), f'{where}: expected an object'):
                continue
            page_id = step.get('page')
            require(string(step.get('task')), f'{where}: missing task')
            if not require(string(page_id) and page_id in pages, f'{where}: unknown page'):
                continue
            if not valid_role:
                continue
            require(role_id in audiences[page_id], f'{where}: page not assigned to this role')
            require(pages[page_id].get('kind') == 'normal',
                    f'{where}: optional scene cannot be a normal journey step')
            coverage.add((role_id, page_id))
            companions = step.get('companionPages', [])
            if not require(isinstance(companions, list),
                           f'{where}: companionPages must be an array'):
                companions = []
            seen = [page_id]
            for companion in companions:
                loc_companion = f'{where}/companion'
                if not require(string(companion) and companion in pages,
                               f'{loc_companion}: unknown page'):
                    continue
                if not require(companion not in seen,
                               f'{loc_companion}: repeated page {companion}'):
                    continue
                seen.append(companion)
                require(role_id in audiences[companion],
                        f'{loc_companion}: page not assigned to this role')
                require(pages[companion].get('kind') == 'normal',
                        f'{loc_companion}: optional scene cannot be a normal companion')
                coverage.add((role_id, companion))
    for page_id, page in pages.items():
        if page.get('kind') == 'normal':
            for role_id in audiences[page_id]:
                require((role_id, page_id) in coverage,
                        f'page {page_id}: absent from normal journey or companion views for {role_id}')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    init = commands.add_parser('init', help='Create an empty mapping without overwriting files')
    init.add_argument('--title', required=True)
    init.add_argument('--role', action='append', required=True, metavar='ID=LABEL')
    init.add_argument('--output', type=Path, required=True)
    check = commands.add_parser('check', help='Check static structure and cross-references; read-only')
    check.add_argument('path', type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'init':
            roles = []
            for spec in args.role:
                role_id, separator, label = spec.partition('=')
                role_id, label = role_id.strip(), label.strip()
                if not separator or not role_id or not label:
                    parser.error('--role must be ID=LABEL with nonempty values')
                if any(role['id'] == role_id for role in roles):
                    parser.error(f'duplicate role id: {role_id}')
                roles.append({'id': role_id, 'label': label})
            if not args.title.strip():
                parser.error('--title cannot be blank')
            data = {'schemaVersion': 1, 'title': args.title, 'roles': roles,
                    'pages': [], 'journeys': []}
            with args.output.open('x', encoding='utf-8') as stream:
                json.dump(data, stream, ensure_ascii=False, indent=2)
                stream.write('\n')
            print(f'Created {args.output}; fill project pages and journeys before checking.')
            return 0
        data = json.loads(args.path.read_text(encoding='utf-8'))
        errors = validate(data)
        if errors:
            for error in errors:
                print(f'- {error}', file=sys.stderr)
            return 1
        print('Static mapping is consistent. Browser behavior and business rules still require review.')
        return 0
    except (OSError, ValueError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
