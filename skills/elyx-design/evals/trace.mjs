// Run with Node 24+ and elyx on PATH. --live also needs the MCP JS SDK
// (@modelcontextprotocol/sdk v1) and both server binaries on PATH.
// The default mode exercises real Elyx with simulated MCP replies.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {mkdtempSync, writeFileSync, readFileSync, rmSync} from 'node:fs'
import {resolve, join} from 'node:path'

const live = process.argv.includes('--live')
const root = mkdtempSync(resolve('elyx-probe-'))
const write = (path, data) => writeFileSync(join(root, path), data)
const cli = (...args) => execFileSync('elyx', args, {cwd:root,encoding:'utf8',stdio:'pipe'})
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
const doc = 'progress.md', path = 'screen.elyx', symbol = 'bar'
const declaration = {document:doc,relation:'illustrated_by',path,symbol}
const source = 'progress.js', fn = 'drawProgress'
const okfFixture = async () => ({references:[declaration]})
const codeFixture = async () => ({index_status:'fresh',definitions:[{file:source,symbol_name:fn,line:2}]})
function one(items) {
  assert.equal(items.length,1,'missing or ambiguous match')
  return items[0]
}
async function trace(okf,code) {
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
  const def = one(result.definitions.filter(d=>resolve(root,d.file)===join(root,file)&&d.symbol_name===name))
  const lines = readFileSync(join(root,file),'utf8').split('\n')
  assert.equal(lines[def.line-2],'// @elyx controls.elyx#progress')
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
  write(doc,`---
type: Architecture
title: Evaluation progress
description: Main evaluation view
tags: [evaluation]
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
  const okf = live ? await server('okf-mcp') : okfFixture
  const code = live ? await server('code-intel-mcp') : codeFixture
  const check = () => assert.equal(inspect('diagnostics',path).summary.total,0)
  const png = name => execFileSync('elyx',['render',path,'--ref',name,'-o','-'],{cwd:root})
  check()
  console.log(await trace(okf,code))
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
