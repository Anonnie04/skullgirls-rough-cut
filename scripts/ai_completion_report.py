"""Validate completed CPU acceptance receipts and pin their exact binaries.

This records host soak coverage, not full-match equivalence to retail.
"""
import argparse
import hashlib
import json
import re
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = ('filia cerebella peacock parasoul msfortune painwheel valentine double '
         'squigly bigband fukua eliza beowulf robofortune annie umbrella blackdahlia marie').split()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--matches', type=Path, required=True)
    parser.add_argument('--ctest', type=Path, required=True)
    parser.add_argument('--story-starts', type=Path, required=True)
    parser.add_argument('--build', type=Path, default=ROOT / 'build/roster-current-release')
    args = parser.parse_args()
    manifest_path = args.matches.with_suffix('.manifest.json')
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    assert manifest['cpu_roster_sha256'] == digest(args.build / 'cpu-roster-test.exe'), 'Match executable changed since the recorded run'
    for shard in manifest.get('shards',[]):
        assert digest(ROOT/shard['log'])==shard['sha256'] and shard['exit_code']==0 and shard['failed']==0
    text = args.matches.read_text(encoding='utf-8')
    assert 'CPU_INTERFACE passed' in text
    assert re.search(r'^CPU_SUMMARY 216 0$', text, re.M), 'Incomplete or failing CPU matrix'
    rows = []
    keys = set()
    for line in text.splitlines():
        if not line.startswith('CPU_CASE '):
            continue
        fields = line.split()
        assert len(fields) == 14 and fields[4] == 'PASS', line
        _, name, difficulty, orientation, _, ticks, outcome, *counts = fields
        key = (name, int(difficulty), int(orientation))
        assert key not in keys, key
        keys.add(key)
        attacks0, attacks1, hits0, hits1, handoffs0, handoffs1, rollback = map(int, counts)
        assert outcome in ('knockout', 'timeout') and int(ticks) <= 24000, line
        assert rollback == 90, line
        assert int(difficulty) == 0 or (attacks0 > 0 and attacks1 > 0), line
        rows.append(dict(character=name, difficulty=int(difficulty), reversed=bool(int(orientation)),
                         ticks=int(ticks), outcome=outcome, attack_input_ticks=[attacks0, attacks1],
                         final_point_hit_counters=[hits0, hits1], slot_transition_observations=[handoffs0, handoffs1],
                         rollback_ticks=rollback))
    assert keys == {(name, level, orientation) for name in NAMES for level in range(6) for orientation in range(2)}
    ctest = args.ctest.read_text(encoding='utf-8')
    accepted = re.search(r'100% tests passed, 0 tests failed out of (\d+)', ctest)
    assert accepted and int(accepted[1]) == 164, 'Full CTest receipt missing or failing'
    out = ROOT / 'build/ai-completion'
    native_path = out / 'original-api-contract.json'
    native = json.loads(native_path.read_text(encoding='utf-8'))
    assert native['failed'] == 0 and native['passed'] == 224
    assert native['script_sha256'] == digest(ROOT / 'scripts/original_ai_contract.py')
    script_tests = (args.build / 'Testing/Temporary/LastTest.log').read_text(encoding='utf-8', errors='replace')
    patch_count = re.search(r'Original script patch families: (\d+)', script_tests)
    assert patch_count and int(patch_count[1]) >= 25, 'Asset-backed patch guards were not run'
    story = json.loads(args.story_starts.read_text(encoding='utf-8'))
    assert story['cases']==5 and story['mismatch_count']==0 and story['executable_sha256']==native['original_sha256']
    pin = out / 'accepted-build'
    pin.mkdir(parents=True, exist_ok=True)
    binaries = {}
    for name in ('cpu-roster-test.exe', 'original-ai-test.exe', 'story_roster-moves-test.exe', 'filia-trace.exe', 'skullgirls-main-menu.exe'):
        source = args.build / name
        target = pin / name
        shutil.copy2(source, target)
        binaries[name] = dict(sha256=digest(target), path=str(target.relative_to(ROOT)))
    sources = ('src/original_ai.cpp', 'src/original_ai.hpp', 'src/original_ai_patches.hpp',
               'src/original_ai_fields.inc', 'src/main_menu.cpp', 'tests/original_ai_test.cpp',
               'tests/cpu_roster_test.cpp', 'tests/cpu_moves_test.cpp', 'tests/story_roster_moves_test.cpp', 'CMakeLists.txt',
               'scripts/original_ai_contract.py', 'scripts/compare-encounter-starts.py', 'scripts/run_cpu_roster.py', 'scripts/ai_completion_report.py')
    report = dict(scope=__doc__, original_sha256=native['original_sha256'], binaries=binaries,
                  original_script_archive_sha256=digest(ROOT/'runtime/data02/core.gfs'),
                  story_startup_reference=story,
                  sources={name: digest(ROOT/name) for name in sources},
                  counts=dict(characters=18, difficulties=6, orientations=2, matches=len(rows),
                              match_failures=0, ctests=int(accepted[1]), native_api_cases=native['passed'],
                              script_patch_families=int(patch_count[1]),
                              gameplay_ticks=sum(row['ticks'] for row in rows),
                              rollback_replay_ticks=sum(row['rollback_ticks'] for row in rows),
                              outcomes=dict(Counter(row['outcome'] for row in rows))),
                  accounting=dict(new_engine_apis_in_bot_pass=['getNextInput', 'ZInput.button', 'ZInput.direction'],
                                  new_engine_apis_this_resumption=0,
                                  script_patch_families_before_resumption=25,
                                  script_patch_families_added_this_resumption=int(patch_count[1])-25,
                                  existing_test_fixtures_corrected=['Story startup resource assertions run before the retained 60 CPU ticks'],
                                  existing_engine_apis_repaired_and_native_verified=[
                                      'getHitInfo', 'getLastAttacker', 'getChildren', 'random'],
                                  new_move_destination_implementations=0,
                                  decision_modules_reused_and_verified=18),
                  receipts={str(path.relative_to(ROOT) if path.is_absolute() else path): digest(path)
                            for path in (args.matches, manifest_path, args.ctest, native_path, args.story_starts)}, matches=rows,
                  limits=['Finite deterministic host fights, not exhaustive gameplay coverage',
                          'Slot-transition counters are diagnostic and can include transitions observed around the rollback probe',
                          'Local script repairs intentionally differ from faulty original Lua',
                          'No full-match retail input/physics parity claim',
                          'BossMarie combat and cross-platform release acceptance remain separate'])
    checkpoint = ROOT / 'docs/checkpoints/ai-completion.json'
    checkpoint.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report['counts'], indent=2))
    print(checkpoint)


if __name__ == '__main__':
    main()
