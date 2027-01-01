// Prepare a fresh development copy without opening a world or copying deployment state.
import { execFileSync } from 'node:child_process'
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

const repo = fileURLToPath(new URL('../../../../', import.meta.url))
const source = join(repo, 'SoundDeck')
const work = join(repo, '.work', 'SoundDeck')
const read = path => readFileSync(path, 'utf8').replaceAll('\r\n', '\n')
const version = read(join(source, 'VERSION')).trim()
if (process.argv.length !== 2 || !/^\d+\.\d+\.\d+-dev$/.test(version)) {
  throw Error('Run prepare-sounddeck-dev.mjs without arguments for a development version only.')
}

mkdirSync(work, { recursive: true })
const dest = mkdtempSync(join(work, 'dev-' + version.slice(0, -4) + '-'))
mkdirSync(join(dest, 'flux'))
mkdirSync(join(dest, 'shared'))
copyFileSync(join(repo, 'shared', 'images.json'), join(dest, 'shared', 'images.json'))
for (const file of ['VERSION', 'build.mjs', 'deploy.mjs', 'protection.mjs', 'CopyBridge.pg', 'flux/Deck.pg']) {
  copyFileSync(join(source, file), join(dest, file))
}
execFileSync(process.execPath, ['build.mjs'], { cwd: dest, stdio: ['ignore', 'inherit', 'inherit'] })
for (const file of ['content/sounddeck.json', 'flux/modules.json']) {
  if (read(join(source, file)) !== read(join(dest, file))) {
    throw Error(`Generated ${file} differs from SoundDeck/${file}. Review ${dest} before deployment.`)
  }
}
console.log(dest)
