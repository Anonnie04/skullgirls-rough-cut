"""Initialize the remaining named point lookups for an offline roster worker."""

from original_camera import OriginalCamera


# FUN_0044D100 cases 1, 2, 4 and 5. The Filia fixture already installs
# Hips (3) and Victim (6). The original lazily initializes the other keys
# at 0044D2F7, 0044D33E, 0044D3CC and 0044D413 respectively. Its thread
# guard is already complete in the emulator, so fill the same globals here.
POINTS = (
    (0x7E1024, 0xC6DEA4, "Head"),
    (0x7E102C, 0xC6DED8, "Shoulder"),
    (0x7E1040, 0xC6DEC0, "Knees"),
    (0x7E1048, 0xC6DED0, "Feet"),
)


def configure(oracle):
    for address, destination, label in POINTS:
        expected = label.encode("ascii") + b"\0"
        if oracle.native.cpu.mem_read(address, len(expected)) != expected:
            raise ValueError(f"Unexpected original anchor label at {address:#x}")
        oracle.native.put(destination, "I", OriginalCamera.hash(label))
