const { resolve } = require('node:path');
const { spawnSync } = require('node:child_process');
require('dotenv').config({ path: resolve(__dirname, '../../.env') });
const databaseUrl = process.env.DATABASE_URL_UNPOOLED;
if (!databaseUrl) { console.error('DATABASE_URL_UNPOOLED is required for migrations'); process.exit(1); }
const result = spawnSync(process.execPath, [require.resolve('prisma/build/index.js'), 'migrate', 'deploy'], { stdio: 'inherit', env: { ...process.env, DATABASE_URL: databaseUrl } });
process.exit(result.status ?? 1);
