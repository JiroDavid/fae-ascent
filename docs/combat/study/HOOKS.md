# Hooks wanted in MobService

## Training partners (Services/TrainingService), 2026-12-30

Not needed for it to work, only cleaner. The partner is a `MobService.duel` with a road cutter's clone as data. It gives in
at 40% of its health and is taken away then, so it should never die. Should it die all the same, it pays like a road
cutter. To make sure it never does, in `reward(mob)` replace the first line by:

```lua
if mob.lord or (mob.data :: any).lesson then
	return
end
```

and in `TrainingService` `partner()` add `data.lesson = true`.

What must stay true in `strike`: `mob.data.damage` is read once for every blow at the moment it lands, from the very table
that was given to `MobService.duel`. TrainingService learns from that read that a blow has landed (a metatable on its own
data). If blows ever get a proper callback, use that and drop the metatable.
