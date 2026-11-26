import contextlib, hashlib, importlib.util, io, json, os, subprocess, tempfile
from pathlib import Path
import sys
import types
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
spec=importlib.util.spec_from_file_location('updater', str(Path(__file__).resolve().parents[1] / 'auto_update_skills.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
with tempfile.TemporaryDirectory() as td:
 root=Path(td);source=root/'source';source.mkdir()
 def cmd(*args): return subprocess.check_output(['git',*args],cwd=source,stderr=subprocess.DEVNULL,text=True).strip()
 cmd('init','-q');cmd('config','user.name','Test');cmd('config','user.email','test@example.invalid')
 (source/'skills/example').mkdir(parents=True)
 p=source/'skills/example/SKILL.md';p.write_text('---\nname: example\ndescription: test\n---\n\nFirst line\nLast line\n')
 cmd('add','.');cmd('commit','-qm','base');base=cmd('rev-parse','HEAD')
 (source/'skills/example/extra.txt').write_text('added upstream\n');p.write_text('---\nname: example\ndescription: test\n---\n\nFirst line\nLast line\nNew line\n')
 cmd('add','.');cmd('commit','-qm','latest');head=cmd('rev-parse','HEAD')
 m.ROOT=root;m.INVENTORY=root/'skills.json';m.SKILLS=root/'local';m.SKILLS.mkdir();m.STATE_DIR=root/'state';m.STATE_DIR.mkdir();m.STATE=m.STATE_DIR/'update-state.json';m.REPORT=m.STATE_DIR/'report.md';m.BACKUPS=root/'backups'
 local=m.SKILLS/'example';local.mkdir();(local/'SKILL.md').write_text('---\nname: example\ndescription: test\n---\n\nLocal guidance\nFirst line\nLast line\n')
 inventory={'version':1,'skills':[{'name':'example','repository':'https://github.com/example/repo','path':'skills/example','installed_revision':base}]}
 m.INVENTORY.write_text(json.dumps(inventory));m.STATE.write_text(json.dumps({'inventory_hash':hashlib.sha256(m.INVENTORY.read_bytes()).hexdigest(),'fingerprints':{'example':m.snapshot(local)}}))
 real_git=m.git
 def fake_git(args,cwd=None,data=None):
  if args[0]=='clone':
   args=list(args);args[-2]=str(source)
  elif args[0]=='ls-remote':
   args=list(args);args[1]=str(source)
  return real_git(args,cwd,data)
 m.git=fake_git;m.notify=lambda:None
 m.sync_skill_inventory=types.SimpleNamespace(preflight=lambda root:'test-head', publish=lambda root, head:None)
 m.subprocess=types.SimpleNamespace(**vars(subprocess))
 real_run=m.subprocess.run
 def fake_run(args, *a, **kw):
  if len(args)>1 and str(args[1]).endswith('check_environment.py'):
   return subprocess.CompletedProcess(args, 0, '', '')
  return real_run(args, *a, **kw)
 m.subprocess.run=fake_run
 with contextlib.redirect_stdout(io.StringIO()): result=m.run(force=True)
 assert result==0,(result,m.REPORT.read_text())
 assert 'Local guidance' in (local/'SKILL.md').read_text() and 'New line' in (local/'SKILL.md').read_text()
 assert (local/'extra.txt').read_text()=='added upstream\n'
 assert json.loads(m.INVENTORY.read_text())['skills'][0]['installed_revision']==head
 assert len(list((m.BACKUPS/'example').iterdir()))==1
 (local/'SKILL.md').write_text((local/'SKILL.md').read_text()+'user edit\n')
 with contextlib.redirect_stdout(io.StringIO()): result=m.run(force=True)
 assert result==1 and 'local files changed' in m.REPORT.read_text()
 assert 'user edit' in (local/'SKILL.md').read_text()
 print('PASS: successful three-way update, local guidance preserved, backup, local-edit refusal')
 state=json.loads(m.STATE.read_text());state['fingerprints']['example']=m.snapshot(local);m.STATE.write_text(json.dumps(state))
 (source/'skills/example/extra2.txt').write_text('new\n');cmd('add','.');cmd('commit','-qm','next')
 before=(local/'SKILL.md').read_bytes();real_save=m.save_json
 def fail_inventory(path,data):
  if path==m.INVENTORY: raise OSError('simulated disk failure')
  return real_save(path,data)
 m.save_json=fail_inventory
 with contextlib.redirect_stdout(io.StringIO()): result=m.run(force=True)
 assert result==1 and (local/'SKILL.md').read_bytes()==before and not (local/'extra2.txt').exists()
 assert json.loads(m.INVENTORY.read_text())['skills'][0]['installed_revision']==head
 print('PASS: update failure restores prior skill and revision')
with tempfile.TemporaryDirectory() as td:
 root=Path(td)
 for n in ('base','local','latest'): (root/n).mkdir()
 (root/'base/a').write_text('a\nold\nz\n')
 (root/'local/a').write_text('a\nlocal\nz\n')
 (root/'latest/a').write_text('a\nupstream\nz\n')
 try:m.merge_skill(root/'base',root/'local',root/'latest',root/'merged')
 except ValueError as e:assert 'merge conflict' in str(e)
 else:raise AssertionError('conflict not detected')
 assert (root/'local/a').read_text()=='a\nlocal\nz\n'
 print('PASS: conflicting changes are rejected without altering local file')
with tempfile.TemporaryDirectory() as td:
 root=Path(td);source=root/'source';source.mkdir()
 def cmd(*args): return subprocess.check_output(['git',*args],cwd=source,stderr=subprocess.DEVNULL,text=True).strip()
 cmd('init','-q');cmd('config','user.name','Test');cmd('config','user.email','test@example.invalid')
 for s in ('example','broken'):
  (source/'skills'/s).mkdir(parents=True)
  (source/'skills'/s/'SKILL.md').write_text(f'---\nname: {s}\ndescription: test\n---\n\nv1\n')
 cmd('add','.');cmd('commit','-qm','base');base=cmd('rev-parse','HEAD')
 for s in ('example','broken'):
  (source/'skills'/s/'SKILL.md').write_text(f'---\nname: {s}\ndescription: test\n---\n\nv2\n')
 cmd('add','.');cmd('commit','-qm','latest');head=cmd('rev-parse','HEAD')
 m.ROOT=root;m.INVENTORY=root/'skills.json';m.SKILLS=root/'local';m.SKILLS.mkdir();m.STATE_DIR=root/'state';m.STATE_DIR.mkdir();m.STATE=m.STATE_DIR/'update-state.json';m.REPORT=m.STATE_DIR/'report.md';m.BACKUPS=root/'backups'
 ex_local=m.SKILLS/'example';ex_local.mkdir();(ex_local/'SKILL.md').write_text('---\nname: example\ndescription: test\n---\n\nv1\n')
 br_local=m.SKILLS/'broken';br_local.mkdir();(br_local/'SKILL.md').write_text('---\nname: broken\ndescription: test\n---\n\nlocal unrecorded edit\n')
 inventory={'version':1,'skills':[
  {'name':'example','repository':'https://github.com/example/repo','path':'skills/example','installed_revision':base},
  {'name':'broken','repository':'https://github.com/example/repo','path':'skills/broken','installed_revision':base},
 ]}
 m.INVENTORY.write_text(json.dumps(inventory))
 m.STATE.write_text(json.dumps({'inventory_hash':hashlib.sha256(m.INVENTORY.read_bytes()).hexdigest(),'fingerprints':{'example':m.snapshot(ex_local),'broken':'mismatch'}}))
 def fake_git2(args,cwd=None,data=None):
  if args[0]=='clone':
   args=list(args);args[-2]=str(source)
  elif args[0]=='ls-remote':
   args=list(args);args[1]=str(source)
  return real_git(args,cwd,data)
 published=[]
 m.git=fake_git2;m.notify=lambda:None;m.save_json=real_save
 m.sync_skill_inventory=types.SimpleNamespace(preflight=lambda root:'test-head', publish=lambda root, h:published.append((root,h)))
 m.subprocess=types.SimpleNamespace(**vars(subprocess))
 m.subprocess.run=fake_run
 with contextlib.redirect_stdout(io.StringIO()): result=m.run(force=True)
 assert result==1,(result,m.REPORT.read_text())
 assert len(published)==1
 assert json.loads(m.INVENTORY.read_text())['skills'][0]['installed_revision']==head
 assert json.loads(m.INVENTORY.read_text())['skills'][1]['installed_revision']==base
 report_text=m.REPORT.read_text()
 assert 'Not updated: local files changed since trusted baseline' in report_text
 assert 'for succeeded skills' in report_text
 print('PASS: partial update still publishes succeeded skills.json revisions')
 preflight_calls=[]
 def failing_preflight(root):
  preflight_calls.append(root)
  raise RuntimeError('repository has existing changes')
 m.sync_skill_inventory=types.SimpleNamespace(preflight=failing_preflight, publish=lambda root, h:None)
 try:
  m.run(force=True)
 except RuntimeError as e:
  assert 'existing changes' in str(e)
 else:
  raise AssertionError('expected preflight RuntimeError')
 assert len(preflight_calls)==1
 assert 'last_attempt' in json.loads(m.STATE.read_text())
 with contextlib.redirect_stdout(io.StringIO()): retry_result=m.run(force=False)
 assert retry_result==0
 assert len(preflight_calls)==1
 print('PASS: preflight failure records last_attempt and respects retry backoff')
with tempfile.TemporaryDirectory() as td:
 root=Path(td);source=root/'source';source.mkdir()
 def cmd(*args): return subprocess.check_output(['git',*args],cwd=source,stderr=subprocess.DEVNULL,text=True).strip()
 cmd('init','-q');cmd('config','user.name','Test');cmd('config','user.email','test@example.invalid')
 (source/'skills/watched').mkdir(parents=True)
 (source/'skills/watched/SKILL.md').write_text('---\nname: watched\ndescription: test\n---\n\nv1\n')
 cmd('add','.');cmd('commit','-qm','base');base=cmd('rev-parse','HEAD')
 m.ROOT=root;m.INVENTORY=root/'skills.json';m.SKILLS=root/'local';m.SKILLS.mkdir();m.STATE_DIR=root/'state';m.STATE_DIR.mkdir();m.STATE=m.STATE_DIR/'update-state.json';m.REPORT=m.STATE_DIR/'report.md';m.BACKUPS=root/'backups'
 w_local=m.SKILLS/'watched';w_local.mkdir();(w_local/'SKILL.md').write_text('---\nname: watched\ndescription: test\n---\n\nv1\n')
 inventory={'version':1,'skills':[{'name':'watched','repository':'https://github.com/example/repo','path':'skills/watched','installed_revision':base,'update_policy':'notify'}]}
 m.INVENTORY.write_text(json.dumps(inventory))
 m.STATE.write_text(json.dumps({'inventory_hash':hashlib.sha256(m.INVENTORY.read_bytes()).hexdigest(),'fingerprints':{'watched':m.snapshot(w_local)}}))
 clone_calls=[];notifies=[];published=[]
 def fake_git3(args,cwd=None,data=None):
  if args[0]=='clone':
   clone_calls.append(args);args=list(args);args[-2]=str(source)
  elif args[0]=='ls-remote':
   args=list(args);args[1]=str(source)
  return real_git(args,cwd,data)
 m.git=fake_git3;m.notify=lambda:notifies.append(1);m.save_json=real_save
 m.sync_skill_inventory=types.SimpleNamespace(preflight=lambda root:'test-head', publish=lambda root, h:published.append((root,h)))
 m.subprocess=types.SimpleNamespace(**vars(subprocess));m.subprocess.run=fake_run
 with contextlib.redirect_stdout(io.StringIO()): res0=m.run(force=True)
 assert res0==0 and len(clone_calls)==0 and 'Up to date' in m.REPORT.read_text()
 print('PASS: ls-remote precheck skips clone when up to date')
 (source/'skills/watched/SKILL.md').write_text('---\nname: watched\ndescription: test\n---\n\nv2\n')
 (source/'skills/watched/run.py').write_text('print(1)\n')
 cmd('add','.');cmd('commit','-qm','upstream update');head=cmd('rev-parse','HEAD')
 with contextlib.redirect_stdout(io.StringIO()): res1=m.run(force=True)
 report1=m.REPORT.read_text()
 assert res1==0 and len(published)==0 and len(notifies)==1
 assert json.loads(m.INVENTORY.read_text())['skills'][0]['installed_revision']==base
 assert not (w_local/'run.py').exists()
 assert 'notify only' in report1 and '## Change details' in report1 and 'A run.py' in report1 and ('/compare/'+base[:8]+'...'+head[:8]) in report1
 print('PASS: notify policy reports diff summary without modifying local files')
 with contextlib.redirect_stdout(io.StringIO()): res2=m.run(force=True, apply_notify=True)
 report2=m.REPORT.read_text()
 assert res2==0 and len(published)==1 and (w_local/'run.py').exists()
 assert json.loads(m.INVENTORY.read_text())['skills'][0]['installed_revision']==head
 assert '## Change details' in report2 and 'updated:' in report2
 print('PASS: apply_notify applies reviewed notify skill update')
with tempfile.TemporaryDirectory() as td:
 root=Path(td)
 m.ROOT=root;m.INVENTORY=root/'skills.json';m.SKILLS=root/'local';m.SKILLS.mkdir();m.STATE_DIR=root/'state';m.STATE_DIR.mkdir();m.STATE=m.STATE_DIR/'update-state.json';m.REPORT=m.STATE_DIR/'report.md';m.BACKUPS=root/'backups'
 loc=m.SKILLS/'my-local';loc.mkdir();(loc/'SKILL.md').write_text('---\nname: my-local\ndescription: local skill\n---\n\nbody\n')
 inventory={'version':1,'skills':[{'name':'my-local','repository':None,'path':None,'installed_revision':None,'update_policy':'local'}]}
 m.INVENTORY.write_text(json.dumps(inventory))
 m.STATE.write_text(json.dumps({'inventory_hash':hashlib.sha256(m.INVENTORY.read_bytes()).hexdigest(),'fingerprints':{}}))
 git_calls=[]
 def no_git(args,cwd=None,data=None):
  git_calls.append(args)
  raise AssertionError('unexpected git call for local skill')
 m.git=no_git;m.notify=lambda:None;m.save_json=real_save
 m.sync_skill_inventory=types.SimpleNamespace(preflight=lambda root:'test-head', publish=lambda root, h:None)
 with contextlib.redirect_stdout(io.StringIO()): res=m.run(force=True)
 assert res==0 and len(git_calls)==0
 assert '| my-local | Local skill (managed locally) |' in m.REPORT.read_text()
 print('PASS: local skill is validated locally without upstream git calls')
