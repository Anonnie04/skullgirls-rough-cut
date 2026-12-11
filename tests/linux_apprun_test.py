"""Exercise AppRun with synthetic archives and a recording game executable."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ARCHIVES = ("core.gfs", "ui.gfs", "ui-win.gfs", "sprites.gfs", "characters-foits.gfs",
            "characters-art.gfs", "stages.gfs", "stages-textures.gfs", "stages-textures2d.gfs")


@unittest.skipUnless(os.name == "posix" and shutil.which("bash"), "Requires Linux/Bash")
class AppRunTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="rough-cut-appimage-")
        self.root = Path(self.temporary.name)
        self.appdir = self.root / "Application With Spaces"
        (self.appdir / "usr/bin").mkdir(parents=True)
        share = self.appdir / "usr/share/skullgirls-rough-cut"
        share.mkdir(parents=True)
        (share / "VERSION").write_text("0.1.0-test.1\n")
        binary = self.appdir / "usr/bin/skullgirls-main-menu"
        binary.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$@" > "$CAPTURE"\n'
                          'printf "%s" "$LD_LIBRARY_PATH" > "$LIBRARY_CAPTURE"\n')
        binary.chmod(0o755)
        self.home = self.root / "User Home"
        self.home.mkdir()
        self.config = self.root / "Configuration With Spaces"
        self.record = self.root / "arguments"
        self.environment = dict(os.environ, HOME=str(self.home), APPDIR=str(self.appdir),
            XDG_CONFIG_HOME=str(self.config), CAPTURE=str(self.record),
            LIBRARY_CAPTURE=str(self.root / "libraries"), DISPLAY="", WAYLAND_DISPLAY="")
        self.selection = self.config / "skullgirls-rough-cut/game-data.path"

    def tearDown(self):
        self.temporary.cleanup()

    def data(self, path):
        path.mkdir(parents=True, exist_ok=True)
        for name in ARCHIVES:
            (path / name).touch()
        return path.resolve()

    def run_app(self, *arguments, success=True, **environment):
        result = subprocess.run(["bash", str(ROOT / "packaging/linux/AppRun"), *map(str, arguments)],
            env=dict(self.environment, **environment), stdin=subprocess.DEVNULL,
            text=True, capture_output=True, timeout=10, cwd=self.root)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_help_version_need_no_game_or_configuration(self):
        self.assertIn("--setup", self.run_app("--help").stdout)
        self.assertEqual(self.run_app("--version").stdout.strip(), "0.1.0-test.1")
        self.assertFalse(self.config.exists())
        self.assertFalse(self.record.exists())

    def test_data01_only_autodetection(self):
        data = self.data(self.home / ".local/share/Steam/steamapps/common/Skullgirls/data01")
        self.run_app("--no-audio")
        args = self.record.read_text().splitlines()
        self.assertEqual(args[0], str(data))
        self.assertEqual(args[1:3], ["--preferences-file", str(self.config / "skullgirls-rough-cut/rough-cut-audio.ini")])
        self.assertEqual(args[3:], ["--no-audio"])
        self.assertEqual(self.selection.read_text(), str(data) + "\n")
        self.assertEqual((self.root / "libraries").read_text().split(":")[:3],
                         ["/usr/lib/x86_64-linux-gnu", "/usr/lib64", str(self.appdir / "usr/lib")])

    def test_snap_autodetection(self):
        data = self.data(self.home / "snap/steam/common/.local/share/Steam/steamapps/common/Skullgirls/data01")
        self.run_app()
        self.assertEqual(self.record.read_text().splitlines()[0], str(data))
        self.assertEqual(self.selection.read_text(), str(data) + "\n")

    def test_flatpak_autodetection(self):
        data = self.data(self.home / ".var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/Skullgirls/data01")
        self.run_app()
        self.assertEqual(self.record.read_text().splitlines()[0], str(data))

    def test_explicit_parent_prefers_data02_and_setup_does_not_launch(self):
        original = self.root / "Original Game"
        self.data(original / "data01")
        data02 = self.data(original / "data02")
        self.run_app("--setup", "--game-data", original)
        self.assertEqual(self.selection.read_text(), str(data02) + "\n")
        self.assertFalse(self.record.exists())
        self.run_app()
        self.assertEqual(self.record.read_text().splitlines()[0], str(data02))

    def test_spaces_unicode_and_shell_syntax_are_literal(self):
        data = self.data(self.root / "Original - \u00e9 ' $(touch should-not-exist) `uname` $HOME" / "data01")
        self.run_app("--setup", "--game-data", data)
        self.run_app()
        self.assertEqual(self.record.read_text().splitlines()[0], str(data))
        self.assertFalse((self.root / "should-not-exist").exists())

    def test_invalid_selection_does_not_replace_saved_configuration(self):
        data = self.data(self.root / "Original/data01")
        self.run_app("--setup", "--game-data", data)
        previous = self.selection.read_bytes()
        (data / "core.gfs").unlink()
        self.run_app("--setup", "--game-data", data, success=False)
        self.assertEqual(self.selection.read_bytes(), previous)
        self.assertFalse(self.record.exists())

    def test_saved_missing_folder_does_not_silently_switch_to_another_installation(self):
        saved = self.data(self.root / "Original/data01")
        self.run_app("--setup", "--game-data", saved)
        (saved / "core.gfs").unlink()
        self.data(self.home / ".local/share/Steam/steamapps/common/Skullgirls/data01")
        self.run_app(success=False)
        self.assertFalse(self.record.exists())

    def test_validate_does_not_write_configuration(self):
        data = self.data(self.root / "Original/data01")
        self.run_app("--validate-data", "--game-data", data)
        self.assertIn("--validate-data", self.record.read_text().splitlines())
        self.assertFalse(self.config.exists())

    def test_gui_selection_and_cancellation(self):
        data = self.data(self.root / "Chosen Game/data01")
        tools = self.root / "tools"
        tools.mkdir()
        zenity = tools / "zenity"
        zenity.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$CHOSEN"\nexit "${CANCEL:-0}"\n')
        zenity.chmod(0o755)
        environment = dict(DISPLAY=":test", PATH=str(tools) + os.pathsep + self.environment["PATH"], CHOSEN=str(data))
        self.run_app("--setup", **environment)
        previous = self.selection.read_bytes()
        self.run_app("--setup", success=False, CANCEL="1", **environment)
        self.assertEqual(self.selection.read_bytes(), previous)
        self.assertFalse(self.record.exists())

    def test_bad_options_and_unsupported_paths(self):
        for args in (("--game-data",), ("--unknown",), ("--setup", "--validate-data"),
                     ("--game-data", "relative"), ("--game-data", str(self.root / "line\nbreak"))):
            with self.subTest(args=args):
                self.run_app(*args, success=False)
        self.assertFalse(self.record.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
