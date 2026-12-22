"""Compare recovered credits helpers with the pinned original x86 executable.

Executes FUN_0060d8a0 up to its row append, observing calls to FUN_0060d660.
Also executes start/fade/completion decisions, tokenization, bounded UTF-8
decoding and forward animation range construction. External tokenizer services
are supplied explicitly; scheduler/exit calls are intercepted. Does not certify
full catalog parsing, glyph layout, rendering or event scheduling.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

DIGEST = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--test", type=Path, required=True)
    parser.add_argument("--module-dir", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_ESP

    raw = args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        parser.error("Original executable differs from the pinned build")
    executable = args.test.resolve()
    output = subprocess.run([str(executable), "--boundaries"], check=True,
                            capture_output=True, text=True, timeout=30).stdout
    cases = [line.split() for line in output.splitlines()]
    capacities = {"Intro": 7, "AllText": 18, "TopImage": 12,
                  "RightImage": 18, "LeftImage": 18, "BottomImage": 12}
    expected = {(name, cap, count) for name, cap in capacities.items()
                for count in range(cap + 2)}
    supplied = [(name, int(cap), int(count)) for name, cap, count, _ in cases]
    if len(supplied) != len(expected) or set(supplied) != expected:
        raise ValueError("Missing, duplicate or unexpected boundary cases")
    pe = pefile.PE(data=raw)
    machine = Uc(UC_ARCH_X86, UC_MODE_32)
    image = pe.OPTIONAL_HEADER
    machine.mem_map(image.ImageBase, (image.SizeOfImage + 4095) & ~4095)
    machine.mem_write(image.ImageBase, pe.get_memory_mapped_image())
    arena, stack = 0x2000000, 0x2100000
    machine.mem_map(arena, 0x10000)
    machine.mem_map(stack, 0x10000)
    machine.mem_map(0, 0x1000)  # Native SEH reads fs:[0].
    word = lambda address, value: machine.mem_write(address, struct.pack("<I", value))
    opened = []
    callback_actions = []
    mode = "boundaries"
    token_input = []
    token_lookup = {}

    def read_word(address):
        return struct.unpack("<I", machine.mem_read(address, 4))[0]

    def native_return(uc, popped=0, result=None):
        esp = uc.reg_read(UC_X86_REG_ESP)
        target = read_word(esp)
        uc.reg_write(UC_X86_REG_ESP, esp + 4 + popped)
        if result is not None:
            uc.reg_write(UC_X86_REG_EAX, result)
        uc.reg_write(UC_X86_REG_EIP, target)

    def observe(uc, address, size, user_data):
        if mode == "tokens":
            esp = uc.reg_read(UC_X86_REG_ESP)
            if address == 0x6ab250:  # Supply the decoded UTF-32 vector.
                destination = read_word(esp + 4)
                data = arena + 0x6000
                for i, code in enumerate(token_input + [0]):
                    word(data + i * 4, code)
                for offset, value in ((0, data), (4, 1024), (8, len(token_input) + 1)):
                    word(destination + offset, value)
                native_return(uc, 4, 1)
                return
            if address == 0x6b5b80:  # Font lookup, identical sparse fixture.
                code, named = read_word(esp + 4), read_word(esp + 8)
                native_return(uc, 8, token_lookup.get((code, named), 0))
                return
            if address == 0x6ab420:  # Release the supplied temporary vector.
                native_return(uc)
                return
        if mode == "completion" and address in (0x6b2450, 0x60b670):
            if address == 0x60b670:
                callback_actions.append(3)
            else:
                # First activation starts FadeIn; subsequent completions restart
                # CreditsScroll. Stop before executing the external scheduler.
                callback_actions.append(1 if completion_message == -0x10000000 else 2)
            uc.emu_stop()
            return
        if mode == "callback" and address in (0x60c590, 0x60c3b0):
            callback_actions.append(1 if address == 0x60c590 else 2)
            uc.emu_stop()
            return
        if address == 0x60d660:
            esp = uc.reg_read(UC_X86_REG_ESP)
            page_type = struct.unpack("<I", uc.mem_read(esp + 4, 4))[0]
            if page_type != 1:
                raise ValueError("Original overflow did not select AllText")
            opened.append(True)
            uc.emu_stop()

    machine.hook_add(UC_HOOK_CODE, observe)
    mismatches = []
    for name, cap, count, actual in cases:
        cap, count, actual = int(cap), int(count), int(actual)
        if actual not in (0, 1):
            raise ValueError("Invalid reconstruction decision")
        end, rows = arena + 0x1000, arena + 0x2000
        word(arena + 0x2c, end)
        word(end - 0x60, cap)
        word(end - 0x5c, rows)
        word(end - 0x58, rows + count * 0x84)
        machine.reg_write(UC_X86_REG_ECX, arena)
        machine.reg_write(UC_X86_REG_ESP, stack + 0x8000)
        opened.clear()
        machine.emu_start(0x60d8a0, 0x60d8c4, count=100)
        original = bool(opened)
        if original != bool(actual):
            mismatches.append(dict(layout=name, capacity=cap, rows=count,
                                   original=original, reconstructed=bool(actual)))
    output = subprocess.run([str(executable), "--callbacks"], check=True,
                            capture_output=True, text=True, timeout=30).stdout
    callbacks = [list(map(int, line.split())) for line in output.splitlines()]
    expected_callbacks = {(handle, message, next_page, fast, paused)
                          for handle in (-1, 44) for message in (-0x10000000, -1, 44, 45)
                          for next_page in (0, 1, 358) for fast in (0, 1) for paused in (0, 1)}
    if len(callbacks) != len(expected_callbacks) or {tuple(row[:5]) for row in callbacks} != expected_callbacks:
        raise ValueError("Missing, duplicate or unexpected callback cases")
    mode = "callback"
    stop = stack + 0xff00
    for handle, message, next_page, fast, paused, action, final_pause, fade in callbacks:
        word(arena + 0x34, next_page)
        word(arena + 0x58, handle & 0xffffffff)
        machine.mem_write(arena + 0x60, bytes([fast, paused]))
        esp = stack + 0x8000
        word(esp, stop)
        word(esp + 4, 0)
        word(esp + 8, message & 0xffffffff)
        machine.reg_write(UC_X86_REG_ECX, arena)
        machine.reg_write(UC_X86_REG_ESP, esp)
        callback_actions.clear()
        machine.emu_start(0x60b3d0, stop, count=100)
        original_action = callback_actions[0] if callback_actions else 0
        original_pause = machine.mem_read(arena + 0x61, 1)[0]
        if (original_action, original_pause) != (action, final_pause):
            mismatches.append(dict(callback="start", handle=handle, message=message,
                                   next_page=next_page, fast=fast, paused=paused,
                                   original=[original_action, original_pause], reconstructed=[action, final_pause]))
        word(arena + 0x54, handle & 0xffffffff)
        machine.reg_write(UC_X86_REG_ECX, arena)
        machine.reg_write(UC_X86_REG_ESP, esp)
        machine.emu_start(0x60da60, stop, count=100)
        original_fade = struct.unpack("<i", machine.mem_read(arena + 0x54, 4))[0]
        if original_fade != fade:
            mismatches.append(dict(callback="fade", handle=handle, message=message,
                                   original=original_fade, reconstructed=fade))
    output = subprocess.run([str(executable), "--completions"], check=True,
                            capture_output=True, text=True, timeout=30).stdout
    completions = [list(map(int, line.split())) for line in output.splitlines()]
    expected_completions = {(handle, message, next_page, phase)
                            for handle in (-1, 44) for message in (-0x10000000, -1, 44, 45)
                            for next_page in (0, 1, 358, 359) for phase in (0, 1, 2)}
    if len(completions) != len(expected_completions) or {tuple(row[:4]) for row in completions} != expected_completions:
        raise ValueError("Missing, duplicate or unexpected completion cases")
    mode = "completion"
    for handle, completion_message, next_page, phase, action, final_phase in completions:
        word(arena + 0x28, arena + 0x1000)
        word(arena + 0x2c, arena + 0x1000 + 358 * 100)
        word(arena + 0x34, next_page)
        word(arena + 0x58, handle & 0xffffffff)
        word(arena + 0x5c, phase)
        esp = stack + 0x8000
        word(esp, stop)
        word(esp + 4, 0)
        word(esp + 8, completion_message & 0xffffffff)
        machine.reg_write(UC_X86_REG_ECX, arena)
        machine.reg_write(UC_X86_REG_ESP, esp)
        callback_actions.clear()
        machine.emu_start(0x60b410, stop, count=1000)
        original_action = callback_actions[0] if callback_actions else 0
        original_phase = struct.unpack("<I", machine.mem_read(arena + 0x5c, 4))[0]
        if (original_action, original_phase) != (action, final_phase):
            mismatches.append(dict(callback="completion", handle=handle, message=completion_message,
                                   next_page=next_page, phase=phase,
                                   original=[original_action, original_phase], reconstructed=[action, final_phase]))
    output = subprocess.run([str(executable), "--tokens"], check=True,
                            capture_output=True, text=True, timeout=30).stdout
    token_cases = [line.split() for line in output.splitlines()]
    expected_tokens = {(case, literal, fallback) for case in range(26)
                       for literal in (0, 1) for fallback in (0, 1)}
    if len(token_cases) != len(expected_tokens) or {tuple(map(int, row[:3])) for row in token_cases} != expected_tokens:
        raise ValueError("Missing, duplicate or unexpected token cases")
    mode = "tokens"
    for case, literal, fallback, encoded_input, encoded_output in token_cases:
        case, literal, fallback = int(case), int(literal), int(fallback)
        token_input = [] if encoded_input == "-" else [int(code) for code in encoded_input.rstrip(",").split(",")]
        reconstructed = [] if encoded_output == "-" else [tuple(map(int, item.split(":"))) for item in encoded_output.rstrip(",").split(",")]
        entries = [(code, 0) for code in range(32, 127) if code != 63 or fallback]
        entries += [(0x3042, 0)] + [(code, 1) for code in (0x73746172, 0x61000000, 0x61620000, 0x61626364)]
        token_lookup = {}
        for index, key in enumerate(entries):
            pointer = arena + 0x7000 + index * 40
            token_lookup[key] = pointer
            word(pointer, key[0])
            word(pointer + 4, key[1])
        font, result = arena + 0x3000, arena + 0x4000
        word(font + 4, font + 0x100)
        word(result, arena + 0x5000)
        word(result + 4, 1024)
        word(result + 8, 0)
        esp = stack + 0x8000
        for offset, value in ((0, stop), (4, font), (8, result), (12, 0), (16, literal)):
            word(esp + offset, value)
        machine.reg_write(UC_X86_REG_ESP, esp)
        machine.emu_start(0x6b5bd0, stop, count=10000)
        if machine.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError("Original tokenizer did not return")
        original = []
        for index in range(read_word(result + 8)):
            pointer = read_word(arena + 0x5000 + index * 4)
            original.append((10, 0) if pointer == 0x840ba0 else (read_word(pointer), read_word(pointer + 4)))
        if original != reconstructed:
            mismatches.append(dict(callback="tokens", case=case, literal=literal, fallback=fallback,
                                   original=original, reconstructed=reconstructed))
    output = subprocess.run([str(executable), "--utf8"], check=True,
                            capture_output=True, text=True, timeout=30).stdout
    utf8_cases = [line.split() for line in output.splitlines()]
    utf8_samples = [bytes([byte]) for byte in range(256)] + [bytes.fromhex(value) for value in (
        "c080", "c280", "dfbf", "e08080", "e0a080", "ed9fbf", "eda080", "efb790", "efb7af", "efb7b0", "efbfbd", "efbfbe", "efbfbf",
        "f0808080", "f0908080", "f09f9880", "f48fbfbd", "f48fbfbe", "f48fbfbf", "f4908080", "f5808080", "e04180", "f0904180", "f0908041")]
    expected_utf8 = {(index, limit) for index, sample in enumerate(utf8_samples) for limit in range(len(sample) + 1)}
    if len(utf8_cases) != len(expected_utf8) or {tuple(map(int, row[:2])) for row in utf8_cases} != expected_utf8:
        raise ValueError("Missing, duplicate or unexpected UTF-8 cases")
    mode = "utf8"
    for index, limit, encoded, consumed, code in utf8_cases:
        index, limit, consumed, code = int(index), int(limit), int(consumed), int(code)
        sample = bytes(int(byte) for byte in encoded.rstrip(",").split(","))
        if sample != utf8_samples[index]:
            raise ValueError("Unexpected UTF-8 fixture bytes")
        data, result = arena + 0x9000, arena + 0xa000
        machine.mem_write(data, sample + bytes(8))
        esp = stack + 0x8000
        for offset, value in ((0, stop), (4, data), (8, limit), (12, result)):
            word(esp + offset, value)
        machine.reg_write(UC_X86_REG_ESP, esp)
        machine.emu_start(0x6b7150, stop, count=1000)
        if machine.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError("Original UTF-8 decoder did not return")
        original_consumed = machine.reg_read(UC_X86_REG_EAX)
        if original_consumed >= 0x80000000:
            original_consumed -= 0x100000000
        original_code = read_word(result)
        if (original_consumed, original_code) != (consumed, code):
            mismatches.append(dict(callback="utf8", index=index, limit=limit,
                                   original=[original_consumed, original_code], reconstructed=[consumed, code]))
    output = subprocess.run([str(executable), "--start-frames"], check=True,
                            capture_output=True, text=True, timeout=30).stdout
    range_cases = [line.split() for line in output.splitlines()]
    expected_ranges = {(frames, requested) for frames in (1, 2, 30, 594)
                       for requested in (0, 1, 2, 29, 30, 31, 87, 593, 594, 595, 0xffffffff)}
    if len(range_cases) != len(expected_ranges) or {tuple(map(int, row[:2])) for row in range_cases} != expected_ranges:
        raise ValueError("Missing, duplicate or unexpected start-frame cases")
    mode = "ranges"
    for frames, requested, reconstructed_start, reconstructed_end in range_cases:
        frames, requested = int(frames), int(requested)
        view, payload = arena + 0xb000, arena + 0xc000
        table, animation = payload + 0x8c, payload + 0x98
        word(view + 8, payload)
        word(payload + 0x88, 0)
        word(table + 8, 1)
        word(animation + 0x48, frames)
        word(animation + 0x4c, 0xffffffff)
        word(animation + 0x50, 0xffffffff)
        esp = stack + 0x8000
        machine.mem_write(esp, bytes(0x80))
        word(esp, stop)
        word(esp + 8, requested)
        machine.reg_write(UC_X86_REG_ESP, esp)
        machine.reg_write(UC_X86_REG_ECX, view)
        machine.emu_start(0x6b1d30, 0x6b1f09, count=1000)
        if machine.reg_read(UC_X86_REG_EIP) != 0x6b1f09:
            raise RuntimeError("Original range construction did not reach the allocation boundary")
        ebp = machine.reg_read(UC_X86_REG_EBP)
        original_start, original_end = struct.unpack("<ff", machine.mem_read(ebp - 0xa4, 8))
        reconstructed = (float(reconstructed_start), float(reconstructed_end))
        if (original_start, original_end) != reconstructed:
            mismatches.append(dict(callback="range", frames=frames, requested=requested,
                                   original=[original_start, original_end], reconstructed=reconstructed))
    report = dict(original_sha256=DIGEST,
                  test_sha256=hashlib.sha256(executable.read_bytes()).hexdigest(),
                  scope="FUN_0060d8a0 overflow; FUN_0060b3d0 start; FUN_0060da60 fade completion; FUN_0060b410 completion decisions (scheduler/exit calls intercepted); FUN_006b5bd0 tokenization (UTF-32 conversion, font lookup and free supplied); FUN_006b7150 bounded UTF-8 decoder; FUN_006b1d30 forward/default-end range prefix",
                  cases=len(cases), start_callbacks=len(callbacks), fade_callbacks=len(callbacks), completion_callbacks=len(completions), token_cases=len(token_cases), utf8_cases=len(utf8_cases), range_cases=len(range_cases), mismatches=mismatches)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{len(cases)} boundaries, {len(callbacks)} start, {len(callbacks)} fade, {len(completions)} completion callbacks, {len(token_cases)} token cases, {len(utf8_cases)} UTF-8 cases, {len(range_cases)} frame ranges; {len(mismatches)} mismatches")
    return bool(mismatches)


if __name__ == "__main__":
    sys.exit(main())
