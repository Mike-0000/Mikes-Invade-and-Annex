"""F6 Live AO must spawn or retire, not only rewrite m_areaGroup.

CheckCurrentZoneComplete counts every required marker in the active group.
RegisterMarker alone leaves a capture with no AreaInstance, so the AO never
advances. Director place-to-Live already HotAdds; the checkbox must too.

Run: python -m unittest tools.test_gm_live_bucket -v
"""
from pathlib import Path
import unittest

from test_dynamic_base_flow import method, source

ROOT = Path(__file__).resolve().parents[1]


class GmLiveBucketTests(unittest.TestCase):
    def test_checkbox_write_spawns_or_detaches_instead_of_group_only(self):
        attr = source("Editor/IA_GmLiveBucketEditorAttribute.c")
        write = method(attr, "WriteVariable")
        self.assertIn("SetLiveBucket", write)
        self.assertNotIn("RegisterMarker", write)
        self.assertIn("IA_BroadcastGmBuckets", write)

    def test_set_live_bucket_hotadds_required_sites(self):
        director = source("IA_GmDirector.c")
        apply = method(director, "SetLiveBucket")
        self.assertIn("HotAdd(marker)", apply)
        self.assertIn("IA_AreaType.DefendObjective", apply)
        self.assertIn("ServerDetachLiveSite", apply)
        place = method(source("IA_PlayerController.c"), "IA_GmPlaceSiteIfAdmin")
        self.assertIn("dir.HotAdd(marker)", place)

    def test_detach_forcefinishes_spawned_sites_but_keeps_defend_host(self):
        init = source("IA_MissionInitializer.c")
        detach = method(init, "ServerDetachLiveSite")
        self.assertIn("ForceFinish()", detach)
        self.assertIn("IsHostingArea", detach)
        self.assertIn("IA_GmBucket.Staging", detach)
        self.assertIn("RemoveOrdered", detach)

    def test_completion_still_requires_group_markers_without_instances(self):
        # Guard: this fix must not silently drop unspawned required towns from
        # the completion count. The checkbox has to spawn instead.
        check = method(source("IA_MissionInitializer.c"), "CheckCurrentZoneComplete")
        self.assertIn("amountOfRequiredZones++", check)
        self.assertIn("if (!instance)", check)
        self.assertLess(check.index("amountOfRequiredZones++"), check.index("if (!instance)"))

    def test_conf_description_says_spawn_and_retire(self):
        conf = (ROOT / "Configs/Editor/AttributeLists/IA_Gm.conf").read_text(encoding="utf-8")
        self.assertIn("spawn occupying forces", conf)
        self.assertIn("retire it to Staging", conf)


if __name__ == "__main__":
    unittest.main()
