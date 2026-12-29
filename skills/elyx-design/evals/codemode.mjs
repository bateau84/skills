// Bun-only lab. The local provider supplies one deterministic execute call.
// No model account, user OpenCode configuration or global MCP registration.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {mkdtempSync, mkdirSync, realpathSync, rmSync, writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join, resolve} from 'node:path'

const partial = process.argv.includes('--partial')
await run()

// Serialized for OpenCode. This fixture has two top-level uses of one token.
async function compose(root, tools, limit) {
  const decode = x => typeof x === 'string' ? JSON.parse(x) : x
  const document = 'progress.md'
  const okf = decode(await tools.okf.external_references({expected_root: root, document}))
  const refs = okf.references.filter(r => r.relation === 'illustrated_by')
  const expected = new Set(['bar', 'secondary'])
  if (refs.length !== 2 || refs.some(r => r.document !== document ||
      r.path !== 'screen.elyx' || !expected.delete(r.symbol))) throw Error('unexpected illustrations')

  const trees = await Promise.all(refs.map(r => tools.elyx.design_tree({
    path:r.path, ref:r.symbol, fields:['instanceOf','style','resolvedSize','meta']
  })))
  const designs = trees.map((reply,i) => {
    const {tree,contexts} = decode(reply)
    const {target,instanceOf,style,resolvedSize,meta} = tree
    if (target.filePath !== root+'/'+refs[i].path || target.sourceRef !== refs[i].symbol ||
        target.overridePath !== '' || instanceOf.file !== root+'/controls.elyx' ||
        instanceOf.symbol !== 'progress') throw Error('wrong occurrence or component')
    const color = style.fills[0].color
    if (color.token !== root+'/controls.elyx#colors.accent' ||
        meta?.code !== 'progress.js#drawProgress') throw Error('unexpected binding')
    return {occurrence:refs[i].path+'#'+target.sourceRef,override:target.overridePath,
      component:'controls.elyx#'+instanceOf.symbol,contexts,height:resolvedSize.height,
      token:color.token.slice(root.length+1),value:color.value,code:meta.code}
  })
  const address = designs[0].token
  const [path,name] = address.split('#')
  const tokens = decode(await tools.elyx.design_tokens({path,name}))
  if (tokens.source !== root+'/'+path || tokens.tokens.length !== 1 ||
      designs.some(d => d.value !== tokens.tokens[0].value)) throw Error('wrong token value')

  const uses = decode(await tools.elyx.design_references({path:'screen.elyx',address,limit}))
  if (uses.partial !== false) {
    return {partial:uses.partial,truncated:uses.truncated,matches:uses.results.length,
      failed:uses.failed,issues:uses.resolutionIssues}
  }
  if (uses.truncated !== false || uses.failed.length || uses.resolutionIssues.length ||
      uses.results.length !== 2 || !designs.every(d => uses.results.some(r =>
        r.source === d.occurrence && r.target.overridePath === d.override &&
        r.relation === 'uses_token' && r.destination === address))) throw Error('mismatched consumers')

  // One reverse query covers both symbols on this sheet. It confirms
  // declarations only. The caller also checks both actual heights.
  const reverse = decode(await tools.okf.external_references({
    expected_root:root, path:'screen.elyx', relation:'illustrated_by'
  }))
  for (const design of designs) {
    const matches = reverse.references.filter(r => r.document===document &&
      r.relation==='illustrated_by' && r.path+'#'+r.symbol===design.occurrence)
    if (matches.length !== 1) throw Error('missing or ambiguous reverse illustration')
  }
  const [file,symbol] = designs[0].code.split('#')
  const result = decode(await tools.intel.symbol_definition({project_root:root,symbol}))
  if (result.index_status !== 'fresh' || result.incomplete) throw Error('incomplete index')
  if (!result.definitions.some(d => (d.file==='other.js' || d.file===root+'/other.js') &&
      d.symbol_name===symbol && d.kind==='function')) throw Error('missing collision control')
  const hits = result.definitions.filter(d => (d.file===file || d.file===root+'/'+file) &&
    d.symbol_name===symbol && d.kind==='function')
  if (hits.length !== 1) throw Error('missing or ambiguous definition')
  const definition = {file,symbol,row:hits[0].line}
  return {document,branches:designs.map(design => ({design,definition}))}
}

