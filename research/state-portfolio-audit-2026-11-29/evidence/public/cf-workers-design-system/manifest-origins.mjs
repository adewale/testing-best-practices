import { execFileSync } from 'node:child_process'
import { cpSync, mkdtempSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'

const sourceRoot = resolve(process.argv[2] || '.')
const scratch = mkdtempSync(join(tmpdir(), 'cf-workers-design-system-'))
const copy = join(scratch, 'site')
try {
  cpSync(sourceRoot, copy, { recursive: true })
  for (const override of ['', 'https://docs.example.test']) {
    execFileSync(process.execPath, ['scripts/build-site.mjs'], {
      cwd: copy,
      env: { ...process.env, SITE_URL: override }
    })
    const manifest = JSON.parse(readFileSync(join(copy, 'dist', 'manifest.json'), 'utf8'))
    const installation = manifest.skill_installation
    console.log(JSON.stringify({
      override: override || null,
      siteUrl: manifest.site.url,
      baseUrl: installation.base_url,
      installEntrypoint: installation.entrypoint,
      installReferenceOrigins: [...new Set(installation.reference_files.map(file => new URL(file).origin))]
    }))
  }
} finally {
  rmSync(scratch, { recursive: true, force: true })
}
