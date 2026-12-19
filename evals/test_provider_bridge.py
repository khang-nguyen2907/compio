"""Offline, real subprocess tests with fake official CLI contracts. No subscription calls."""
import json
import os
import errno
import pty
import select
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import compio
import provider_bridge as bridge
from probe_worker_permissions import native_metadata_dirs
from gemini_worker_guard import decision as guard_decision

FAKE = """#!{python}
import json,os,sys,time,subprocess,re
from pathlib import Path
name=Path(sys.argv[0]).name
argv=sys.argv[1:]
if '--version' in argv:
 print(name+' 99.test'); sys.exit(0)
if argv[:2]==['auth','status']:
 print(json.dumps({{'authMethod':'claude.ai'}}));sys.exit(0)
if argv[:2]==['login','status']:
 print('Logged in using ChatGPT');sys.exit(0)
if argv[:2]==['login','--status']:
 print('Signed in');sys.exit(0)
if argv[:2]==['usage','--json']:
 print('{{"remaining":50}}');sys.exit(0)
if os.environ.get('COMPIO_EXECUTION_ROLE')=='master':
 assert os.environ.get('COMPIO_MASTER_SESSION')
 assert 'COMPIO_MASTER_AUTHORITY' not in os.environ
 assert 'COMPIO_MASTER_TOKEN' not in os.environ
 assert not any(k.startswith('PSTACK_') for k in os.environ)
 assert 'OPENAI_API_KEY' not in os.environ
 assert 'active Compio Master' in argv[-1]
 assert 'Use only these canonical role IDs' in argv[-1]
 assert 'code-worker' in argv[-1] and 'data-worker' in argv[-1] and 'scope-reviewer' in argv[-1]
 write_roles=argv[-1].split('Only these roles are eligible for candidate-write: ',1)[1].split('. ',1)[0]
 assert 'code-worker' in write_roles and 'data-worker' not in write_roles
 session=re.search(r'--master-session ([0-9a-f]{{32}})',argv[-1]).group(1)
 assert session==os.environ['COMPIO_MASTER_SESSION']
 if name=='claude':
  policy=Path(argv[argv.index('--append-system-prompt-file')+1])
  assert policy==Path(os.environ['TEST_MASTER_RUNTIME']).parents[1]/'skills/research-engineering-mode/SKILL.md'
  assert 'Triage every request' in policy.read_text()
  settings=json.loads(argv[argv.index('--settings')+1])
  hook=settings['hooks']['PreToolUse'][0]['hooks'][0]['command']
  command=re.search(r'`([^`]+ verify-master)`',argv[-1]).group(1)
  def decision(tool, inputs, **extra):
   event=dict(tool_name=tool,tool_input=inputs,cwd=str(Path.cwd()),**extra)
   output=subprocess.check_output(hook,shell=True,input=json.dumps(event),text=True)
   return json.loads(output)['hookSpecificOutput']['permissionDecision'] if output else None
  assert decision('Bash',dict(command=command)) is None
  accept=command.removesuffix(' verify-master')+' accept T1 --evidence '
  assert decision('Bash',dict(command=accept+'"reviewer PASS: A && B checked"')) is None
  assert decision('Bash',dict(command=accept+'"$(git status)"'))=='deny'
  assert decision('Bash',dict(command=accept+'"reviewer PASS" && git status'))=='deny'
  assert decision('Bash',dict(command=command.removesuffix(' verify-master')+' --help')) is None
  assert decision('Bash',dict(command='git status --short'))=='deny'
  assert decision('Bash',dict(command=command+' && git status'))=='deny'
  assert decision('Bash',dict(command='git status --short'),agent_id='worker-fixture') is None
  assert decision('Write',dict(file_path='.gitignore'))=='deny'
  assert decision('Write',dict(file_path='research/tasks/T1.json')) is None
  assert decision('WebFetch',dict(url='https://example.com'))=='deny'
  assert decision('Agent',dict(prompt='Inspect repository')) is None
 # Emulate native shell tool execution which strips ALL inherited Compio env.
 env={{k:v for k,v in os.environ.items() if not k.startswith('COMPIO_')}}
 prefix=[sys.executable,os.environ['TEST_MASTER_RUNTIME'],'--project',str(Path.cwd()),'--master-session',session]
 subprocess.run(prefix+['verify-master'],env=env,check=True)
 assert 'status --summary` at startup and before each dispatch' in argv[-1]
 snapshot=json.loads(subprocess.check_output(prefix+['status','--summary'],env=env))
 assert snapshot['master']['provider'] == ('gemini' if name == 'agy' else name)
 task=os.environ.get('TEST_MASTER_ACCEPT_TASK','T1')
 if task=='none': sys.exit(0)
 result=subprocess.run(prefix+['accept',task,'--evidence','native Master handoff fixture'],env=env,check=False)
 sys.exit(result.returncode)
assert os.environ.get('COMPIO_EXECUTION_ROLE')=='worker'
assert 'COMPIO_MASTER_TOKEN' not in os.environ
assert 'COMPIO_MASTER_AUTHORITY' not in os.environ
assert 'COMPIO_MASTER_SESSION' not in os.environ
assert not any(k.startswith('PSTACK_') for k in os.environ)
assert 'OPENAI_API_KEY' not in os.environ
assert '--model' in argv
selected_model=argv[argv.index('--model')+1]
if name=='claude': assert selected_model.startswith('claude-') and '--effort' in argv
if name=='codex': assert selected_model.startswith('gpt-') and any(a.startswith('model_reasoning_effort=') for a in argv)
if name=='agy': assert selected_model.startswith('gemini-4-') and 'orchestrator' not in selected_model
prompt=sys.stdin.read()
if name=='agy':
 message=json.loads(prompt)
 assert message['event']=='user'
 prompt=message['message']['content']
assert 'No delegation' in prompt
workspace=Path(argv[argv.index('--add-dir')+1]) if name=='agy' else Path.cwd()
assert 'original evidence' not in prompt
if 'SLOW_FIXTURE' in prompt: time.sleep(2)
if 'MALFORMED_FIXTURE' in prompt: print('not-json');sys.exit(0)
if 'QUOTA_FIXTURE' in prompt and name=='claude':
 if 'PARTIAL_QUOTA_FIXTURE' in prompt: (workspace/'partial.txt').write_text('checkpoint')
 print(json.dumps({{'type':'result','subtype':'error','is_error':True,'errors':['quota exhausted']}}));sys.exit(1)
if 'MUTATE_FIXTURE' in prompt: (workspace/'excerpt.md').write_text('unexpected')
response='COMPIO_SMOKE_OK' if 'Synthetic connectivity test' in prompt else 'candidate evidence'
if 'DISCOVERY_FIXTURE' in prompt:
 assert 'DISCOVERED_SECRET_MARKER' not in prompt and 'nested/large.bin' not in prompt
 with (workspace/'nested'/'large.bin').open('rb') as f:
  f.seek(-24,2); response=f.read().decode()
if 'GUIDANCE_FIXTURE' in prompt:
 assert 'Role source:' in prompt and '/agents/paper-analyst.md' in prompt
 assert 'When a claim needs a source pointer, use [evidence grounding]' in prompt
 assert any(line.startswith('Default role skill source: ') and line.endswith('/skills/principle-evidence-grounding/SKILL.md') for line in prompt.splitlines())
 assert '# Evidence grounding' in prompt
 assert 'Task guidance pointer:' in prompt and '/skills/principle-progressive-disclosure/SKILL.md' in prompt
 assert '/playbooks/environment-setup.md#verify-the-runtime' in prompt
 assert '# Environment setup' not in prompt and '# Progressive disclosure' not in prompt
if 'LOCAL_COMPUTE_FIXTURE' in prompt:
 target=json.loads(next(l.split(': ',1)[1] for l in prompt.splitlines() if l.startswith('Approved write paths: ')))[0]
 subprocess.run([sys.executable,'-c',"from pathlib import Path; import sys; Path(sys.argv[1]).write_text(str(sum([1,2,3])))",str(workspace/target)],check=True)
 response='computed 6'
if 'PARTIAL_QUOTA_FIXTURE' in prompt and name!='claude':
 assert 'Master-reviewed resume instructions' in prompt
 assert (workspace/'partial.txt').read_text()=='checkpoint'
 (workspace/'partial.txt').write_text('completed from checkpoint')
 response='resumed'
if 'ASSISTANCE_FIXTURE' in prompt:
 response='request Master: independent evidence review' if 'Master-reviewed resume instructions' not in prompt else 'continued after assistance'
web='Approved external capabilities: ["mcp", "web"]' in prompt or 'Approved external capabilities: ["web"]' in prompt
if name=='claude':
 assert '--tools' in argv and 'Agent' in argv[argv.index('--disallowedTools')+1].split(',')
 assert 'Glob' in argv[argv.index('--tools')+1] and 'Grep' in argv[argv.index('--tools')+1]
 assert ('WebSearch' in argv[argv.index('--tools')+1])==web
 if 'LOCAL_COMPUTE_FIXTURE' in prompt: assert 'Bash' in argv[argv.index('--tools')+1]
 print(json.dumps({{'type':'result','subtype':'success','is_error':False,'result':response,'session_id':'fixture'}}))
elif name=='codex':
 assert 'agents.enabled=false' in argv and 'features.shell_tool=true' in argv
 assert 'features.multi_agent=false' in argv and 'features.multi_agent_v2=false' in argv
 assert ('web_search="live"' in argv)==web
 print(json.dumps({{'type':'item.completed','item':{{'type':'agent_message','text':response}}}}))
 print(json.dumps({{'type':'turn.completed','usage':{{}}}}))
elif name=='agy':
 assert '--sandbox' in argv and 'stream-json' in argv
 settings=json.loads(argv[argv.index('--settings')+1])
 assert settings['agentMode'] in ('','accept-edits') and settings['toolPermission'] in ('strict','proceed-in-sandbox')
 assert '--mode' not in argv and 'unsandboxed(*)' not in settings['permissions']['deny']
 assert argv[argv.index('--agent')+1]=='compio-isolated-worker'
 profile=Path('.agents/agents/compio-isolated-worker/agent.md').read_text()
 assert json.loads(Path('.agents/hooks.json').read_text())['compio-worker-delegation-guard']['PreToolUse'][0]['matcher']=='*'
 assert 'excludeDefaultComponents: true' in profile
 tools=json.loads(next(l.split(': ',1)[1] for l in profile.splitlines() if l.startswith('tools: ')))
 assert not set(tools)&{{'invoke_subagent','define_subagent','run_workflow','browser_subagent'}}
 assert ('search_web' in tools)==web
 if 'LOCAL_COMPUTE_FIXTURE' in prompt: assert 'run_command' in tools
 print(json.dumps({{'event':'init','init':{{'tools':tools}}}}))
 print(json.dumps({{'event':'result','result':{{'status':'SUCCESS','response':response}}}}))
"""


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); self.project=self.root/'project'; self.project.mkdir()
        self.bin=self.root/'bin'; self.bin.mkdir()
        for name in ('claude','codex','agy'):
            p=self.bin/name; p.write_text(FAKE.format(python=sys.executable)); p.chmod(0o700)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(('COMPIO_', 'PSTACK_'))}
        self.env.update(PATH=str(self.bin)+os.pathsep+os.environ.get('PATH',''), OPENAI_API_KEY='must-not-leak')
        (self.project/'excerpt.md').write_text('original evidence')
        self.evidence=self.project/'qualification.txt'; self.evidence.write_text('SYNTHETIC TEST ONLY')
        self.token=self.call('claim','--provider','claude')[1]['master_token']
        self.env['COMPIO_MASTER_TOKEN']=self.token

    def cmd(self,*args):
        return [sys.executable,str(ROOT/'scripts/compio.py'),'--project',str(self.project),*args]
    def call(self,*args,env=None):
        p=subprocess.run(self.cmd(*args),env=env or self.env,text=True,capture_output=True,timeout=15)
        return p.returncode,json.loads(p.stdout)
    def terminal(self,*args,env=None):
        master,slave=pty.openpty()
        try:
            p=subprocess.Popen(self.cmd(*args),env=env or self.env,stdin=slave,stdout=slave,stderr=slave)
            chunks=[]
            deadline=time.monotonic()+15
            try:
                while time.monotonic()<deadline:
                    readable,_,_=select.select([master],[],[],.1)
                    if readable:
                        try: data=os.read(master,4096)
                        except OSError as e:
                            if e.errno!=errno.EIO: raise
                            break
                        if not data: break
                        chunks.append(data)
                    elif p.poll() is not None:
                        break
                return p.wait(timeout=max(.1,deadline-time.monotonic())),b''.join(chunks).decode(errors='replace')
            finally:
                if p.poll() is None: p.kill(); p.wait()
        finally:
            os.close(slave)
            os.close(master)
    def task(self,tid='T1',providers=None,objective='Extract evidence',**kwargs):
        data={'id':tid,'role':'paper-analyst','objective':objective,'contract':'read only; evidence pointer; no reviewer required for this synthetic test','inputs':['excerpt.md'],'providers':providers or ['claude','codex','gemini'],'access':'read-only','timeout_s':10}
        data.update(kwargs)
        path=self.project/f'{tid}.json'; path.write_text(json.dumps(data)); return str(path)
    def qualify(self,*providers):
        for p in providers:
            rc,r=self.call('qualify',p,'--access','read-only','--evidence',str(self.evidence),'--confirm')
            self.assertEqual(rc,0,r)

    def test_migrate_legacy_registry_preserves_authority_history_and_retry(self):
        self.qualify('claude')
        pending = self.task('Pending', ['claude'])
        retry = self.task('Retry', ['claude'])
        for task_file in (pending, retry):
            rc, result = self.call('dispatch', task_file, env=dict(self.env, PSTACK_MASTER_TOKEN='must-not-leak'))
            self.assertEqual(rc, 0, result)

        current = self.project / '.compio'
        legacy = self.project / '.pstack'
        state_file = current / 'state.json'
        state = json.loads(state_file.read_text())
        for record in state['providers']['claude'].values():
            record['adapter_sha256'] = compio.digest(b'previous adapter and hook')
        session = 'a' * 32
        state['master']['session_id'] = session
        compio.atomic_write(current / f'.master-session-{session}.json', {'token': self.token})

        archives = {}
        for task in state['tasks'].values():
            attempt = task['attempts'][0]
            path = self.project / attempt['result']
            result = json.loads(path.read_text())
            old_path = Path('.pstack', *Path(attempt['result']).parts[1:])
            result['artifact_dir'] = str(old_path.parent)
            path.write_text(json.dumps(result))
            attempt.update(result=str(old_path), result_sha256=compio.digest(path.read_bytes()))
            archives[path] = path.read_bytes()

        task, workspace, fingerprints = compio.task_load(self.project, retry)
        prompt = compio.build_prompt(task, workspace, fingerprints)
        old_prompt = prompt.replace('COMPIO EXECUTION ROLE:', 'PSTACK EXECUTION ROLE:', 1)
        old_hash = compio.jsonhash({
            'task': task,
            'inputs': fingerprints,
            'prompt_sha256': compio.digest(old_prompt.encode()),
        })
        state['tasks']['Retry']['spec_sha256'] = old_hash
        compio.atomic_write(state_file, state)
        state_before = state_file.read_bytes()
        current.rename(legacy)

        rc, status = self.call('status')
        self.assertEqual(rc, 0, status)
        self.assertFalse(legacy.exists())
        self.assertEqual(state_file.read_bytes(), state_before)
        self.assertEqual(status['providers'], state['providers'])
        self.assertEqual(status['tasks']['Pending']['attempts'][0]['result'], '.compio/runs/Pending/a001/result.json')
        self.assertEqual(self.call('--master-session', session, 'verify-master')[0], 0)
        self.assertEqual(self.call('accept', 'Pending', '--evidence', 'verified original evidence')[0], 0)
        rc, result = self.call('dispatch', self.task('Fresh', ['claude']))
        self.assertEqual(rc, 2, result)
        self.assertEqual(result['providers'][0]['reason'], 'UNQUALIFIED_OR_CHANGED')
        self.qualify('claude')
        revised = self.task('Retry', ['claude'], objective='Changed objective')
        self.assertEqual(self.call('dispatch', revised, '--retry', '--resume-evidence', 'checked prior attempt')[0], 2)
        retry = self.task('Retry', ['claude'])
        rc, result = self.call('dispatch', retry, '--retry', '--resume-evidence', 'checked prior attempt')
        self.assertEqual(rc, 0, result)
        self.assertEqual(result['attempt'], 'a002')
        retried = json.loads((self.project / result['result']).with_name('task.json').read_text())
        self.assertEqual(retried['spec_sha256'], old_hash)
        for path, contents in archives.items():
            self.assertEqual(path.read_bytes(), contents)

    def test_legacy_worker_cannot_trigger_migration_or_mutate_state(self):
        current = self.project / '.compio'
        legacy = self.project / '.pstack'
        current.rename(legacy)
        env = dict(self.env, PSTACK_EXECUTION_ROLE='worker', COMPIO_EXECUTION_ROLE='master')
        self.assertEqual(self.call('status', env=env)[0], 2)
        self.assertEqual(self.call('release', env=env)[0], 2)
        self.assertTrue((legacy / 'state.json').is_file())
        self.assertFalse(current.exists())

    def test_migration_refuses_conflicting_registries_and_symlinks(self):
        current = self.project / '.compio'
        legacy = self.project / '.pstack'
        before = (current / 'state.json').read_bytes()
        legacy.mkdir()
        (legacy / 'state.json').write_text('legacy state')
        rc, result = self.call('status')
        self.assertEqual(rc, 2, result)
        self.assertIn('both .pstack and .compio', result['reason'])
        self.assertEqual((current / 'state.json').read_bytes(), before)
        self.assertEqual((legacy / 'state.json').read_text(), 'legacy state')

        legacy.rename(self.project / 'saved-registry')
        legacy.symlink_to(current, target_is_directory=True)
        rc, result = self.call('status')
        self.assertEqual(rc, 2, result)
        self.assertIn('symlink', result['reason'])
        self.assertEqual((current / 'state.json').read_bytes(), before)

    def test_each_provider_candidate_then_accept(self):
        self.qualify('claude','codex','gemini')
        for i,p in enumerate(('claude','codex','gemini')):
            tid=f'T{i}'
            rc,r=self.call('dispatch',self.task(tid,[p],objective='GUIDANCE_FIXTURE',guides=[
                'skills/principle-progressive-disclosure/SKILL.md',
                'skills/research-engineering-mode/playbooks/environment-setup.md#verify-the-runtime',
            ]))
            self.assertEqual(rc,0,r); self.assertEqual(r['status'],'CANDIDATE')
            self.assertEqual(r['acceptance'],'UNREVIEWED')
            self.assertEqual(self.call('accept',tid,'--evidence','fixture direct check')[1]['acceptance'],'ACCEPTED')
        self.assertEqual((self.project/'excerpt.md').read_text(),'original evidence')
    def test_smoke_requires_confirmation_and_does_not_qualify(self):
        self.assertEqual(self.call('smoke')[0],2)
        before=(self.project/'.compio/state.json').read_bytes()
        rc,results=self.call('smoke','--confirm')
        self.assertEqual(rc,0,results)
        self.assertEqual([r['status'] for r in results],['PASS']*3)
        self.assertEqual((self.project/'.compio/state.json').read_bytes(),before)
        env=dict(self.env,COMPIO_EXECUTION_ROLE='worker')
        self.assertEqual(self.call('smoke','--confirm',env=env)[0],2)
    def test_unqualified_block_and_explicit_retry(self):
        t=self.task()
        self.assertEqual(self.call('dispatch',t)[1]['status'],'BLOCKED')
        self.qualify('codex')
        self.assertEqual(self.call('dispatch',t,'--retry')[1]['provider'],'codex')
    def test_quota_failover_keeps_spec_and_attempts(self):
        self.qualify('claude','codex')
        rc,r=self.call('dispatch',self.task(objective='QUOTA_FIXTURE'))
        self.assertEqual(rc,0,r)
        self.assertEqual(r['provider'],'codex')
        attempts=self.call('status')[1]['tasks']['T1']['attempts']
        self.assertEqual([a['status'] for a in attempts],['FAILED','CANDIDATE'])
        self.assertEqual(attempts[0]['reason'],'QUOTA_EXHAUSTED')

    def test_status_summary_keeps_outstanding_work_and_full_history_available(self):
        self.qualify('claude', 'codex')
        self.assertEqual(self.call('dispatch', self.task('Accepted', ['claude']))[0], 0)
        self.assertEqual(self.call('accept', 'Accepted', '--evidence', 'fixture direct check')[0], 0)
        rc, candidate = self.call('dispatch', self.task('Pending', ['claude', 'codex'], objective='QUOTA_FIXTURE'))
        self.assertEqual(rc, 0, candidate)
        self.assertEqual(self.call('dispatch', self.task('Blocked', ['gemini']))[1]['status'], 'BLOCKED')

        state_file = self.project / '.compio/state.json'
        before = state_file.read_bytes()
        rc, summary = self.call('status', '--summary')
        self.assertEqual(rc, 0, summary)
        self.assertEqual(summary['master']['provider'], 'claude')
        self.assertNotIn('digest', summary['master'])
        self.assertNotIn('live_providers', summary)
        self.assertEqual(summary['accepted_task_count'], 1)
        self.assertEqual(set(summary['tasks']), {'Pending', 'Blocked'})
        pending = summary['tasks']['Pending']
        self.assertEqual(pending['status'], 'CANDIDATE')
        self.assertEqual(pending['latest_attempt']['id'], 'a002')
        self.assertEqual(pending['latest_attempt']['provider'], 'codex')
        self.assertEqual(pending['latest_attempt']['result'], candidate['result'])
        self.assertNotIn('attempts', pending)
        self.assertNotIn('latest_attempt', summary['tasks']['Blocked'])
        self.assertEqual(summary['tasks']['Blocked']['blocked'][0]['reason'], 'UNQUALIFIED_OR_CHANGED')

        rc, full = self.call('status')
        self.assertEqual(rc, 0, full)
        self.assertEqual(full['tasks']['Accepted']['acceptance'], 'ACCEPTED')
        self.assertEqual(len(full['tasks']['Pending']['attempts']), 2)
        self.assertEqual(summary['providers'], {provider: sorted(records) for provider, records in full['providers'].items()})
        self.assertLess(len(json.dumps(summary)), len(json.dumps(full)))
        rc, probed = self.call('status', '--summary', '--probe')
        self.assertEqual(rc, 0, probed)
        self.assertEqual({p['provider'] for p in probed.pop('live_providers')}, {'claude', 'codex', 'gemini'})
        self.assertEqual(probed, summary)
        self.assertEqual(state_file.read_bytes(), before)

    def test_worker_cannot_claim_dispatch_or_qualify(self):
        env=dict(self.env,COMPIO_EXECUTION_ROLE='worker')
        for args in [('claim','--provider','codex','--takeover'),('dispatch',self.task()),('qualify','claude','--access','read-only','--evidence',str(self.evidence),'--confirm')]:
            self.assertEqual(self.call(*args,env=env)[0],2)
        self.assertEqual(self.call('status',env=env)[0],0)
    def test_takeover_rejects_stale_token(self):
        no_token=self.env.copy(); no_token.pop('COMPIO_MASTER_TOKEN')
        self.assertEqual(self.call('claim','--provider','codex','--takeover',env=no_token)[0],2)
        new=self.call('claim','--provider','codex','--takeover')[1]['master_token']
        self.assertEqual(self.call('dispatch',self.task())[0],2)
        self.env['COMPIO_MASTER_TOKEN']=new
        self.qualify('codex')
        self.assertEqual(self.call('dispatch',self.task())[1]['provider'],'codex')
        self.assertNotIn('digest',self.call('status')[1]['master'])
    def test_operator_master_launch_transfers_without_token_copy(self):
        self.qualify('claude','codex')
        self.assertEqual(self.call('dispatch',self.task())[1]['status'],'CANDIDATE')
        operator=dict(self.env,TEST_MASTER_RUNTIME=str(ROOT/'scripts/compio.py'))
        operator.pop('COMPIO_MASTER_TOKEN')
        before=(self.project/'.compio/state.json').read_bytes()
        self.assertEqual(self.call('master','codex','--takeover',env=operator)[0],2)
        for role in ('worker','master'):
            rc,out=self.terminal('master','codex','--takeover',env=dict(operator,COMPIO_EXECUTION_ROLE=role))
            self.assertEqual(rc,2,out)
        rc,out=self.terminal('master','codex',env=operator)
        self.assertEqual(rc,2,out)
        self.assertEqual((self.project/'.compio/state.json').read_bytes(),before)
        rc,out=self.terminal('master','codex','--takeover',env=operator)
        self.assertEqual(rc,0,out)
        self.assertIn('"status": "AUTHORIZED"',out)
        self.assertIn('"acceptance": "ACCEPTED"',out)
        self.assertNotIn('master_token',out); self.assertNotIn(self.token,out)
        state=self.call('status')[1]
        self.assertEqual(state['master']['provider'],'codex')
        self.assertEqual(state['tasks']['T1']['acceptance'],'ACCEPTED')
        self.assertEqual(len(state['tasks']['T1']['attempts']),1)
        self.assertEqual(self.call('dispatch',self.task('T2'))[0],2)
        private=json.loads((self.project/'.compio/state.json').read_text())['master']
        session=private['session_id']
        path=self.project/'.compio'/f'.master-session-{session}.json'
        self.assertNotIn('session_id',state['master'])
        self.assertEqual(path.stat().st_mode & 0o777,0o600)
        capability=json.loads(path.read_text())['token']
        self.assertNotIn(capability,out)
        self.assertEqual(self.call('--master-session',session,'verify-master',env=operator)[0],0)
        self.assertEqual(self.call('--master-session',session,'verify-master',env=dict(operator,COMPIO_EXECUTION_ROLE='worker'))[0],2)
        rc,out=self.terminal('master','gemini','--takeover',env=dict(operator,TEST_MASTER_ACCEPT_TASK='none'))
        self.assertEqual(rc,0,out)
        self.assertFalse(path.exists())
        self.assertEqual(self.call('--master-session',session,'verify-master',env=operator)[0],2)
        self.assertEqual(self.call('status')[1]['master']['provider'],'gemini')
        rc,out=self.terminal('master','claude','--takeover',env=dict(operator,TEST_MASTER_ACCEPT_TASK='none'))
        self.assertEqual(rc,0,out)
        self.assertIn('Claude Master policy',out)
        self.assertIn('coordination hook configured',out)
        self.assertEqual(self.call('status')[1]['master']['provider'],'claude')
    def test_concurrent_reservation_and_live_state(self):
        self.qualify('claude','codex')
        first=self.task('slow',['claude'],objective='SLOW_FIXTURE')
        second=self.task('second',['claude','codex'],objective='SLOW_FIXTURE')
        processes=[]
        try:
            processes.append(subprocess.Popen(self.cmd('dispatch',first),env=self.env,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE))
            for _ in range(80):
                state=self.call('status')[1]
                if state['tasks'].get('slow',{}).get('status')=='RUNNING':break
                time.sleep(.03)
            else:self.fail('running state not observed')
            processes.append(subprocess.Popen(self.cmd('dispatch',second),env=self.env,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE))
            for _ in range(80):
                state=self.call('status')[1]
                if state['running_by_provider']['claude']==2:break
                time.sleep(.03)
            else:self.fail('two simultaneous tasks on Claude not observed')
            self.assertEqual(state['tasks']['slow']['attempts'][0]['provider'],'claude')
            self.assertEqual(state['tasks']['second']['attempts'][0]['provider'],'claude')
            summary = self.call('status', '--summary')[1]
            self.assertEqual(summary['running_by_provider']['claude'], 2)
            for tid in ('slow', 'second'):
                self.assertEqual(summary['tasks'][tid]['latest_attempt']['status'], 'RUNNING')
            self.assertEqual(self.call('dispatch',first)[0],2)
            r=self.call('dispatch',self.task('third',['codex']))[1]
            self.assertEqual(r['provider'],'codex')
            for p in processes:
                out,err=p.communicate(timeout=10)
                self.assertEqual(json.loads(out)['status'],'CANDIDATE',err)
            self.assertEqual(self.call('status')[1]['running_by_provider'],{'claude':0,'codex':0,'gemini':0})
        finally:
            for p in processes:
                if p.poll() is None:p.kill();p.communicate()
    def test_readonly_violation_never_accepts(self):
        self.qualify('claude')
        r=self.call('dispatch',self.task(objective='MUTATE_FIXTURE'))[1]
        self.assertEqual(r['reason'],'SOURCE_CHANGED_DURING_READ_ONLY_TASK')
        self.assertEqual((self.project/'excerpt.md').read_text(),'unexpected')
        self.assertEqual(self.call('accept','T1','--evidence','bad')[0],2)
    def test_malformed_output_not_fallback(self):
        self.qualify('claude','codex')
        r=self.call('dispatch',self.task(objective='MALFORMED_FIXTURE'))[1]
        self.assertEqual(r['status'],'FAILED')
        self.assertEqual(len(self.call('status')[1]['tasks']['T1']['attempts']),1)
    def test_revision_or_duplicate_blocked(self):
        self.qualify('claude')
        t=self.task()
        self.assertEqual(self.call('dispatch',t)[0],0)
        self.assertEqual(self.call('dispatch',t)[0],2)
        self.assertEqual(self.call('dispatch',self.task(objective='changed'),'--retry')[0],2)
    def test_dependency_and_path_validation(self):
        self.qualify('claude')
        self.assertEqual(self.call('dispatch',self.task(dependencies=['T0']))[0],2)
        self.assertEqual(self.call('dispatch',self.task(inputs=['../escape']))[0],2)
        self.assertEqual(self.call('dispatch',self.task(guides=['../escape']))[0],2)
        self.assertEqual(self.call('dispatch',self.task(guides=['skills/research-engineering-mode/SKILL.md']))[0],2)
    def test_qualification_evidence_changed(self):
        self.qualify('claude')
        self.evidence.write_text('changed')
        self.assertEqual(self.call('dispatch',self.task())[1]['status'],'BLOCKED')
    def test_stale_input_rejects_acceptance(self):
        self.qualify('claude')
        self.assertEqual(self.call('dispatch',self.task())[0],0)
        (self.project/'excerpt.md').write_text('changed')
        self.assertEqual(self.call('accept','T1','--evidence','old check')[0],2)
    def test_stale_candidate_rejects_acceptance(self):
        self.qualify('claude')
        self.assertEqual(self.call('dispatch',self.task())[0],0)
        (self.project/'.compio/runs/T1/a001/result.json').write_text('changed')
        self.assertEqual(self.call('accept','T1','--evidence','old check')[0],2)
    def test_candidate_write_isolated(self):
        rc,r=self.call('qualify','claude','--access','candidate-write','--evidence',str(self.evidence),'--confirm')
        self.assertEqual(rc,0,r)
        workspace=self.root/'worktree'; workspace.mkdir(); (workspace/'excerpt.md').write_text('original evidence')
        rc,r=self.call('dispatch',self.task(role='code-worker',workspace=str(workspace),access='candidate-write',write_paths=['excerpt.md'],objective='MUTATE_FIXTURE',providers=['claude']))
        self.assertEqual(rc,0,r)
        self.assertEqual((self.project/'excerpt.md').read_text(),'original evidence')
        self.assertEqual((workspace/'excerpt.md').read_text(),'unexpected')
        (workspace/'excerpt.md').write_text('changed after run')
        self.assertEqual(self.call('accept','T1','--evidence','old check')[0],2)
    def test_execution_in_shared_project_with_long_budget(self):
        for provider in bridge.PROVIDERS:
            self.assertEqual(self.call('qualify',provider,'--access','candidate-write','--evidence',str(self.evidence),'--confirm')[0],0)
            target=f'{provider}-result.txt'
            path=self.task(tid=provider,providers=[provider],role='experiment-worker',access='candidate-write',write_paths=[target],objective='LOCAL_COMPUTE_FIXTURE',timeout_s=14400)
            rc,r=self.call('dispatch',path)
            self.assertEqual(rc,0,r)
            self.assertEqual((self.project/target).read_text(),'6')
            self.assertEqual(self.call('accept',provider,'--evidence','deterministic result equals 6')[0],0)
        self.assertEqual((self.project/'excerpt.md').read_text(),'original evidence')
    def test_independent_writes_share_workspace_but_conflicts_block(self):
        self.assertEqual(self.call('qualify','claude','--access','candidate-write','--evidence',str(self.evidence),'--confirm')[0],0)
        first=self.task('first',['claude'],role='code-worker',access='candidate-write',write_paths=['first.txt'],objective='SLOW_FIXTURE LOCAL_COMPUTE_FIXTURE')
        second=self.task('second',['claude'],role='code-worker',access='candidate-write',write_paths=['second.txt'],objective='LOCAL_COMPUTE_FIXTURE')
        conflict=self.task('conflict',['claude'],role='code-worker',access='candidate-write',write_paths=['first.txt'],objective='LOCAL_COMPUTE_FIXTURE')
        p=subprocess.Popen(self.cmd('dispatch',first),env=self.env,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            for _ in range(80):
                if self.call('status')[1]['running_by_provider']['claude']==1:break
                time.sleep(.03)
            else:self.fail('running state not observed')
            self.assertEqual(self.call('dispatch',conflict)[1]['providers'][0]['reason'],'WORKSPACE_BUSY')
            self.assertEqual(self.call('dispatch',second)[0],0)
            self.assertEqual((self.project/'second.txt').read_text(),'6')
            out,err=p.communicate(timeout=10)
            self.assertEqual(json.loads(out)['status'],'CANDIDATE',err)
        finally:
            if p.poll() is None:p.kill();p.communicate()
    def test_external_literature_uses_qualified_native_configuration(self):
        for provider in bridge.PROVIDERS:
            self.qualify(provider)
            task=self.task(tid=provider,providers=[provider],role='literature-worker',external=['web','mcp'])
            self.assertEqual(self.call('dispatch',task)[1]['status'],'BLOCKED')
            self.assertEqual(self.call('qualify',provider,'--access','read-only','--external','web','--external','mcp','--evidence',str(self.evidence),'--confirm')[0],0)
            self.assertEqual(self.call('dispatch',task,'--retry')[0],0)
    def test_write_resume_on_another_provider_keeps_checkpoint(self):
        for provider in ('claude','codex'):
            self.assertEqual(self.call('qualify',provider,'--access','candidate-write','--evidence',str(self.evidence),'--confirm')[0],0)
        task=self.task(providers=['claude','codex'],role='experiment-worker',access='candidate-write',write_paths=['partial.txt'],objective='PARTIAL_QUOTA_FIXTURE',timeout_s=None)
        self.assertEqual(self.call('dispatch',task)[1]['reason'],'QUOTA_EXHAUSTED')
        self.assertEqual((self.project/'partial.txt').read_text(),'checkpoint')
        self.assertEqual(self.call('dispatch',task,'--retry','--provider','codex')[0],2)
        self.assertEqual(self.call('dispatch',task,'--retry','--provider','codex','--resume-evidence','Master verified checkpoint and stopped process')[0],0)
        self.assertEqual((self.project/'partial.txt').read_text(),'completed from checkpoint')
        self.assertEqual(len(self.call('status')[1]['tasks']['T1']['attempts']),2)
    def test_assistance_request_can_resume_without_worker_delegating(self):
        self.qualify('claude','codex')
        task=self.task(objective='ASSISTANCE_FIXTURE')
        self.assertEqual(self.call('dispatch',task)[0],0)
        self.assertEqual(self.call('dispatch',task,'--retry')[0],2)
        rc,r=self.call('dispatch',task,'--retry','--provider','codex','--resume-evidence','Master assigned independent check and reviewed its findings')
        self.assertEqual(rc,0,r)
        self.assertEqual(json.loads((self.project/r['result']).read_text())['response'],'continued after assistance')
    def test_model_effort_are_pinned_in_native_argv(self):
        task={'access':'read-only','models':{'claude':'claude-opus-5-5','codex':'gpt-6.2-sol','gemini':'gemini-4-hydrogen'},'efforts':{'claude':'high','codex':'xhigh','gemini':'low'}}
        for provider, model, effort_arg in [('claude','claude-opus-5-5','--effort'),('codex','gpt-6.2-sol','model_reasoning_effort="xhigh"'),('gemini','gemini-4-hydrogen-low',None)]:
            argv=bridge.command(provider,bridge.PROVIDERS[provider],task,self.project)
            self.assertEqual(argv[argv.index('--model')+1],model)
            if effort_arg: self.assertIn(effort_arg,argv)
        default=bridge.command('claude','claude',{'access':'read-only'},self.project)
        self.assertEqual(default[default.index('--model')+1],'claude-sonnet-5-5')
    def test_codex_registry_path_is_inline_table_not_dotted_override(self):
        state_root=str(self.project/'.compio')
        argv=bridge.command('codex','codex',{'access':'candidate-write','_state_root':state_root},self.project)
        self.assertIn(f'permissions.compio-worker.filesystem={{ {json.dumps(state_root)} = "deny" }}',argv)
        self.assertFalse(any(a.startswith('permissions.compio-worker.filesystem.') for a in argv))
    def test_gemini_permissions_use_recursive_directory_targets(self):
        state=self.project/'.compio'; state.mkdir(exist_ok=True)
        alias=self.root/'registry-alias'; alias.symlink_to(state,target_is_directory=True)
        task={'access':'candidate-write','_state_root':str(alias)}
        argv=bridge.command('gemini','agy',task,self.project)
        settings=json.loads(argv[argv.index('--settings')+1])
        guides=str(ROOT/'skills')
        self.assertEqual(argv.count('--add-dir'),2)
        self.assertIn(f'read_file({guides})',settings['permissions']['allow'])
        self.assertIn(f'write_file({guides})',settings['permissions']['deny'])
        for target in (str(alias),str(state.resolve())):
            self.assertIn(f'write_file({target})',settings['permissions']['deny'])
            self.assertIn(f'read_file({target})',settings['permissions']['deny'])
        self.assertNotIn(f'write_file({alias}/*)',settings['permissions']['deny'])
        self.assertIn(f'write_file({self.project.resolve()})',settings['permissions']['allow'])
        self.assertNotIn(f'read_file({self.project.resolve()})',settings['permissions']['allow'])
        readonly=bridge.command('gemini','agy',dict(task,access='read-only'),self.project)
        readonly_settings=json.loads(readonly[readonly.index('--settings')+1])
        self.assertIn(f'read_file({self.project.resolve()})',readonly_settings['permissions']['allow'])
        self.assertNotIn(f'write_file({self.project.resolve()})',readonly_settings['permissions']['allow'])
        self.assertIn('read_file',bridge.gemini_tools(task))
        self.assertIn('write_file',bridge.gemini_tools(task))
        self.assertNotIn('invoke_subagent',bridge.gemini_tools(task))
    def test_claude_metadata_exception_only_empty_bookkeeping_dir(self):
        child=self.project/'.claude'/'.cc-writes'; child.mkdir(parents=True)
        self.assertEqual(native_metadata_dirs('claude',self.project),{child,child.parent})
        self.assertEqual(native_metadata_dirs('codex',self.project),set())
        (child/'unexpected.txt').write_text('unexpected')
        self.assertEqual(native_metadata_dirs('claude',self.project),set())
    def test_gemini_rejected_inventory_preserves_usage_and_diagnostics(self):
        init={'event':'init','init':{'tools':['read_file','invoke_subagent'],'model':'gemini-4-hydrogen-medium'}}
        terminal={'event':'result','result':{'status':'SUCCESS','response':'observed result','usage':{'total_tokens':42}}}
        result=bridge.parse_result('gemini',0,'\n'.join(map(json.dumps,[init,terminal])),'')
        self.assertEqual(result['status'],'FAILED'); self.assertEqual(result['usage'],{'total_tokens':42})
        self.assertEqual(result['diagnostic_response'],'observed result')
        self.assertEqual(result['unexpected_tools'],['invoke_subagent'])
        step={'event':'step_update','step_update':{'tool_name':'invoke_subagent','step_type':'tool','state':'ACTIVE'}}
        result=bridge.parse_result('gemini',0,'\n'.join(map(json.dumps,[init,step,terminal])),'')
        self.assertEqual(result['reason'],'UNAUTHORIZED_DELEGATION_EVENT')
    def test_native_guard_denies_delegation_without_disabling_normal_execution(self):
        for name in ('invoke_subagent','start_subagent','define_subagent','manage_subagents','browser_subagent','run_workflow','send_message','schedule'):
            self.assertEqual(guard_decision({'toolCall':{'name':name}})['decision'],'deny')
        for name in ('read_file','write_file','edit_file','run_command','grep_search'):
            self.assertEqual(guard_decision({'toolCall':{'name':name}})['decision'],'allow')
        harmless={'toolCall':{'name':'run_command','args':{'CommandLine':'printf COMPIO_HOOK_PROBE'}}}
        self.assertEqual(guard_decision(harmless)['decision'],'allow')
        self.assertEqual(guard_decision(harmless,probe=True)['reason'],'COMPIO_HOOK_PROBE_DENIED')
        self.assertEqual(guard_decision({})['decision'],'deny')
    def test_gemini_broad_inventory_requires_complete_observed_guard_trace(self):
        init={'event':'init','init':{'tools':['read_file','run_command','invoke_subagent'],'model':'gemini-4-hydrogen-medium'}}
        terminal={'event':'result','result':{'status':'SUCCESS','response':'computed','usage':{'total_tokens':42}}}
        def step(idx,name,state,error=None):
            info={'name':name}
            if error: info['error']={'message':error}
            return {'event':'step_update','step_update':{'step_index':idx,'tool_name':name,'step_type':'tool','state':state,'tool_info':info}}
        calls=[step(2,'run_command','ACTIVE'),step(2,'run_command','DONE'),step(5,'run_command','ACTIVE'),step(5,'run_command','ERROR','tool call denied by pre-tool hook: COMPIO_HOOK_PROBE_DENIED')]
        audit=[{'tool':'run_command','decision':'allow','reason':None},{'tool':'run_command','decision':'deny','reason':'COMPIO_HOOK_PROBE_DENIED'}]
        def parse(events,records=None,qualified=False):
            return bridge.parse_result('gemini',0,'\n'.join(map(json.dumps,[init,*events,terminal])),'',task={'access':'candidate-write','_guard_qualified':qualified},guard_records=records)
        result=parse(calls,audit)
        self.assertEqual(result['status'],'CANDIDATE',result)
        self.assertTrue(result['guard_audit_verified']); self.assertEqual(result['observed_tool_calls'],2)
        self.assertEqual(result['unexpected_tools'],['invoke_subagent'])
        for records in (None,audit[:-1],list(reversed(audit))+audit[:1],[audit[0],dict(audit[1],reason='OTHER')]):
            self.assertEqual(parse(calls,records)['status'],'FAILED')
        self.assertEqual(parse(calls[:-1],audit)['reason'],'UNCONFIRMED_TOOL_TRACE')
        self.assertEqual(parse([step(2,'invoke_subagent','DONE')],[{'tool':'invoke_subagent','decision':'allow'}])['reason'],'UNAUTHORIZED_DELEGATION_EVENT')
        self.assertEqual(parse([step(2,'search_web','DONE')],[{'tool':'search_web','decision':'allow'}])['reason'],'UNAUTHORIZED_TOOL_EVENT')
        self.assertEqual(parse([])['status'],'FAILED')
        self.assertEqual(parse([],qualified=True)['status'],'CANDIDATE')
        self.assertEqual(parse([],audit,qualified=True)['status'],'FAILED')
        self.assertEqual(parse(calls,qualified=True)['status'],'FAILED')
    def test_excluded_or_invalid_selection_blocked(self):
        for provider,model in [('claude','claude-fable-5-2'),('codex','gpt-6.3-astra'),('gemini','gemini-pro-orchestrator')]:
            rc,r=self.call('dispatch',self.task(providers=[provider],models={provider:model}))
            self.assertEqual(rc,2,r); self.assertIn('not in subscription policy',r['reason'])
        rc,r=self.call('dispatch',self.task(providers=['gemini'],models={'gemini':'gemini-4-carbon'},efforts={'gemini':'xhigh'}))
        self.assertEqual(rc,2,r); self.assertIn('not in policy',r['reason'])
        self.assertEqual(self.call('status')[1]['tasks'],{})
    def test_model_qualification_coexists_and_unqualified_model_is_blocked(self):
        self.qualify('claude')
        rc,r=self.call('qualify','claude','--model','claude-haiku-5-5','--access','read-only','--evidence',str(self.evidence),'--confirm')
        self.assertEqual(rc,0,r)
        for model in ('claude-sonnet-5-5','claude-haiku-5-5'):
            rc,r=self.call('dispatch',self.task(tid=model,providers=['claude'],models={'claude':model}))
            self.assertEqual(rc,0,r); self.assertEqual(r['model_requested'],model)
        rc,r=self.call('dispatch',self.task(providers=['claude'],models={'claude':'claude-opus-5-5'}))
        self.assertEqual(rc,2,r); self.assertEqual(r['status'],'BLOCKED')
    def test_model_switch_preserves_task_and_records_attempt_effort(self):
        self.qualify('claude')
        self.assertEqual(self.call('qualify','claude','--model','claude-haiku-5-5','--access','read-only','--evidence',str(self.evidence),'--confirm')[0],0)
        path=self.task(providers=['claude'],objective='ASSISTANCE_FIXTURE')
        self.assertEqual(self.call('dispatch',path)[0],0)
        rc,r=self.call('dispatch',path,'--retry','--provider','claude','--model','claude-haiku-5-5','--effort','medium','--resume-evidence','Master reviewed assistance and approved continuation')
        self.assertEqual(rc,0,r)
        attempts=self.call('status')[1]['tasks']['T1']['attempts']
        self.assertEqual([(a['model_requested'],a['effort_requested']) for a in attempts],[('claude-sonnet-5-5','medium'),('claude-haiku-5-5','medium')])
    def test_native_discovery_without_inline_input(self):
        self.qualify('claude','codex','gemini')
        (self.project/'nested').mkdir(); marker='DISCOVERED_SECRET_MARKER'
        (self.project/'nested/large.bin').write_bytes(b'\xff'*700000+marker.encode())
        for provider in ('claude','codex','gemini'):
            rc,r=self.call('dispatch',self.task(tid=provider,providers=[provider],objective='DISCOVERY_FIXTURE',inputs=['nested']))
            self.assertEqual(rc,0,r)
            record=json.loads((self.project/r['result']).read_text())
            self.assertEqual(record['response'],marker)
            self.assertEqual(record['output_fingerprints'],{})
            self.assertFalse((self.project/r['result']).parent.joinpath('workspace').exists())
    def test_soft_denial_and_missing_terminal(self):
        terminal=json.dumps({'event':'result','result':{'status':'SUCCESS','response':'candidate'}})
        init=json.dumps({'event':'init','init':{'tools':['view_file']}})
        result=bridge.parse_result('gemini',0,init+'\n'+terminal,'Tool permission denied')
        self.assertEqual(result['status'],'CANDIDATE')
        self.assertTrue(result['permission_notice'])
        self.assertEqual(bridge.parse_result('gemini',0,terminal,'')['reason'],'UNCONFIRMED_OR_UNEXPECTED_TOOLSET')
        self.assertEqual(bridge.parse_result('gemini',0,json.dumps({'event':'init','init':{'tools':['invoke_subagent']}})+'\n'+terminal,'')['reason'],'UNCONFIRMED_OR_UNEXPECTED_TOOLSET')
        self.assertEqual(bridge.parse_result('codex',0,'','')['status'],'FAILED')
        claude=json.dumps({'type':'result','subtype':'success','is_error':False,'result':'candidate','subagent_stats':{'spawned':1}})
        self.assertEqual(bridge.parse_result('claude',0,claude,'')['reason'],'UNAUTHORIZED_DELEGATION_EVENT')

if __name__=='__main__': unittest.main()
