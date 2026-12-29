// Run with Bun or Node and the Elyx CLI. --live also needs the MCP JS SDK
// (@modelcontextprotocol/sdk v1) and both server binaries on PATH.
// The default mode exercises real Elyx with simulated MCP replies.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {accessSync, constants, statSync, mkdirSync, mkdtempSync, writeFileSync, readFileSync, rmSync} from 'node:fs'
import {resolve, join, delimiter} from 'node:path'

const live = process.argv.includes('--live')
const requireHeaders = process.argv.includes('--require-headers')
if (requireHeaders && !live) throw Error('--require-headers needs --live')
// Resolve before switching to the disposable project. Explicit paths also
// let Bun users bypass the npm launcher's Node shebang.
function executable(name, variable) {
  const paths = process.env[variable] ? [resolve(process.env[variable])]
    : (process.env.PATH ?? '').split(delimiter).filter(Boolean).map(dir =>
      resolve(dir, process.platform === 'win32' ? name + '.exe' : name))
  for (const candidate of paths) {
    try {
      accessSync(candidate, constants.X_OK)
      if (statSync(candidate).isFile()) return candidate
    } catch { /* keep searching */ }
  }
  console.error('Missing executable: ' + name + '. Add it to PATH or set ' + variable + ' to its executable path.')
  process.exitCode = 2
}
const elyx = executable('elyx','ELYX_BIN')
const okfBin = live && executable('okf-mcp','OKF_MCP_BIN')
const codeBin = live && executable('code-intel-mcp','CODE_INTEL_MCP_BIN')
if (process.exitCode) process.exit(2)
try {
  execFileSync(elyx,['-V'],{stdio:'pipe'})
} catch (error) {
  console.error('Cannot launch ' + elyx + '. Check runtime dependencies. With Bun set ELYX_BIN to the native CLI.',error.stderr?.toString() || error.message)
  process.exit(2)
}
if (live) {
  try {
    await import('@modelcontextprotocol/sdk/client/index.js')
    await import('@modelcontextprotocol/sdk/client/stdio.js')
  } catch (error) {
    console.error('Cannot load @modelcontextprotocol/sdk v1 beside the probe:',error.message)
    process.exit(2)
  }
}
const root = mkdtempSync(resolve('elyx-probe-'))
const write = (path, data) => writeFileSync(join(root, path), data)
const cli = (...args) => execFileSync(elyx, args, {cwd:root,encoding:'utf8',stdio:'pipe'})
const inspect = (...args) => JSON.parse(cli(...args))
const clients = []
async function server(command) {
  const {Client} = await import('@modelcontextprotocol/sdk/client/index.js')
  const {StdioClientTransport} = await import('@modelcontextprotocol/sdk/client/stdio.js')
  const client = new Client({name:'elyx-probe',version:'1'})
  clients.push(client)
  await client.connect(new StdioClientTransport({command,cwd:root}))
  return async (name,args) => {
    const r = await client.callTool({name,arguments:args},undefined,{timeout:15000})
    if (r.isError) throw Error(JSON.stringify(r.content))
    return r.structuredContent ?? JSON.parse(r.content[0].text)
  }
}
const indexedDoc = join('docs','progress.md') // native graph spelling
const doc = 'docs/progress.md', path = 'screen.elyx', symbol = 'bar'
const declaration = {document:doc,relation:'illustrated_by',path,symbol}
const source = 'progress.js', fn = 'drawProgress'
const okfFixture = async name => name === 'graph_concept' ? {file_path:indexedDoc} : {references:[declaration]}
const draw = {file:source,symbol_name:fn,kind:'function',line:1}
const codeFixture = async () => ({index_status:'fresh',definitions:[{...draw,file:'other.js'},draw]})
// Older servers return [] for unknown documents and omit header edges.
// Require both directions when qualifying a header-aware build.
async function checkDocuments(okf) {
  const empty = 'empty.md'
  assert.equal((await okf('graph_concept',{file_path:empty})).file_path,empty)
  const refs = document => okf('external_references',{expected_root:root,document})
  await assert.rejects(okf('external_references',{expected_root:join(root,'docs'),document:doc}),
    /expected_root differs/)
  assert.deepEqual((await refs(empty)).references,[])
  for (const missing of ['missing.md','./'+empty,'progress.md']) {
    await assert.rejects(okf('graph_concept',{file_path:missing}),/concept not found/)
    if (requireHeaders) await assert.rejects(refs(missing),/concept not found/)
  }
  const {outgoing} = await okf('graph_relationships',{file_path:indexedDoc})
  const {incoming} = await okf('graph_relationships',{file_path:empty})
  if (!outgoing?.length && !incoming?.length && !requireHeaders) {
    console.log('LIMIT: header edge absent in both graph directions. Read relationships in source.')
    return
  }
  const forward = one(outgoing), reverse = one(incoming)
  assert.equal(forward.target,empty)
  assert.equal(reverse.source,indexedDoc)
  for (const edge of [forward,reverse]) {
    assert.equal(edge.relationship_key,'related')
    assert.equal(edge.line,0)
    assert.equal(readFileSync(join(root,doc),'utf8').split('\n')[edge.file_line-1],'  related: empty.md')
  }
  console.log('PASS: indexed empty document, header locations and inverse edge')
}
// code-intel returns zero-based source coordinates. Check the actual
// declaration too, so an offset error cannot attach a nearby link.
function checkReverseLink(lines, row) {
  assert.ok(Number.isInteger(row) && row >= 0 && row < lines.length,
    'Invalid code-intel row for drawProgress: ' + row)
  assert.ok(lines[row].startsWith('export function drawProgress('),
    'Expected drawProgress at zero-based row ' + row)
  assert.ok(row > 0 && lines[row-1] === '// @elyx controls.elyx#progress',
    'Missing or misplaced @elyx link immediately above drawProgress')
}
function one(items) {
  assert.equal(items.length,1,'missing or ambiguous match')
  return items[0]
}
async function trace(okf,code) {
  assert.equal((await okf('graph_concept',{file_path:indexedDoc})).file_path,indexedDoc)
  const refs = await okf('external_references',{expected_root:root,document:doc})
  const ref = one(refs.references.filter(r=>r.relation==='illustrated_by'))
  assert.deepEqual(ref,declaration)
  const inverse = await okf('external_references',{expected_root:root,path:ref.path,symbol:ref.symbol})
  assert.deepEqual(one(inverse.references),ref)
  const layer = inspect('tree',ref.path,'--ref',ref.symbol,'--depth','full').tree
  assert.equal(layer.target.sourceRef,ref.symbol)
  assert.equal(layer.target.filePath,join(root,path))
  assert.equal(layer.meta?.code,source+'#'+fn,'missing code link')
  const [file,name] = layer.meta.code.split('#')
  const result = await code('symbol_definition',{project_root:root,symbol:name,file})
  assert.equal(result.index_status,'fresh')
  assert.ok(!result.incomplete)
  const def = one(result.definitions.filter(d=>resolve(root,d.file)===join(root,file)&&
    d.symbol_name===name && d.kind==='function'))
  const lines = readFileSync(join(root,file),'utf8').split('\n')
  checkReverseLink(lines, def.line)
  assert.equal(layer.instanceOf.file,join(root,'controls.elyx'))
  assert.equal(layer.instanceOf.symbol,'progress')
  const color = layer.style.fills[0].color
  const tokens = inspect('tokens','controls.elyx')
  const token = one(tokens.tokens.filter(t=>tokens.source+'#'+[...t.scope,t.name].join('.')===color.token))
  assert.equal(token.value,color.value)
  return {mode:live?'MCP stdio':'MCP fixtures',document:ref.document,occurrence:ref.path+'#'+ref.symbol,
    component:layer.instanceOf.symbol,token:color.token.slice(root.length+1),value:color.value,code:layer.meta.code}
}
try {
  cli('--create','.')
  write('package.json','{"type":"module"}')
  write('empty.md','---\ntype: Guide\ntitle: No external references\ndescription: Known empty control\ntags: [evaluation]\n---\nNo links.\n')
  mkdirSync(join(root,'docs'))
  write(doc,`---
type: Architecture
title: Evaluation progress
description: Main evaluation view
tags: [evaluation]
relationships:
  related: empty.md
external_refs:
  - relation: illustrated_by
    path: screen.elyx
    symbol: bar
---
Show progress during evaluation.
`)
  write(source,'// @elyx controls.elyx#progress\nexport function drawProgress(bar, done) { bar.value = done }\n')
  write('controls.elyx',`export colors = tokens { accent: #6042CD }
export progress = frame { width: 300px, height: 7px, fill: colors.accent,
 meta: { code: "progress.js#drawProgress" } }
`)
  const screen = `import "controls.elyx" as Controls
main = frame { width: 320px, height: 40px, children: [bar] }
bar = frame : Controls.progress { left: 10px, top: 10px }
modal = frame { width: 320px, height: 40px, top: 60px, children: [secondary] }
secondary = frame : Controls.progress { left: 10px, top: 10px }
`
  write(path,screen)
  const okf = live ? await server(okfBin) : okfFixture
  const code = live ? await server(codeBin) : codeFixture
  if (live) await checkDocuments(okf)
  const check = () => assert.equal(inspect('diagnostics',path).summary.total,0)
  const png = name => execFileSync(elyx,['render',path,'--ref',name,'-o','-'],{cwd:root})
  check()
  console.log(await trace(okf,code))
  await assert.rejects(trace(async()=>({file_path:'other.md'}),code),/other.md/)
  const oneWay = (name,args) => args.path ? {references:[]} : okfFixture(name)
  await assert.rejects(trace(oneWay,code),/missing or ambiguous/)
  for (const definitions of [[{...draw,kind:'interface'}],[draw,{...draw,line:9}]]) {
    await assert.rejects(trace(okfFixture,async()=>({index_status:'fresh',definitions})),/missing or ambiguous/)
  }
  const [link, signature] = readFileSync(join(root,source),'utf8').split('\n')
  assert.throws(()=>checkReverseLink([signature],0),/Missing or misplaced/)
  assert.throws(()=>checkReverseLink([link,'',signature],2),/Missing or misplaced/)
  assert.throws(()=>checkReverseLink([link,signature,''],2),/Expected drawProgress/)
  const before = png('secondary')
  assert.deepEqual(png('bar'),before)
  assert.equal(before.readUInt32BE(20),7)
  write(path,screen.replace('left:', 'height: 5px, left:'))
  check()
  assert.equal(png('bar').readUInt32BE(20),5)
  assert.deepEqual(png('secondary'),before)
  await assert.rejects(trace(okf,async()=>({index_status:'partial',definitions:[]})),/partial/)
  write(path,screen.replace('left:', 'meta: { owner: "local" }, left:'))
  check()
  await assert.rejects(trace(okf,code),/missing code link/)
  write(path,screen.replaceAll('bar','inlineBar'))
  check()
  assert.equal(inspect('tree',path,'--ref','inlineBar').tree.target.sourceRef,'inlineBar')
  await assert.rejects(trace(okf,code),/no layer matched sourceRef/)
  console.log('Scoped edit, partial index, replaced metadata and stale reference checks passed.')
} finally {
  await Promise.allSettled(clients.map(c=>c.close()))
  rmSync(root,{recursive:true,force:true})
}
