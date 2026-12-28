import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'

const read = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8')
const workflow = read('.github/workflows/release-please.yml')
const starter = read('workflow-templates/release-please.yml')
const [check, record] = workflow.split('script: |\n').slice(1).map(section =>
  new (async()=>{}).constructor('context','github','process','core',section.split('\n      - name:')[0]))
const bot = 'example'
const sha = 'a'.repeat(40)
const head = 'release-please--branches--main'
const full_name = 'example/repo'
const config = {'bootstrap-sha':'b'.repeat(40),'separate-pull-requests':false,packages:{'.':{'release-type':'simple'}}}
const pr = {number:1,state:'OPEN',headRefOid:'tip',headRepository:{nameWithOwner:full_name},
  author:{__typename:'Bot',login:bot},labels:{nodes:[{name:'autorelease: pending'}]}}

async function run(fn, opts={}) {
  const writes = []
  const context = {repo:{owner:'example',repo:'repo'},sha,payload:{repository:{full_name,default_branch:'main'}}}
  const github = {
    paginate:async()=>opts.merges ?? [{merged_at:'now',merge_commit_sha:sha,base:{ref:'main'}}],
    graphql:async (query,args)=>{
      if (query.includes('mutation')) return writes.push(args.input)
      assert.equal(args.head,head)
      return {repository:{pullRequests:{nodes:opts.prs || [],pageInfo:{hasNextPage:false}}}}
    },
    rest:{
      git:{getRef:async({ref})=>{
        if(ref!=='heads/main' && !opts.tip)throw Object.assign(new Error(),{status:404})
        return {data:{object:{sha:ref==='heads/main'?opts.main||sha:opts.tip}}}
      }},
      repos:{
        getContent:async({path})=>({data:{content:Buffer.from(JSON.stringify(path.includes('config')?
          {...config,...opts.config}:{'.':'1.2.3'})).toString('base64')}}),
        compareCommitsWithBasehead:async()=>({data:{status:'ahead',ahead_by:opts.depth||2}}),
        getCommit:async()=>({data:{author:{login:opts.author||'example[bot]'},parents:[{sha:opts.parent||sha}],
          commit:{message:opts.message||'chore: release main'}}})
      },
      issues:{removeLabel:async item=>writes.push([item.issue_number,item.name])},
      pulls:{list:async()=>({data:opts.empty?[]:[{user:{login:opts.user||'example[bot]'},head:{repo:{full_name},ref:head,sha:'tip'},base:{ref:'main'}}]})}
    }
  }
  await fn(context,github,{env:{APP_SLUG:bot}},{info(){},setOutput:(k,v)=>writes.push([k,v])})
  return writes
}

test('push on main only, scoped OIDC and no publication',()=>{
  assert.match(starter,/branches: \[main\]/)
  assert.match(workflow,/github.repository_owner == 'panghuli-studio'/)
  assert.match(workflow,/github.ref == 'refs\/heads\/main'/)
  assert.match(workflow,/!github.event.repository.fork/)
  assert.match(workflow,/skip-github-release: true/)
  assert.match(workflow,/permission-contents: write\s+permission-pull-requests: write/)
  assert.doesNotMatch(workflow+starter,/private-key:|checkout@|workflow_dispatch|repositories:|secrets\.|mergePullRequest|createRelease/)
  for(const [,ref] of workflow.matchAll(/uses: .*@(\S+)/g)) assert.match(ref,/^[0-9a-f]{40}$/)
})
test('direct pushes, superseded merges and invalid boundaries',async()=>{
  assert.deepEqual(await run(check,{merges:[]}),[])
  assert.deepEqual(await run(check,{main:'later'}),[])
  await assert.rejects(run(check,{config:{'bootstrap-sha':''}}),/bootstrap/)
  await assert.rejects(run(check,{depth:500}),/reachable/)
  await assert.rejects(run(check,{config:{'separate-pull-requests':true}}),/combined/)
})
test('only remove pending from this App after merge, not on close or rerun',async()=>{
  const merged={...pr,state:'MERGED'}
  const prs=[merged,{...pr,state:'CLOSED',number:2},{...merged,number:3,author:{__typename:'User',login:bot}}]
  assert.deepEqual(await run(check,{prs}),[[1,'autorelease: pending'],['run','true']])
  prs[0]={...merged,labels:{nodes:[]}}
  assert.deepEqual(await run(check,{prs}),[['run','true']])
  assert.deepEqual(await run(check,{prs:[pr],tip:'tip'}),[['run','true']])
})
test('preserve foreign work and reject auto-merge',async()=>{
  for (const patch of [{author:{login:'other'}},{headRepository:null},{autoMergeRequest:{}},{labels:{nodes:[]}}])
    await assert.rejects(run(check,{prs:[{...pr,...patch}]}),/Unexpected/)
  await assert.rejects(run(check,{tip:'orphan'}),/Reserved/)
  await assert.rejects(run(check,{tip:'tip',prs:[pr],author:'human'}),/Reserved/)
})
test('record each reviewed main SHA on the App PR, with optimistic locking',async()=>{
  assert.deepEqual(await run(record,{empty:true}),[])
  const [input]=await run(record)
  assert.equal(input.branch.branchName,head)
  assert.equal(input.expectedHeadOid,'tip')
  const [file]=input.fileChanges.additions
  assert.equal(file.path,'release-please-config.json')
  const next=JSON.parse(Buffer.from(file.contents,'base64'))
  assert.deepEqual(next,{...config,'last-release-sha':sha})
  assert.deepEqual(await run(check,{config:next}),[['run','true']])
  assert.deepEqual(await run(record,{message:input.message.headline}),[])
  await assert.rejects(run(record,{parent:'other'}),/base changed/)
  await assert.rejects(run(record,{user:'other'}),/Unexpected/)
})
