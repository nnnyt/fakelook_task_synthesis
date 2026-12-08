"""Applies the task's patch to the base database of the application image."""
import sys
sys.path.insert(0, "/task/world")
from synth.world import World, load

w = World("/interview/world/seed.db")
made = load("/task/world/patch.py")(w)
w.close()
print("world built:", made)
