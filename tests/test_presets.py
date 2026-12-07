from scriptscope.mutate import break_preset
from scriptscope.presets import all_presets
from scriptscope.vm import run


def test_every_preset_passes_and_seeded_break_fails():
    for preset in all_presets().values():
        assert run(preset.script_sig, preset.script_pubkey, preset.ctx).ok
        broken, _ = break_preset(preset, seed=1)
        assert not run(broken.script_sig, broken.script_pubkey, broken.ctx).ok
