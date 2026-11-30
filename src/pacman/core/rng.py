from random import Random


class GameRng:
    """Provide a reproducible random sequence from a fixed seed."""

    def __init__(self, seed: int) -> None:
        self._seed = seed
        self._random = Random(seed)

    def randrange(self, n: int) -> int:
        """Pick an integer from zero up to but excluding n."""
        return self._random.randrange(n)

    def reseed(self) -> None:
        """Reset the generator to the start of its original sequence."""
        self._random.seed(self._seed)
