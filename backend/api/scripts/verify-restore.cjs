const { spawnSync } = require('node:child_process');
const { randomUUID, randomBytes } = require('node:crypto');
const { resolve } = require('node:path');
const { closeSync, mkdirSync, openSync, renameSync, statSync, unlinkSync, writeFileSync } = require('node:fs');
require('dotenv').config({ path: resolve(__dirname, '../../.env') });

const image = process.env.AGROPILOT_BACKUP_PG_IMAGE || 'postgres:18-alpine';
const network = process.env.AGROPILOT_BACKUP_NETWORK;
const backupOnly = process.argv.includes('--backup-only');
const container = `agropilot-restore-${randomUUID()}`;
const destinationPassword = randomBytes(24).toString('hex');
let source;
try {
  source = new URL(process.env.DATABASE_URL_UNPOOLED);
} catch {
  throw new Error('A valid DATABASE_URL_UNPOOLED is required');
}
if (!['postgresql:', 'postgres:'].includes(source.protocol)) throw new Error('Expected a PostgreSQL URL');
const schema = source.searchParams.get('schema') || 'public';
if (!/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(schema)) throw new Error('Invalid source schema');
const connection = {
  PGHOST: source.hostname,
  PGPORT: source.port || '5432',
  PGUSER: decodeURIComponent(source.username),
  PGPASSWORD: decodeURIComponent(source.password),
  PGDATABASE: decodeURIComponent(source.pathname.slice(1)),
  PGSSLMODE: source.searchParams.get('sslmode') || 'require',
  PGCONNECT_TIMEOUT: '10',
};

function docker(args, options = {}) {
  const result = spawnSync('docker', args, {
    maxBuffer: 256 * 1024 * 1024,
    ...options,
  });
  if (result.status !== 0) {
    let details = result.stderr?.toString() || result.error?.message || 'Unknown Docker error';
    for (const value of Object.values(connection)) {
      if (value) details = details.replaceAll(value, '[redacted]');
    }
    throw new Error(`Docker operation failed (${args[0]}): ${details}`);
  }
  return result.stdout;
}

function sourceCommand(command, options) {
  return docker(['run', '--rm', ...(network ? ['--network', network] : []), ...Object.keys(connection).flatMap(key => ['-e', key]),
    image, ...command], { env: { ...process.env, ...connection }, ...options });
}

const countQuery = ['User', 'Session', 'Crop', 'Diagnosis', 'Feedback'].map(table =>
  `SELECT '${table}', count(*), md5(COALESCE(string_agg(row_to_json(t)::text, '' ORDER BY id), '')) FROM "${schema}"."${table}" t`).join(' UNION ALL ') + ' ORDER BY 1';
const psqlArgs = ['psql', '-X', '-v', 'ON_ERROR_STOP=1', '-At', '-c', countQuery];
const outputDirectory = process.env.AGROPILOT_BACKUP_DIR
  ? resolve(process.env.AGROPILOT_BACKUP_DIR)
  : resolve(__dirname, '../../backups');
mkdirSync(outputDirectory, { recursive: true, mode: 0o700 });
const stamp = new Date().toISOString().replace(/[:.]/g, '-');
const snapshotPath = resolve(outputDirectory, `postgres-${stamp}.dump`);

async function main() {
  // The source is read-only. Only the newly created container receives the restore.
  const before = backupOnly ? null : sourceCommand(psqlArgs).toString().trim();
  const partialPath = snapshotPath + '.partial';
  const output = openSync(partialPath, 'wx', 0o600);
  try {
    try {
      sourceCommand(['pg_dump', '-Fc', '--no-owner', '--no-acl', '--schema', schema],
        { stdio: ['ignore', output, 'pipe'] });
    } finally {
      closeSync(output);
    }
    renameSync(partialPath, snapshotPath);
  } catch (error) {
    unlinkSync(partialPath);
    throw error;
  }
  const snapshotBytes = statSync(snapshotPath).size;
  if (backupOnly) {
    console.log(JSON.stringify({ checked_at: new Date().toISOString(), snapshot_bytes: snapshotBytes, result: 'saved' }));
    return;
  }
  docker(['run', '-d', '--rm', '--tmpfs', '/var/lib/postgresql', '--name', container, '-e', 'POSTGRES_PASSWORD', image], {
    env: { ...process.env, POSTGRES_PASSWORD: destinationPassword },
  });
  try {
    let ready = false;
    for (let attempt = 0; attempt < 30; attempt++) {
      const result = spawnSync('docker', ['exec', container, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres']);
      if (result.status === 0) { ready = true; break; }
      await new Promise(resolve => setTimeout(resolve, 1000));
    }
    if (!ready) throw new Error('Restore database did not become ready');
    const input = openSync(snapshotPath, 'r');
    try {
      docker(['exec', '-i', container, 'pg_restore', '--clean', '--if-exists', '--exit-on-error', '--no-owner', '--no-acl',
        '-U', 'postgres', '-d', 'postgres'], { stdio: [input, 'pipe', 'pipe'] });
    } finally {
      closeSync(input);
    }
    const restored = docker(['exec', container, ...psqlArgs.slice(0, 1), '-U', 'postgres',
      '-d', 'postgres', ...psqlArgs.slice(1)]).toString().trim();
    if (restored !== before) throw new Error('Restored row counts or contents differ from source inventory');
    const report = { checked_at: new Date().toISOString(), snapshot_bytes: snapshotBytes,
      source_inventory: before.split('\n'), restored_inventory: restored.split('\n'),
      inventory_format: 'table|row_count|content_digest',
      result: 'passed', target: 'isolated disposable PostgreSQL container' };
    writeFileSync(resolve(outputDirectory, `restore-${stamp}.json`), JSON.stringify(report, null, 2), { flag: 'wx', mode: 0o600 });
    console.log(JSON.stringify(report, null, 2));
  } finally {
    docker(['rm', '-f', '-v', container]);
  }
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
