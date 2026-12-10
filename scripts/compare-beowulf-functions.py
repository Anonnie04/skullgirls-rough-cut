"""Probe original x86 capture/timer branches against the current Beowulf adapter.

This is a bounded parity audit, not full-function or full-match emulation.
Capture probes execute the native hit-count and damage-dispatch gates, stopping
before health scaling. Immediate-record probes execute the native dispatch tail
with capture/link callbacks logged rather than executed. Timer arithmetic runs
without hooks. Every native address is pinned to the executable SHA-256.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

SHA256 = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--module-dir", type=Path, action="append", default=[])
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--require-match",action="store_true")
    args = parser.parse_args()
    sys.path[:0] = [str(p.resolve()) for p in args.module_dir]
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_ESI, UC_X86_REG_EBP,
        UC_X86_REG_ESP, UC_X86_REG_EIP, UC_X86_REG_XMM4, UC_X86_REG_MXCSR)

    raw = args.exe.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA256:
        parser.error("Executable hash differs from the address-pinned original")
    pe = pefile.PE(data=raw)
    uc = Uc(UC_ARCH_X86, UC_MODE_32)
    uc.mem_map(pe.OPTIONAL_HEADER.ImageBase, (pe.OPTIONAL_HEADER.SizeOfImage+4095)&~4095)
    uc.mem_write(pe.OPTIONAL_HEADER.ImageBase, pe.get_memory_mapped_image())
    uc.mem_map(0x2000000, 0x40000)
    entity, victim, counter, stack, frame, definition = (0x2000000, 0x2001000,
        0x2002000, 0x203e000, 0x203d000, 0x2003000)

    def word(address, value):
        uc.mem_write(address, struct.pack("<I", value))

    def number(address, value):
        uc.mem_write(address, struct.pack("<f", value))

    def read(address):
        return struct.unpack("<I", uc.mem_read(address, 4))[0]

    def reset():
        uc.mem_write(entity, bytes(0x4000))
        word(entity+0x338, victim)
        word(victim+0x334, entity)
        word(victim+0x384, counter)
        word(entity+0x2ec, definition)
        uc.reg_write(UC_X86_REG_ESI, entity)
        uc.reg_write(UC_X86_REG_EBP, frame)
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.reg_write(UC_X86_REG_XMM4, 0)
        uc.reg_write(UC_X86_REG_MXCSR, 0x1f80)
        uc.mem_write(frame-0x300, bytes(0x300))

    observed = []
    stops = set()
    loop_calls=[0]

    def hook(machine, address, _size, _context):
        if address in stops:
            machine.emu_stop()
        elif address in (0x4a3420, 0x4978c0, 0x4985c0,0x499980):
            observed.append(hex(address))
            if address==0x499980:
                loop_calls[0]+=1;number(entity+0xe8,1)
            sp = machine.reg_read(UC_X86_REG_ESP)
            cleanup = {0x4a3420: 0, 0x4978c0: 4, 0x4985c0: 8,0x499980:4}[address]
            target = read(sp)
            machine.reg_write(UC_X86_REG_ESP, sp+4+cleanup)
            machine.reg_write(UC_X86_REG_EIP, target)

    uc.hook_add(UC_HOOK_CODE, hook)

    def execute(start, end):
        stops.add(end)
        try:
            uc.emu_start(start, end, count=10000)
        except Exception as exc:
            raise RuntimeError(f"Native block {start:x} failed at {uc.reg_read(UC_X86_REG_EIP):x}, esi={uc.reg_read(UC_X86_REG_ESI):x}") from exc
        finally:
            stops.discard(end)
        if uc.reg_read(UC_X86_REG_EIP) != end:
            raise RuntimeError(f"Native block stopped at {uc.reg_read(UC_X86_REG_EIP):x}, expected {end:x}")

    cases = [(hits, damage) for hits in (0, 1, 2, -1, 0.5)
             for damage in (0, 250, 250.75, 0.5, -250)]
    process = subprocess.run([str(args.runner.resolve()), "--capture"],
        input="".join(f"{h} {d}\n" for h,d in cases), text=True,
        capture_output=True, check=True, timeout=30)
    lines = process.stdout.splitlines()
    if len(lines) != len(cases):
        raise RuntimeError("Adapter capture result count differs")
    captures = []
    for (hits,damage), line in zip(cases,lines):
        reset();observed.clear()
        number(entity+0x1cc,hits);number(entity+0x1d0,damage)
        execute(0x497c2e,0x497c59)
        native_hits = read(victim+0x36c)
        if read(counter) != native_hits:
            raise RuntimeError("Native global/victim hit counters disagree")
        stops.clear();stops.update((0x497c69,0x497e3a))
        uc.emu_start(0x497c59,0x497e3b,count=100)
        at = uc.reg_read(UC_X86_REG_EIP)
        if at not in stops:
            raise RuntimeError("Native damage gate did not reach either expected branch")
        native_amount = int(damage) if at==0x497c69 else 0
        queued,amount,after_hits,after_damage = map(float,line.split())
        captures.append({"slots":[hits,damage],"native_hit_increment":native_hits,
            "native_damage_argument":native_amount,"adapter_queued_hits":int(queued),
            "adapter_damage_argument":int(amount),"native_slots_after":[
                struct.unpack("<f",uc.mem_read(entity+0x1cc,4))[0],
                struct.unpack("<f",uc.mem_read(entity+0x1d0,4))[0]],
            "adapter_slots_after":[after_hits,after_damage],
            "matches_hit_count_and_damage":native_hits==queued and native_amount==amount})
        stops.clear()

    timer_inputs = [-15,-2,-1.9,-1,-0.5,0,0.5,1,1.9,2,15,75]
    process = subprocess.run([str(args.runner.resolve()), "--timer"],
        input="".join(f"{t}\n" for t in timer_inputs),text=True,
        capture_output=True,check=True,timeout=30)
    timer_outputs = process.stdout.splitlines()
    if len(timer_outputs)!=len(timer_inputs):
        raise RuntimeError("Adapter timer result count differs")
    timers=[]
    for initial,actual in zip(timer_inputs,timer_outputs):
        reset();number(entity+0x200,initial)
        execute(0x49b941,0x49b96f)
        native=struct.unpack("<f",uc.mem_read(entity+0x200,4))[0]
        timers.append({"initial":initial,"native":native,"adapter":float(actual),
                       "matches":native==float(actual)})

    immediate=[]
    for move in (112,184,300,317,326):
        reset();observed.clear();number(entity+0xe8,1)
        uc.mem_write(definition,struct.pack("<H",move))
        execute(0x49b8ef,0x49b92c)
        immediate.append({"move":move,"callbacks":list(observed)})
    if any(row["callbacks"]!=["0x4978c0","0x4985c0"] for row in immediate):
        raise RuntimeError("Unexpected immediate-record callback order")

    reset();number(entity+0x1cc,1);number(entity+0x1d0,250)
    execute(0x49a9bd,0x49a9d1)
    native_reset=[struct.unpack("<f",uc.mem_read(entity+offset,4))[0]
                  for offset in (0x1cc,0x1d0)]
    process=subprocess.run([str(args.runner.resolve()),"--record-reset"],
        text=True,capture_output=True,check=True,timeout=30)
    reset_actual=list(map(float,process.stdout.split()))
    reset_matches=native_reset==reset_actual[2:] and reset_actual[:2]==[0,0]
    reset();loop_calls[0]=0;execute(0x498e82,0x498ed1)
    process=subprocess.run([str(args.runner.resolve()),"--loop"],
        text=True,capture_output=True,check=True,timeout=30)
    adapter_loop=list(map(float,process.stdout.split()))
    loop_matches=adapter_loop==[loop_calls[0],2]
    mismatches=sum(not c["matches_hit_count_and_damage"] for c in captures)+sum(not t["matches"] for t in timers)+int(not reset_matches)+int(not loop_matches)

    report={"executable_sha256":digest,
        "adapter_header_sha256":hashlib.sha256((Path(__file__).resolve().parents[1]/"src/beowulf.hpp").read_bytes()).hexdigest(),
        "adapter_probe_sha256":hashlib.sha256(args.runner.read_bytes()).hexdigest(),
        "scope":"Native basic-block probes, not complete function or match parity; capture scaling/health commit and conditional-link internals are excluded from these probes.",
        "native_ranges":["00497c2e..00497c69 capture hit count and independent damage gate",
            "0049b941..0049b96f timer 80 arithmetic",
            "0049b8ef..0049b92c immediate capture processing then generic conditional links"],
        "capture_cases":captures,"capture_mismatches":sum(not c["matches_hit_count_and_damage"] for c in captures),
        "timer_cases":timers,"timer_mismatches":sum(not t["matches"] for t in timers),
        "immediate_dispatch":immediate,
        "record_reset":{"native_range":"0049a9bd..0049a9d1","prior_slots":[1,250],
            "native_slots_after":native_reset,"adapter_queued_hits":int(reset_actual[0]),
            "adapter_damage_argument":int(reset_actual[1]),"adapter_slots_after":reset_actual[2:]},
        "record_reset_matches":reset_matches,
        "immediate_loop":{"native_range":"00498e82..00498ed1","native_updates":loop_calls[0],
            "adapter_updates":adapter_loop[0],"adapter_timer_after":adapter_loop[1],"matches":loop_matches},
        "conclusion":("The probed capture gates, record reset, timer arithmetic and immediate repeat limit match. This does not establish complete function or full-match parity." if not mismatches else "Native comparison failed; see mismatches.")}
    args.report.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k not in
        ("capture_cases","timer_cases","immediate_dispatch")},indent=2))
    return int(args.require_match and bool(mismatches))


if __name__=="__main__":
    raise SystemExit(main())
