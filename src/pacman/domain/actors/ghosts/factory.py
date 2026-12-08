"""Build the four ghosts at their start positions (MECHANICS 1.2)."""

from pacman.config.constants import HOUSE_EXIT, HOUSE_SLOT_CENTER, HOUSE_SLOT_LEFT, HOUSE_SLOT_RIGHT
from pacman.core.direction import Direction
from pacman.domain.actors.ghosts.ambusher import AmbusherGhost
from pacman.domain.actors.ghosts.chaser import ChaserGhost
from pacman.domain.actors.ghosts.flanker import FlankerGhost
from pacman.domain.actors.ghosts.ghost import Ghost
from pacman.domain.actors.ghosts.shy import ShyGhost
from pacman.domain.actors.ghosts.states import WaitingInHouse
from pacman.domain.enums import GhostId


def create_ghosts() -> dict[GhostId, Ghost]:
    """Create one ghost per personality at its start pose and state.

    The chaser roams from the exit point; the others wait in their house
    slots until released. Eaten ghosts revive in their own slot: the chaser
    and the ambusher in the center one (MECHANICS 9.1).

    Returns:
        A new ghost for every ``GhostId``, in ``GhostId`` (processing) order.
    """
    # MECHANICS 1.2
    return {
        GhostId.CHASER: ChaserGhost(HOUSE_EXIT, Direction.LEFT, house_slot=HOUSE_SLOT_CENTER),
        GhostId.AMBUSHER: AmbusherGhost(
            HOUSE_SLOT_CENTER, Direction.DOWN, WaitingInHouse(), house_slot=HOUSE_SLOT_CENTER
        ),
        GhostId.FLANKER: FlankerGhost(
            HOUSE_SLOT_LEFT, Direction.UP, WaitingInHouse(), house_slot=HOUSE_SLOT_LEFT
        ),
        GhostId.SHY: ShyGhost(
            HOUSE_SLOT_RIGHT, Direction.UP, WaitingInHouse(), house_slot=HOUSE_SLOT_RIGHT
        ),
    }
