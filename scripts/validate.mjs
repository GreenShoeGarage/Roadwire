import fs from 'node:fs';

const html = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const failures = [];

function check(ok, message) {
  if (!ok) failures.push(message);
}

const versionMatch = html.match(/const VERSION='([^']+)'/);
check(versionMatch, 'Missing VERSION constant');
const version = versionMatch?.[1];
if (version) {
  check(html.includes(`<title>ROADWIRE v${version}`), 'Document title version does not match VERSION');
  check(html.includes(`VEHICLE CAN BUS WORKBENCH · v${version}`), 'Visible header version does not match VERSION');
}

const schemaMatches = [...html.matchAll(/schema\s*[:=]\s*(\d+)/g)].map(m => Number(m[1]));
check(schemaMatches.length > 0, 'No project schema markers found');
const expectedSchema = 17;
for (const schema of schemaMatches) {
  if (schema < expectedSchema && schema >= 10) failures.push(`Stale schema marker found: ${schema} (expected ${expectedSchema})`);
}

const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(m => m[1]).filter(id => !id.includes('${'));
const duplicateIds = [...new Set(ids.filter((id, i) => ids.indexOf(id) !== i))];
check(duplicateIds.length === 0, `Duplicate DOM IDs: ${duplicateIds.join(', ')}`);

check(!/<script\s+[^>]*src=/i.test(html), 'External JavaScript dependency found');
check(!/<link\s+[^>]*rel=["']stylesheet["']/i.test(html), 'External stylesheet dependency found');
check(!/gatewaySend\s*\(\s*["']FRAME_TX["']/i.test(html), 'Physical FRAME_TX call path found');

for (const [i, match] of [...html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/gi)].entries()) {
  try {
    new Function(match[1]);
  } catch (error) {
    failures.push(`Inline script ${i + 1} failed to parse: ${error.message}`);
  }
}

if (failures.length) {
  console.error('ROADWIRE validation failed:');
  for (const failure of failures) console.error(`- ${failure}`);
  process.exit(1);
}

console.log(`ROADWIRE v${version} validation passed`);
console.log(`Project schema: ${expectedSchema}`);
console.log(`Static DOM IDs: ${ids.length} (${new Set(ids).size} unique)`);
console.log('External JS/CSS: none');
console.log('Physical FRAME_TX path: none');
