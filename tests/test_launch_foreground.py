"""No device or network: exercise the same public launch_and_verify entry point."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import pytest

path = Path(__file__).resolve().parents[1] / "tools" / "tw_original_installer.py"
spec = importlib.util.spec_from_file_location("launch_foreground_installer", path)
assert spec and spec.loader
installer = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = installer
spec.loader.exec_module(installer)
GAME = "tw.sonet.magiaexedra"
PLAY = "com.android.vending"
OTHER = "com.example.launcher"


def screen(number, package):
    return (f"Display #{number} (activities from top to bottom):\n"
            f"    topResumedActivity=ActivityRecord{{abcd u0 {package}/.Main t42}}\n")


class Fake:
    def __init__(self, dump, focus="", pid="123", status=0):
        self.dump, self.focus, self.pid, self.status = dump, focus, pid, status
        self.calls = []

    def run(self, args, *, check=True):
        self.calls.append(args)
        if args[:2] == ["shell", "monkey"]:
            return subprocess.CompletedProcess(args, 0, "Events injected: 1", "")
        if args == ["shell", "pidof", installer.PACKAGE_NAME]:
            return subprocess.CompletedProcess(args, 0 if self.pid else 1, self.pid, "")
        if args == ["shell", "dumpsys", "activity", "activities"]:
            return subprocess.CompletedProcess(args, self.status, self.dump, "")
        if args == ["shell", "dumpsys input | grep FocusedDisplayId"]:
            return subprocess.CompletedProcess(args, 0 if self.focus else 1, self.focus, "")
        raise AssertionError(args)


def verify(fake):
    return installer.launch_and_verify(fake, 0)


@pytest.mark.parametrize("other", [OTHER, PLAY])
@pytest.mark.parametrize("reverse", [True, False])
def test_focus_not_first_or_any_play(other, reverse):
    panels = [screen(0, other), screen(17, GAME)]
    fake = Fake("".join(reversed(panels) if reverse else panels), "  FocusedDisplayId: 17\n")
    assert verify(fake) == dict(attempted=True, processAlive=True,
                                resumedActivity=screen(17, GAME).splitlines()[1].strip())
    assert len(fake.calls) == 4


@pytest.mark.parametrize("background", [GAME, OTHER])
def test_play_on_focused_display_rejected_even_with_game_pid(background):
    fake = Fake(screen(0, background) + screen(9, PLAY), "FocusedDisplayId: 9")
    with pytest.raises(installer.ToolError, match="Google Play"):
        verify(fake)


@pytest.mark.parametrize("focus", ["", "FocusedDisplayId: -1", "FocusedDisplayId: 88",
                                   "FocusedDisplayId: 0\nFocusedDisplayId: 9"])
def test_ambiguous_or_unmapped_focus_is_not_a_pass(focus):
    with pytest.raises(installer.ToolError):
        verify(Fake(screen(0, OTHER) + screen(9, GAME), focus))


@pytest.mark.parametrize("dump", ["", "mResumedActivity: null", screen(3, OTHER),
    screen(3, GAME + ".lookalike"), f"history mResumedActivity: {GAME}/.Old",
    f"mResumedActivity: {OTHER}/.Other launchedFrom={GAME}/.Main",
    f"mResumedActivity: {GAME}/.Old\ntopResumedActivity=null",
    f"mResumedActivity: {GAME}/.Old\nmResumedActivity: {OTHER}/.Foreground"])
def test_background_pid_stale_history_and_substrings_rejected(dump):
    with pytest.raises(installer.ToolError):
        verify(Fake(dump))


def test_single_display_legacy_format_and_multiple_pids():
    line = f"mResumedActivity: {GAME}/.MainActivity"
    fake = Fake(line, pid="123 456\n")
    assert verify(fake)["resumedActivity"] == line
    assert len(fake.calls) == 3


def test_explicit_focus_and_top_record_take_precedence():
    fake = Fake(screen(0, OTHER) + screen(7, GAME) +
                f"mResumedActivity: {PLAY}/.Stale\nmTopFocusedDisplayId=7")
    assert verify(fake)["processAlive"]
    assert len(fake.calls) == 3


@pytest.mark.parametrize("pid,status", [("", 0), ("not a pid", 0), ("123", 1)])
def test_partial_or_failed_probe_is_not_a_pass(pid, status):
    with pytest.raises(installer.ToolError):
        verify(Fake(screen(0, GAME), pid=pid, status=status))


def test_jp_uses_runtime_package(monkeypatch):
    monkeypatch.setattr(installer, "PACKAGE_NAME", "com.aniplex.magia.exedra.jp")
    assert verify(Fake(screen(2, installer.PACKAGE_NAME)))["attempted"]
    with pytest.raises(installer.ToolError):
        verify(Fake(screen(2, GAME)))
