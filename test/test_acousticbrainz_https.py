import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock


def _make_picard_stubs():
    ratecontrol = types.ModuleType("picard.webservice.ratecontrol")
    ratecontrol.set_minimum_delay = MagicMock()

    webservice = types.ModuleType("picard.webservice")
    webservice.ratecontrol = ratecontrol

    picard = types.ModuleType("picard")
    picard.config = MagicMock()
    picard.log = MagicMock()

    metadata = types.ModuleType("picard.metadata")
    metadata.register_album_metadata_processor = MagicMock()
    metadata.register_track_metadata_processor = MagicMock()

    ui_options = types.ModuleType("picard.ui.options")
    ui_options.OptionsPage = object
    ui_options.register_options_page = MagicMock()

    ui_mod = types.ModuleType("picard.ui")
    ui_mod.options = ui_options

    util = types.ModuleType("picard.util")
    util.load_json = MagicMock()

    ui_ab = types.ModuleType("picard.plugins.acousticbrainz.ui_options_acousticbrainz_tags")
    ui_ab.Ui_AcousticBrainzOptionsPage = object

    return {
        "picard": picard,
        "picard.metadata": metadata,
        "picard.ui": ui_mod,
        "picard.ui.options": ui_options,
        "picard.util": util,
        "picard.webservice": webservice,
        "picard.webservice.ratecontrol": ratecontrol,
        "picard.plugins": types.ModuleType("picard.plugins"),
        "picard.plugins.acousticbrainz": types.ModuleType("picard.plugins.acousticbrainz"),
        "picard.plugins.acousticbrainz.ui_options_acousticbrainz_tags": ui_ab,
    }


def _load_plugin(rel_path, mod_name):
    stubs = _make_picard_stubs()
    saved = {k: sys.modules.get(k) for k in stubs}
    sys.modules.update(stubs)
    try:
        plugin_file = Path(__file__).resolve().parent.parent / rel_path
        spec = importlib.util.spec_from_file_location(mod_name, plugin_file)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod, stubs["picard.webservice.ratecontrol"]
    finally:
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v


class TestAcousticBrainzHTTPS(unittest.TestCase):
    def test_acousticbrainz_plugin_uses_https_port_443(self):
        mod, ratecontrol = _load_plugin("plugins/acousticbrainz/__init__.py", "_test_ab_tags")
        self.assertEqual(mod.ACOUSTICBRAINZ_HOST, "acousticbrainz.org")
        self.assertEqual(mod.ACOUSTICBRAINZ_PORT, 443)
        ratecontrol.set_minimum_delay.assert_called_with(("acousticbrainz.org", 443), 1000)

    def test_acousticbrainz_tonal_rhythm_uses_https_port_443(self):
        mod, ratecontrol = _load_plugin(
            "plugins/acousticbrainz_tonal-rhythm/acousticbrainz_tonal-rhythm.py",
            "_test_ab_tonal",
        )
        self.assertEqual(mod.ACOUSTICBRAINZ_HOST, "acousticbrainz.org")
        self.assertEqual(mod.ACOUSTICBRAINZ_PORT, 443)
        ratecontrol.set_minimum_delay.assert_called_with(("acousticbrainz.org", 443), 1000)
