"""Source-contract: kill/HVT credit must not look up GUID from a reused netId.

GetInstigatorPlayerID is a player-manager id. Those ids are reused after
disconnect. Resolving SCR_PlayerIdentityUtils.GetPlayerIdentityId from that
id at death time (bleed-out) can write A's kill onto B's global leaderboard.
"""
import unittest

from test_dynamic_base_flow import method, source


class StatsIdentityTests(unittest.TestCase):
    def test_player_killer_guid_is_not_looked_up_from_a_reused_netid(self):
        resolve = method(source("IA_StatsManager.c"), "TryResolvePlayerKiller")
        self.assertIn("GetInstigatorPlayerID()", resolve)
        self.assertIn("GetPlayerIdFromControlledEntity(killerChar)", resolve)
        self.assertIn("if (controllerId != playerId)", resolve)
        self.assertLess(
            resolve.index("if (controllerId != playerId)"),
            resolve.index("GetPlayerIdentityId(playerId)"),
        )

        death = method(source("IA_AI_Group.c"), "OnMemberDeath")
        self.assertIn("TryResolvePlayerKiller(killerEntity, killer, playerGuid, playerName)", death)
        self.assertNotIn("GetInstigatorPlayerID()", death)
        self.assertIn("QueuePlayerKill(playerGuid, playerName)", death)
        self.assertIn("QueueHVTGuardKill(playerGuid, playerName)", death)

        hvt = method(source("IA_SideObjective.c"), "OnHVTKilled")
        self.assertIn("TryResolvePlayerKiller(killerEntity, killer, playerGuid, playerName)", hvt)
        self.assertNotIn("GetInstigatorPlayerID()", hvt)
        self.assertIn("QueueHVTKill(playerGuid, playerName)", hvt)


if __name__ == "__main__":
    unittest.main()