async function run() {
  const binary=(key,name)=>{
    const path=Bun.which(process.env[key]||name)
    if(!path) throw Error('Set '+key+' to the absolute path of '+name)
    return resolve(path)
  }
  const cli=binary('ELYX_BIN','elyx'), oc=binary('OPENCODE_BIN','opencode')
  const okf=binary('OKF_MCP_BIN','okf-mcp'), intel=binary('CODE_INTEL_MCP_BIN','code-intel-mcp')
  const dir=mkdtempSync(join(realpathSync(tmpdir()),'elyx-mode-'))
  const root=join(dir,'project'),home=join(dir,'home')
  let provider
  try {
    mkdirSync(root)
    mkdirSync(home)
    const write=(file,data)=>writeFileSync(join(root,file),data)
    execFileSync(cli,['--create','.'],{cwd:root})
    write('package.json','{"private":true,"type":"module"}')
    write('progress.md',`---
type: Architecture
title: Evaluation progress
description: Progress in the main view and dialog
tags: [evaluation]
external_refs:
  - relation: illustrated_by
    path: screen.elyx
    symbol: bar
  - relation: illustrated_by
    path: screen.elyx
    symbol: secondary
---
The main indicator is compact. The dialog retains the shared height.
`)
    write('progress.js','// @elyx controls.elyx#progress\nexport function drawProgress(bar, done) { bar.value = done }\n')
    write('other.js','export function drawProgress() {}\n')
    write('controls.elyx',`export colors = tokens { accent: #6042CD }
export progress = frame { width: 300px, height: 7px, fill: colors.accent,
 meta: { code: "progress.js#drawProgress" } }
`)
    write('screen.elyx',`import "controls.elyx" as Controls
main = frame { width: 320px, height: 40px, children: [bar] }
bar = frame : Controls.progress { height: 5px, left: 10px, top: 10px }
modal = frame { width: 320px, height: 40px, top: 60px, children: [secondary] }
secondary = frame : Controls.progress { left: 10px, top: 10px }
`)
    execFileSync(cli,['diagnostics','screen.elyx'],{cwd:root})
    const code='return await ('+compose.toString()+')('+JSON.stringify(root)+',tools,'+(partial?1:2)+')'
    let sent=0, returned
    provider=Bun.serve({hostname:'127.0.0.1',port:0,async fetch(req){
      const q=await req.json(), last=q.messages.at(-1)
      const call=q.tools?.some(t=>t.function?.name==='execute')&&last.role==='user'&&!sent
      if(call) sent++
      if(last.role==='tool') returned=last.content
      const delta=call?{role:'assistant',tool_calls:[{index:0,id:'call_123',type:'function',
        function:{name:'execute',arguments:JSON.stringify({code})}}]}:{role:'assistant',content:'Done'}
      const chunk=(delta,finish_reason)=>'data: '+JSON.stringify({id:'chatcmpl-test',object:'chat.completion.chunk',
        created:123,model:'test',choices:[{index:0,delta,finish_reason}]})+'\n\n'
      return new Response(chunk(delta,null)+chunk({},call?'tool_calls':'stop')+'data: [DONE]\n\n',
        {headers:{'Content-Type':'text/event-stream'}})
    }})
    const local=(...command)=>({type:'local',command})
    write('opencode.json',JSON.stringify({providers:{probe:{env:['PROBE_KEY'],
      package:'@opencode/ai/providers/openai-compatible',settings:{baseURL:provider.url.origin+'/v1'},
      models:{test:{name:'test',limit:{context:64000,output:6000}}}}},
      mcp:{servers:{okf:local(okf),intel:local(intel),elyx:local(binary('ELYX_MCP_BIN','elyx-mcp'),'-root',root,'-elyx',cli)}}}))
    const child=Bun.spawn([oc,'run','--standalone','-m','probe/test','--format','json','--title','Elyx lab','Trace progress'],
      {cwd:root,env:{PATH:process.env.PATH,HOME:home,PROBE_KEY:'local',OPENCODE_DISABLE_AUTOUPDATE:'1',
        OPENCODE_DISABLE_MODELS_FETCH:'1'},stdout:'pipe',stderr:'inherit',timeout:45000})
    const output=await new Response(child.stdout).text()
    const status=await child.exited
    assert.ok(status===0&&sent===1&&returned,output.slice(-1800))
    let tree
    try { tree=JSON.parse(returned) }
    catch { throw Error('Code Mode returned no tree: '+String(returned).slice(0,900)) }
    const events=output.trim().split('\n').map(JSON.parse)
    const calls=events.find(e=>e.type==='tool_use'&&e.part.tool==='execute')?.part.state.metadata?.metadata?.toolCalls
    if (Array.isArray(calls)) {
      const names=calls.map(c=>c.tool).sort()
      console.log('Nested calls:',names.join(', '))
      const expected=['elyx.design_tree','elyx.design_tree','elyx.design_tokens','elyx.design_references','okf.external_references']
      if (!partial) expected.push('okf.external_references','intel.symbol_definition')
      assert.deepEqual(names,expected.sort())
      assert.ok(calls.every(c=>c.status==='completed'))
    }
    if (partial) {
      assert.deepEqual(tree,{partial:true,truncated:true,matches:1,failed:[],issues:[]})
      console.log('PASS: incomplete consumer search stopped the handoff')
      return
    }
    assert.equal(tree.document,'progress.md')
    assert.equal(tree.branches.length,2)
    const heights={}
    for(const {design,definition} of tree.branches) {
      heights[design.occurrence]=design.height
      assert.equal(design.component,'controls.elyx#progress')
      assert.equal(design.token,'controls.elyx#colors.accent')
      assert.equal(design.value,'rgb(96 66 205 / 1)')
      assert.deepEqual(definition,{file:'progress.js',symbol:'drawProgress',row:1})
    }
    assert.deepEqual(heights,{'screen.elyx#bar':5,'screen.elyx#secondary':7})
    console.log(JSON.stringify(tree,null,2))
    console.log('PASS: both occurrences and their shared definition returned through Code Mode')
  } finally {
    provider?.stop(true)
    rmSync(dir,{recursive:true,force:true})
  }
}
