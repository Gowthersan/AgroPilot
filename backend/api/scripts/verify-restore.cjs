const { spawnSync } = require('node:child_process');
const { randomUUID, randomBytes } = require('node:crypto');
const { resolve } = require('node:path');
const { mkdirSync, writeFileSync } = require('node:fs');
require('dotenv').config({ path: resolve(__dirname, '../../.env') });

const image = 'postgres:18-alpine';
const container = `agropilot-restore-${randomUUID()}`;
const destinationPassword = randomBytes(24).toString('hex');
const source = new URL(process.env.DATABASE_URL_UNPOOLED);
const schema = source.searchParams.get('schema') || 'public';
if (!/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(schema)) throw new Error('Invalid source schema');
const connection = {
  PGHOST: source.hostname,
  PGPORT: source.port || '5432',
  PGUSER: decodeURIComponent(source.username),
  PGPASSWORD: decodeURIComponent(source.password),
  PGDATABASE: decodeURIComponent(source.pathname.slice(1)),
  PGSSLMODE: source.searchParams.get('sslmode') || 'require',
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

function sourceCommand(command) {
  return docker(['run', '--rm', ...Object.keys(connection).flatMap(key => ['-e', key]),
    image, ...command], { env: { ...process.env, ...connection } });
}

const countQuery = ['User', 'Session', 'Crop', 'Diagnosis', 'Feedback'].map(table =>
  `SELECT '${table}', count(*), md5(COALESCE(string_agg(row_to_json(t)::text, '' ORDER BY id), '')) FROM "${schema}"."${table}" t`).join(' UNION ALL ');
const psqlArgs = ['psql', '-X', '-v', 'ON_ERROR_STOP=1', '-At', '-c', countQuery];
const outputDirectory = resolve(__dirname, '../../backups');
mkdirSync(outputDirectory, { recursive: true });
const stamp = new Date().toISOString().replace(/[:.]/g, '-');
const snapshotPath = resolve(outputDirectory, `neon-${stamp}.dump`);

async function main() {
  // The source is read-only. Only the newly created container receives the restore.
  const before = sourceCommand(psqlArgs).toString().trim();
  const dump = sourceCommand(['pg_dump', '-Fc', '--no-owner', '--no-acl', '--schema', schema]);
  writeFileSync(snapshotPath, dump);
  docker(['run', '-d', '--rm', '--tmpfs', '/var/lib/postgresql', '--name', container, '-e', 'POSTGRES_PASSWORD', image], {
    env: { ...process.env, POSTGRES_PASSWORD: destinationPassword },
  });
  try {
    let ready = false;
    for (let attempt = 0; attempt < 30; attempt++) {
      const result = spawnSync('docker', ['exec', container, 'pg_isready', '-U', 'postgres']);
      if (result.status === 0) { ready = true; break; }
      await new Promise(resolve => setTimeout(resolve, 1000));
    }
    if (!ready) throw new Error('Restore database did not become ready');
    docker(['exec', '-i', container, 'pg_restore', '--clean', '--if-exists', '--exit-on-error', '--no-owner', '--no-acl',
      '-U', 'postgres', '-d', 'postgres'], { input: dump });
    const restored = docker(['exec', container, ...psqlArgs.slice(0, 1), '-U', 'postgres',
      '-d', 'postgres', ...psqlArgs.slice(1)]).toString().trim();
    if (restored !== before) throw new Error('Restored row counts or contents differ from source inventory');
    const report = { checked_at: new Date().toISOString(), snapshot_bytes: dump.length,
      source_inventory: before.split('\n'), restored_inventory: restored.split('\n'),
      inventory_format: 'table|row_count|content_digest',
      result: 'passed', target: 'isolated disposable PostgreSQL container' };
    writeFileSync(resolve(outputDirectory, `restore-${stamp}.json`), JSON.stringify(report, null, 2));
    console.log(JSON.stringify(report, null, 2));
  } finally {
    docker(['rm', '-f', container]);
  }
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
