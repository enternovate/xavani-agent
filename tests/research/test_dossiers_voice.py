def test_every_dossier_passes_the_voice_check():
    from pathlib import Path
    import subprocess, sys
    dossiers = list(Path("research/dossiers").glob("*.md"))
    if not dossiers:
        return
    for d in dossiers:
        r = subprocess.run([sys.executable, "skills/writing/voice/scripts/voice_filter.py", "--check", str(d)],
                           capture_output=True, text=True)
        assert r.returncode == 0, (d, r.stdout, r.stderr)
