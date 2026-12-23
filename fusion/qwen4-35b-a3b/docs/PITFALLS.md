# Pitfalls

- **Keep the `XEN_MODEL` line in the settings file.** The server picks its presets by it. Without it, it assumes another model and stops on a missing
  folder, or plans for two cards.
- **To see what a settings file does before loading anything,** add `--explain` (every value and where it comes from) or `--plan idle` (memory, without
  touching the card) to the launcher.
- **Do not judge speed on the first run after a load.** Once it read about 4% low for us (one observation, no file kept). Repeat it.
- **Set a longer chat only with the pool in mind.** A bigger pool pushes experts off the card, and decoding slows down.
- **Swapping to a drive writes a lot.** Use a drive you can afford to wear out, not the one that holds your data.
