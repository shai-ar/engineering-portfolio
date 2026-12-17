"""Public lesson commands retain stable import names across guide moves."""
from pathlib import Path

# The workshop package lives beside its catalog in the numbered project.
__path__.append(str(Path(__file__).parent / "013-engineering-workshop"))
