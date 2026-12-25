"""Local metadata only. No network, model calls, imports of scanned code, or secrets."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import os
import stat
from pathlib import Path
import re
import tomllib


MAX_METADATA_BYTES = 1024 * 1024
MAX_NAME_CHARS = 200
MAX_DESCRIPTION_CHARS = 1000
MAX_CONFIG_ENTRIES = 500

def linked(path):
    """Skip symbolic links and Windows reparse points without following them."""
    info = path.lstat()
    return path.is_symlink() or bool(getattr(info, 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0x400))

def plain_path(path):
    """Reject '..' components and links in the stated path or any ancestor."""
    path = Path(path)
    if '..' in path.parts:
        return False
    path = path.absolute()
    return not any(linked(part) for part in (path, *path.parents))

def clip(value, limit):
    """Strip control characters and bound length so reports stay small and single-line."""
    value = re.sub(r'[\x00-\x1f\x7f]', ' ', value).strip()
    return value if len(value) <= limit else value[:limit] + '...[truncated]'

def bounded_read(path):
    if not plain_path(path) or not path.is_file():
        raise OSError('not-a-plain-file')
    with path.open('rb') as stream:
        data = stream.read(MAX_METADATA_BYTES + 1)
    if len(data) > MAX_METADATA_BYTES:
        raise ValueError('metadata-over-limit')
    return data


def metadata(path):
    # Basic frontmatter extraction, not a full YAML parser. Keep unsupported forms unknown.
    raw = bounded_read(path)
    text = raw.decode('utf-8-sig')
    match = re.match(r'^---\s*\r?\n(.*?)\r?\n---(?:\r?\n|$)', text, re.S)
    fields = {}
    if match:
        for key in ('name', 'description'):
            # Same-line values only: [ \t] (not \s) so an empty key cannot capture the next line.
            found = re.search(r'^' + key + r':[ \t]*(.*?)[ \t\r]*$', match[1], re.M)
            if found and found[1] not in ('', '|', '>', '|-', '>-'):
                fields[key] = clip(found[1].strip('\"\''), MAX_NAME_CHARS if key == 'name' else MAX_DESCRIPTION_CHARS)
    return {**fields, 'path': str(path), 'sha256': hashlib.sha256(raw).hexdigest(),
            'presence': 'local-file', 'readiness': 'unverified',
            'requirements': 'uninspected', 'cost': 'unknown',
            'metadata_status': 'basic-fields' if len(fields) == 2 else 'needs-inspection'}


def collect(roots, config=None):
    rows, errors, coverage = [], [], []
    seen = set()
    for root in roots:
        root = Path(root)
        count = 0
        try:
            if not plain_path(root) or not root.is_dir():
                raise OSError('missing-inaccessible-or-linked-root')
        except OSError:
            errors.append({'source': str(root), 'error': 'missing-inaccessible-or-linked-root'})
            coverage.append({'root': str(root), 'skill_files': 0})
            continue
        pending = [root]
        while pending:
            directory = pending.pop()
            try:
                children = list(directory.iterdir())
            except OSError as exc:
                errors.append({'source': str(directory), 'error': type(exc).__name__})
                continue
            for path in children:
                try:
                    if linked(path):
                        continue
                    if path.is_dir():
                        pending.append(path)
                        continue
                    if path.name != 'SKILL.md' or not path.is_file():
                        continue
                    identity = os.path.normcase(str(path.resolve()))
                    if identity in seen:
                        continue
                    seen.add(identity)
                    row = metadata(path)
                    row['root'] = str(root)
                    rows.append(row)
                    count += 1
                except (OSError, UnicodeError, ValueError) as exc:
                    errors.append({'source': str(path), 'error': type(exc).__name__})
        coverage.append({'root': str(root), 'skill_files': count})
    groups = defaultdict(list)
    for row in rows:
        groups[row['sha256']].append(row['path'])
    mcp, plugins = [], []
    if config:
        try:
            data = tomllib.loads(bounded_read(Path(config)).decode('utf-8-sig'))
            # Only names and actual boolean enabled flags, never arbitrary values.
            def records(section, is_mcp=False):
                table = data.get(section, {})
                if not isinstance(table, dict):
                    errors.append({'source': str(config), 'error': 'invalid-config-section'})
                    return []
                result = []
                for name, value in table.items():
                    if len(result) >= MAX_CONFIG_ENTRIES:
                        errors.append({'source': str(config), 'error': 'config-entries-over-limit'})
                        break
                    if not isinstance(value, dict):
                        errors.append({'source': str(config), 'error': 'invalid-config-entry'})
                        continue
                    enabled = value.get('enabled')
                    row = {'name': clip(str(name), MAX_NAME_CHARS), 'enabled': enabled if isinstance(enabled, bool) else 'unspecified'}
                    if is_mcp:
                        row['connection'] = 'unverified'
                    result.append(row)
                return result
            mcp = records('mcp_servers', True)
            plugins = records('plugins')
        except (OSError, ValueError, UnicodeError) as exc:
            errors.append({'source': str(config), 'error': type(exc).__name__})
    return {'schema_version': 1, 'checked_at': datetime.now(timezone.utc).isoformat(),
            'scope': 'local metadata only; not installed-account or session inventory',
            'coverage': coverage, 'skill_files': len(rows), 'skills': rows,
            'exact_duplicate_groups': [paths for paths in groups.values() if len(paths) > 1],
            'same_name_counts': dict(Counter(r.get('name', '(unparsed)') for r in rows)),
            'configured_mcp': mcp, 'configured_plugins': plugins, 'errors': errors}

def markdown(data):
    def cell(value):
        return str(value).replace('|', '\\|').replace('\n', ' ').replace('\r', ' ')
    lines = ['# Local tool metadata inventory', '', data['scope'], '',
             'Checked: ' + data['checked_at'], '',
             '| Name | Description | Presence / readiness / cost | Path |',
             '|---|---|---|---|']
    for row in data['skills']:
        lines.append('| ' + ' | '.join(map(cell, [row.get('name', '(needs inspection)'),
                     row.get('description', '(needs inspection)'),
                     'local file / unverified / unknown', row['path']])) + ' |')
    lines += ['', '## Coverage and errors', '', '```json',
              json.dumps({k: data[k] for k in ('coverage', 'errors', 'configured_mcp', 'configured_plugins')},
                         ensure_ascii=False, indent=2), '```']
    return '\n'.join(lines) + '\n'


def write_reports(data, target):
    """Create new report files only; never overwrite or write through links."""
    target = Path(target).absolute()
    existing = target
    while not os.path.lexists(existing) and existing != existing.parent:
        existing = existing.parent
    if not plain_path(existing):
        raise OSError('output-path-is-linked')
    target.mkdir(parents=True, exist_ok=True)
    if not plain_path(target):
        raise OSError('output-path-is-linked')
    if any(os.path.lexists(target / name) for name in ('inventory.json', 'inventory.md')):
        raise FileExistsError('report-already-exists')
    # 'x' fails on any existing name, including dangling symlinks (exists() would miss those).
    for name, text in (('inventory.json', json.dumps(data, ensure_ascii=False, indent=2)),
                       ('inventory.md', markdown(data))):
        with open(target / name, 'x', encoding='utf-8') as stream:
            stream.write(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', action='append', required=True, help='Explicit skill/plugin root; repeatable')
    parser.add_argument('--config', help='Optional Codex TOML; only server/plugin names and enabled flags returned')
    parser.add_argument('--out-dir', help='Authorized export destination; refuses to overwrite existing reports')
    args = parser.parse_args()
    data = collect(args.root, args.config)
    if args.out_dir:
        try:
            write_reports(data, args.out_dir)
        except FileExistsError:
            parser.error('Report already exists; choose a new output directory')
        except OSError as exc:
            parser.error('Cannot write reports safely: ' + type(exc).__name__)
    print(json.dumps({k: data[k] for k in ('scope', 'skill_files', 'coverage', 'errors')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
