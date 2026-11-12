import contextlib, hashlib, importlib.util, io, json, os, subprocess, tempfile
from pathlib import Path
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
  return real_git(args,cwd,data)
 m.git=fake_git;m.notify=lambda:None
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
 root=Path(td); m.HOME=root
 cli=root/'.local/bin/openspec';cli.parent.mkdir(parents=True)
 cli.write_text('#!/bin/sh\nprintf "1.14.2\\n"\n');cli.chmod(0o755)
 m.git=lambda args,cwd=None,data=None: json.dumps({'version':'1.14.2'}).encode()
 m.verify_openspec_version(root,'HEAD')
 m.git=lambda args,cwd=None,data=None: json.dumps({'version':'2.0.0'}).encode()
 try: m.verify_openspec_version(root,'HEAD')
 except m.OpenSpecVersionMismatch: pass
 else: raise AssertionError('OpenSpec CLI mismatch was accepted')
 print('PASS: OpenSpec skills are held when CLI and upstream versions differ')
