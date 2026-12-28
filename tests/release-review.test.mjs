import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import assert from 'node:assert/strict'
const read = name => readFileSync(new URL('../'+name, import.meta.url),'utf8')
const workflow = read('.github/workflows/release-review.yml')
const script = workflow.split('script: |\n')[1].replace(/^ {12}/gm,'')
const run = new (async()=>{}).constructor('context','github','process',script)
const targets = read('workflow-templates/release-review.yml').split('targets: |')[1]
async function check(files, props={}, comments=[], config=targets) {
  const writes = []
  const github = {
    paginate: async (fn,params) => {assert.equal(params.per_page,100);return fn==='prs'?[pr]:fn==='files'?files:comments},
    rest:{repos:{listPullRequestsAssociatedWithCommit:'prs'},pulls:{listFiles:'files'},issues:{listComments:'comments',
      createComment:p=>writes.push(p),updateComment:p=>writes.push(p)}}
  }
  const pr = {merged_at:"2026-12-28",number:12,base:{ref:'main'},changed_files:files.length,...props}
  await run({serverUrl:'https://github.com',repo:{owner:'a',repo:'b'},payload:{
    repository:{default_branch:'main'},after:'abc'}},github,{env:{TARGETS:config}})
  return writes
}
test('only merged default branch PRs',async()=>{
  assert.deepEqual(await check([],{merged_at:null}),[])
  assert.deepEqual(await check([],{base:{ref:'other'}}),[])
  assert.doesNotMatch(workflow,/checkout@|secrets\.|github\.event\.pull_request\.title/)
})
test('renames, shared files, omitted files and docs',async()=>{
  const [{body}] = await check([{filename:'docs/file',previous_filename:'extension/old'}])
  assert.match(body,/Chrome/)
  assert.doesNotMatch(body,/Android/)
  for(const job of [check([{filename:'shared/lib'}]),check([{filename:'doc'}],{changed_files:5000})]){
    const [{body}] = await job
    for(const name of ['Chrome','Android','iOS','macOS','Linux','Windows'])assert.ok(body.includes(name))
  }
  assert.match((await check([{filename:'README.md'}]))[0].body,/No configured/)
})
test('reruns update only our own comment and invalid config fails closed',async()=>{
  const files = [{filename:'extension/main'}]
  const [msg] = await check(files)
  const old = {...msg,id:23,user:{login:'github-actions[bot]'}}
  assert.deepEqual(await check(files,{},[old]),[])
  assert.equal((await check([{filename:'mobile/index'}],{},[old]))[0].comment_id,23)
  assert.equal((await check(files,{},[{...old,user:{login:'user'}}])).length,1)
  await assert.rejects(check(files,{},[],targets.replace('chrome-release.yml','../x.yml')))
})

test('only private studio repositories on default branch pushes can use the configured runner',()=>{
  const policy = workflow.split('  review:')[1].split('    timeout-minutes:')[0]
  assert.match(policy,/github.event_name == 'push' && !github.event.deleted &&/)
  assert.ok(policy.includes("github.ref == format('refs/heads/{0}', github.event.repository.default_branch)"))
  assert.ok(policy.replace(/\s+/g,' ').includes(
    "github.repository_owner == 'panghuli-studio' && github.event.repository.visibility == 'private' && " +
    "toJSON(github.event.repository.fork) == 'false' && vars.STUDIO_REVIEW_RUNNER || 'ubuntu-latest'"))
  assert.doesNotMatch(workflow,/inputs\.runner|checkout@/)
  assert.match(workflow,/permissions:\s+contents: read\s+pull-requests: write\s+jobs:/)
})
