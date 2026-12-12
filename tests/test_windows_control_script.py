from pathlib import Path


def test_windows_control_script_limits_actions_and_tasks() -> None:
    script = (Path(__file__).parents[1] / "deploy" / "windows" / "control.ps1").read_text(
        encoding="utf-8"
    )

    assert '[ValidateSet("Start", "Stop", "Restart", "Status")]' in script
    assert '"AI Software Factory API"' in script
    assert '"AI Software Factory Worker"' in script
    assert "param(" in script
    assert "Unregister-ScheduledTask" not in script
    assert "Remove-Item" not in script
