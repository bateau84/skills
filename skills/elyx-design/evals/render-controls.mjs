// Disposable stdio controls for Elyx 1.0.2 and elyx-mcp. No provider or live application.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {mkdtempSync, mkdirSync, realpathSync, rmSync, writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {Client} from '@modelcontextprotocol/sdk/client/index.js'
import {StdioClientTransport} from '@modelcontextprotocol/sdk/client/stdio.js'
import {PNG} from 'pngjs'

const cli = process.env.ELYX_BIN || 'elyx'
const command = process.env.ELYX_MCP_BIN || 'elyx-mcp'
const legacy = process.argv.includes('--legacy')
const client = new Client({name:'elyx-render-controls', version:'1'})
const root = mkdtempSync(join(tmpdir(), 'elyx-controls-'))
const write = (path, source) => writeFileSync(join(root, path), source)
async function ask(name, args) {
  const reply = await client.callTool({name, arguments: args})
  if (reply.isError) throw Error(JSON.stringify(reply.content))
  return reply
}
async function render(context, ref = 'phone', options = {}) {
  const result = await ask('design_render', {path:'board.elyx', ref, context, ...options})
  const image = result.content.find(c => c.type === 'image')
  const {data, width, height} = PNG.sync.read(Buffer.from(image.data, 'base64'))
  const pixel = (Math.floor(height/2) * width + Math.floor(width/2)) * 4
  return {report: result.structuredContent, size: [width, height], rgba: data.readUInt32BE(pixel)}
}
try {
  console.log('CLI', execFileSync(cli, ['-V'], {encoding:'utf8'}).trim())
  execFileSync(cli, ['--create', '.'], {cwd:root})
  write('colors.elyx', `import "./dark.elyx" as dark
@variants(dark.darkColors)
export colors = tokens { surface: #FFFFFF }
`)
  write('dark.elyx', `import "./colors.elyx" as base
@context(appearance=dark)
file {}
export darkColors = tokens : base.colors { surface: #171717 }
`)
  write('board.elyx', `import "./colors.elyx" as T
phone = frame { width:360px, height:740px, fill:T.colors.surface }
@with-context(appearance = "dark")
pinned = frame { left:400px, width:360px, height:740px, fill:T.colors.surface }
`)
  mkdirSync(join(root,'.draft'))
  const path = '.draft/alt.elyx'
  write(path, 'note = frame { width:10px, height:10px, meta:{document:"note.md"} }\n')
  await client.connect(new StdioClientTransport({command, args:['-root',root,'-elyx',cli]}))
  console.log('MCP', client.getServerVersion())

  const light = await render({appearance:'light'})
  const dark = await render({appearance:'dark'})
  assert.equal(light.rgba, 0xffffffff)
  assert.equal(dark.rgba, 0x171717ff)
  const pinned = await render({appearance:'light'}, 'pinned')
  assert.equal(pinned.rgba, dark.rgba)
  const typo = await render({appearence:'dark'})
  assert.equal(typo.rgba, light.rgba)

  const capped = await render({appearance:'light'}, 'phone', {scale:2})
  const exact = await render({appearance:'light'}, 'phone', {scale:2,maxSize:1480})
  assert.deepEqual(capped.size, [499,1024])
  assert.deepEqual(exact.size, [720,1480])

  const lookup = async args => (await ask('design_references', {address:'note.md',...args})).structuredContent
  const workspace = await lookup({})
  const explicit = await lookup({path})
  assert.equal(workspace.partial, false)
  assert.equal(workspace.results.length, 0)
  assert.equal(explicit.results.length, 1)
  assert.equal(explicit.results[0].source, path+'#note')

  // The dark swatch renders while only the base token has direct consumers.
  const query = {path:'board.elyx',context:{appearance:'dark'}}
  const base = await lookup({...query,address:'colors.elyx#colors.surface'})
  const variant = await lookup({...query,address:'dark.elyx#darkColors.surface'})
  assert.equal(base.partial, false)
  assert.ok(base.results.some(row => row.source === 'board.elyx#phone'))
  assert.equal(variant.partial, false)
  assert.equal(variant.results.length, 0)

  if (!legacy) {
    const bad = await lookup({...query,address:'colors.elyx#colors.surface',context:{appearence:'dark'}})
    assert.equal(bad.partial, true)
    assert.equal(bad.contextAssessment.status, 'unverified')
    assert.ok(bad.results.length > 0)
    assert.ok(workspace.inventoryScope.exclusionWarning)
    // The declaration, not the identical literal on plain, establishes this alias.
    write('base.elyx', 'export colors = tokens { accent: #225588 }')
    write('brand.elyx', 'import "base.elyx" as B\nexport brand = tokens { main: B.colors.accent }')
    write('use.elyx', `import "brand.elyx" as B
btn = frame {width:40px, height:20px, fill:B.brand.main}
plain = frame {left:60px, width:40px, height:20px, fill:#225588}
`)
    const via = {path:'use.elyx',address:'base.elyx#colors.accent'}
    const direct = await lookup(via)
    assert.equal(direct.coverage.tokenAliasDependencies, 'unsupported')
    assert.equal(direct.partial, false)
    assert.deepEqual(direct.results, [])
    const alias = 'brand.elyx#brand.main'
    const expanded = await lookup({...via,additionalBindings:[alias]})
    assert.equal(expanded.coverage.primaryMatched, false)
    assert.equal(expanded.partial, false)
    assert.deepEqual(expanded.results.map(r => [r.source,r.relation,r.destination,r.additionalBinding]),
      [['use.elyx#btn','uses_token',alias,true]])
    const paint = async ref => (await render({},ref,{path:'use.elyx'})).rgba
    assert.equal(await paint('btn'), 0x225588ff)
    assert.equal(await paint('plain'), 0x225588ff)
    write('base.elyx', 'export colors = tokens { accent: #00ff00 }')
    assert.equal(await paint('btn'), 0x00ff00ff)
    assert.equal(await paint('plain'), 0x225588ff)

    // A positive direct match can still miss a second consumer via a barrel.
    write('Preview.tsx','export function Preview() { return <div>Example</div> }')
    write('index.ts', "export {Preview as Widget} from './Preview'")
    write('views.elyx', `import "Preview.tsx" as P
import "index.ts" as I
first = frame : P.Preview {width:80px, height:40px}
second = frame : I.Widget {left:90px, width:80px, height:40px}
`)
    const view = {path:'views.elyx',address:'Preview.tsx#Preview'}
    const single = await lookup(view)
    assert.equal(single.coverage.reactReExportDependencies, 'unsupported')
    assert.equal(single.partial, false)
    assert.deepEqual(single.results.map(r => r.source), ['views.elyx#first'])
    const barrel = 'index.ts#Widget'
    const both = await lookup({...view,additionalBindings:[barrel]})
    assert.equal(both.partial, false)
    assert.equal(both.coverage.primaryMatched, true)
    assert.deepEqual(both.results.map(r => [r.source,r.relation,r.destination,!!r.additionalBinding]).sort(), [
      ['views.elyx#first','rendered_by',view.address,false],
      ['views.elyx#second','rendered_by',barrel,true]
    ])
    console.log('PASS: unverified scan, alias pixel change and re-export with a direct sibling')
  }

  // Introduce invalid metadata only after the clean inventory controls.
  const local = 'local.elyx'
  write(local, `colors = tokens { accent: #225588 }
phone = frame { width:360px, height:740px, fill:colors.accent, meta:{code:"MissingSymbol"} }
`)
  const listed = (await ask('design_tokens', {path:local,name:'colors.accent'})).structuredContent
  assert.deepEqual(listed.tokens, [])
  const selected = (await ask('design_tree', {path:local,ref:'phone',fields:['style','meta']})).structuredContent.tree
  const binding = selected.style.fills[0].color
  assert.equal(binding.token, realpathSync(join(root,local))+'#colors.accent')
  assert.equal(binding.value, 'rgb(34 85 136 / 1)')
  assert.equal(selected.meta.code, 'MissingSymbol')
  const address = local+'#colors.accent'
  const used = await lookup({path:local,address})
  assert.equal(used.partial, true)
  assert.ok(used.results.some(row => row.source === local+'#phone' &&
    row.relation === 'uses_token' && row.destination === address))
  assert.deepEqual(used.metadataIssues, [{source:local+'#phone',key:'code',reason:'expected-file-and-symbol'}])
  assert.equal(used.metadataIssuesTruncated, false)
  console.log('PASS: private binding preserved, malformed code link identified')

  if (legacy) {
    assert.equal(typo.report.working.effectiveContext.appearence, 'dark')
    console.log('REPRODUCED legacy false-success controls. Dark echo, light pixels, omitted consumer.')
  } else {
    assert.equal(listed.coverage.privateTokens, 'unsupported')
    assert.equal(variant.coverage.addressFile, 'regular')
    assert.equal(variant.coverage.primaryMatched, false)
    assert.equal(variant.coverage.tokenVariantDependencies, 'unsupported')
    const wrongCase = await lookup({...query,address:'colors.elyx#colors.SURFACE'})
    assert.equal(wrongCase.coverage.caseVariant, 'colors.elyx#colors.surface')
    assert.equal(wrongCase.coverage.primaryMatched, false)
    assert.equal(dark.report.layoutStatus, 'available')
    assert.equal(dark.report.working.effectiveContext.appearance, 'dark')
    assert.equal(light.report.working.effectiveContext.appearance, 'light')
    assert.equal(typo.report.partial, true)
    assert.deepEqual(typo.report.contextAssessment.unverifiedAxes, ['appearence'])
    assert.equal(typo.report.working.effectiveContext?.appearence, undefined)
    assert.equal(pinned.report.contextAssessment.status, 'overridden')
    for (const output of [capped,exact]) {
      assert.equal(output.report.working.sizeLimitReached, true)
      assert.equal(output.report.working.scaleVerified, false)
    }
    assert.equal(capped.report.working.layoutExceedsCap, true)
    assert.equal(exact.report.working.layoutExceedsCap, false)
    assert.ok(workspace.inventoryScope.exclusions.some(e => e.path === '.draft' && e.reason === 'hidden-directory'))
    assert.deepEqual(explicit.inventoryScope.scannedPaths, [path])
    console.log('PASS: theme and variant controls, capped and exact-fit PNGs, excluded and explicit board')
  }
} finally {
  try { await client.close() } finally { rmSync(root, {recursive:true, force:true}) }
}
