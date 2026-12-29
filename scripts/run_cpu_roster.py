"""Run the complete deterministic CPU matrix in independent process shards."""
import argparse
import hashlib
import json
import re
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, default=ROOT/'build/roster-current-release/cpu-roster-test.exe')
    parser.add_argument('--data', type=Path, default=ROOT/'runtime/data02')
    parser.add_argument('--jobs', type=int, default=6)
    parser.add_argument('--log', type=Path, required=True)
    parser.add_argument('--telemetry', type=Path, help='Write per-frame gameplay and input CSVs for each case')
    args = parser.parse_args()
    assert 1 <= args.jobs <= 216
    args.exe=args.exe.resolve();args.data=args.data.resolve();args.log=args.log.resolve()
    args.log.parent.mkdir(parents=True,exist_ok=True)
    if args.telemetry:
        args.telemetry=args.telemetry.resolve()
        args.telemetry.mkdir(parents=True,exist_ok=True)
    manifest=dict(cpu_roster_sha256=sha(args.exe),jobs=args.jobs,source_sha256={
        name:sha(ROOT/name) for name in ('src/original_ai.cpp','src/original_ai_patches.hpp',
                                       'src/main_menu.cpp','tests/cpu_roster_test.cpp')})
    args.log.with_suffix('.manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    processes=[];files=[];paths=[]
    try:
        for shard in range(args.jobs):
            path=args.log.with_name(f'{args.log.stem}-shard-{shard}.log')
            paths.append(path);files.append(path.open('w',encoding='utf-8'))
            command=[str(args.exe),str(args.data),'--full','--shard',str(shard),str(args.jobs)]
            if args.telemetry:command.extend(['--telemetry',str(args.telemetry)])
            processes.append(subprocess.Popen(command,
                                               cwd=ROOT,stdout=files[-1],stderr=subprocess.STDOUT))
        while any(process.poll() is None for process in processes):
            completed=sum(path.read_text(encoding='utf-8').count('CPU_CASE ') for path in paths)
            print(f'CPU_PROGRESS {completed}/216',flush=True)
            time.sleep(10)
    finally:
        for process in processes:
            if process.poll() is None:process.terminate()
        for process in processes:process.wait()
        for file in files:file.close()
    assert sha(args.exe)==manifest['cpu_roster_sha256'],'Executable changed during matrix run'
    rows=[];interfaces=0;reported_cases=0;reported_failed=0;manifest['shards']=[]
    for path,process in zip(paths,processes):
        text=path.read_text(encoding='utf-8')
        interfaces+=int('CPU_INTERFACE passed' in text)
        summary=re.search(r'^CPU_SUMMARY (\d+) (\d+)$',text,re.M)
        assert summary, f'Shard did not complete: {path}'
        reported_cases+=int(summary[1]);reported_failed+=int(summary[2])
        assert (process.returncode==0)==(int(summary[2])==0), f'Inconsistent shard status: {path}'
        manifest['shards'].append(dict(log=str(path.relative_to(ROOT)),sha256=sha(path),
                                       exit_code=process.returncode,cases=int(summary[1]),failed=int(summary[2])))
        rows.extend(line for line in text.splitlines() if line.startswith('CPU_CASE '))
    keys=[tuple(line.split()[1:4]) for line in rows]
    assert interfaces==args.jobs and len(rows)==reported_cases==216 and len(set(keys))==216
    assert sum(' FAIL ' in row for row in rows)==reported_failed
    rows.sort(key=lambda line:(int(line.split()[2]),line.split()[1],int(line.split()[3])))
    args.log.write_text('CPU_INTERFACE passed\n'+'\n'.join(rows)+f'\nCPU_SUMMARY 216 {reported_failed}\n',encoding='utf-8')
    args.log.with_suffix('.manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(f'CPU_SUMMARY 216 {reported_failed}',flush=True)
    return int(reported_failed!=0)


if __name__=='__main__':
    raise SystemExit(main())
