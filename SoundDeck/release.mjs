// Build a clean, independently deployable copy without the development world's state.
import { execFileSync } from 'node:child_process'
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, renameSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

process.chdir(fileURLToPath(new URL('.', import.meta.url)))
const current = readFileSync('VERSION', 'utf8').trim()
const stable = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/
const parts = stable.exec(current.replace(/-dev$/, ''))
if (!parts || !current.endsWith('-dev')) throw Error('Expected a development version in VERSION')
const [, major, minor, patch] = parts
const version = process.argv[2] ?? `${major}.${minor}.${BigInt(patch) + 1n}`
if (process.argv.length > 3 || !stable.test(version)) {
  throw Error('Usage: node release.mjs [MAJOR.MINOR.PATCH]')
}

const target = 'build/releases/' + version
if (existsSync(target)) throw Error('Release already exists. Rebuild with node ' + target + '/deploy.mjs build')
mkdirSync('build/releases', { recursive: true })
const stage = mkdtempSync('build/releases/.staging-')
mkdirSync(stage + '/flux')
mkdirSync(stage + '/shared')
copyFileSync('../shared/images.json', stage + '/shared/images.json')
for (const file of ['build.mjs', 'deploy.mjs', 'protection.mjs', 'CopyBridge.pg', 'flux/Deck.pg']) copyFileSync(file, stage + '/' + file)
writeFileSync(stage + '/VERSION', version + '\n')
execFileSync(process.execPath, ['deploy.mjs', 'build'], { cwd: stage, stdio: 'inherit' })
renameSync(stage, target)

// Advance the development baseline only after the release build succeeds.
writeFileSync('VERSION', version + '-dev\n')
await import('./build.mjs')
console.log('Release:', target, 'Development:', version + '-dev')
