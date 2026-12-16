# Universal Graves for Calcite (unofficial port)

> [!IMPORTANT]
> This is an unofficial port of [Universal Graves](https://github.com/Patbox/UniversalGraves), a server-side Fabric mod by Patbox and contributors, to the [Calcite](https://github.com/ellipog/calcite) Minecraft server. The original is Fabric-only and licensed under the [GNU LGPL v3.0](https://github.com/Patbox/UniversalGraves/blob/main/LICENSE). This plugin is written in Calx, compiled to WebAssembly, and aims to behave like the original with its default settings. It contains no upstream code or assets, and Patbox hasn't endorsed it. For the original mod, see [Modrinth](https://modrinth.com/mod/universal-graves) or its GitHub releases.

Players don't need a client mod, and the server needs no external database.

## How it works

When you die, a grave appears near where you died and your items go into it instead of onto the ground. You're told `Created grave at x, y, z (Overworld)`. Like the original, the grave is a barrier block with your head and a few lines of text above it:

```
Grave of Steve
Items: 3 XP: 0
Protected for 14m32s
```

When you respawn you get a compass named "Grave of Steve" that points to it. The compass disappears once the grave is gone.

Right-click your grave to take your items back. Armor and other equippable items go back on if that slot is free, and everything else goes into empty inventory slots. Whatever doesn't fit stays in the grave, and the grave disappears once it's empty.

For the first 15 minutes of server time, only you can take from your grave. Other players who click it get nothing. When protection ends you're told `Your grave at x, y, z (Overworld) containing 3 item(s) is no longer protected!`, the head turns into a skeleton skull, and anyone can take the items. If someone else empties or breaks your grave, you're told it `has been broken!`.

You can end the protection early, as with the original's "Remove Protection" button. Run `/graves unprotect <number>` and it warns `You can't reverse this action!`. Run it again within 5 seconds to confirm, and other players can loot the grave straight away.

- `/graves` lists your graves in the world you're in, numbered, with their position, item count and protection time.
- `/graves all` lists everyone's graves, for operators, like the original's `/graves all`.
- Creative operators can open any grave, as with the original's `universal_graves.can_open_others`.

Graves never expire, which matches the original's default `breaking_time` of -1.

## Settings

`plugins/universal_graves/config.toml`, read when the server starts. The names follow the original's config:

```toml
non_owner_protection_time = 900                     # seconds; -1 protects forever
player_grave_limit = -1                             # past this, the owner's oldest grave breaks
max_distance_from_source_location = 8               # how far around the death spot to look for room
replace_any_block = false
shift_location_on_failure = true                    # then try 5 random spots 40 blocks away
max_shift_tries = 5
max_shift_distance = 40
restore_replaced_block_after_player_breaking = true
shift_click_takes_items = true
breaking_takes_items = true
give_death_compass = true
```

Like the original, protection counts server ticks, so time doesn't pass while the server is off.

## Build

> [!NOTE]
> This plugin needs a Calcite plugin event that isn't merged upstream yet. Until it is, build Calcite from the [`plugin-ports-preview`](https://github.com/Nailington/calcite/tree/plugin-ports-preview) branch. Both the server and the SDK you build against need the `player_death` event (event 53).

You need that Calcite checkout next to this one at `../calcite`, a [Calx](https://calxlang.com) nightly and LLVM's `wasm-ld` on your PATH. On Windows the Calx toolchain ships `ld.lld.exe` but not `wasm-ld`; copying `ld.lld.exe` to `wasm-ld.exe` somewhere on your PATH works.

```sh
calx fmt --check universal_graves.calx
calx build --target wasm32 --release universal_graves.calx
```

Or download `universal_graves.wasm` and `universal_graves.toml` from the [releases page](https://github.com/Nailington/calcite-universal-graves/releases).

## Install

Copy `universal_graves.wasm` and `universal_graves.toml` into the server's `plugins/` folder, add this to `plugins/capabilities.toml` and restart:

```toml
[plugins.universal_graves]
grant = ["commands", "events", "persistence", "virtual", "world_write"]
```

The `universal_graves.use` permission controls who gets graves and who can open them.

Upgrading from 0.1 or 0.2: older graves have no block. They move into the world's grave list the first time their owner runs `/graves` in that world, and their protection starts again from that moment.

## Differences from the original

These come from things Calcite's plugin API can't do yet:

- **No grave menu.** Calcite can't open custom container screens for plugins, so right-clicking a grave takes the items directly, as the original's sneak-click does. Removing protection is the `/graves unprotect` command instead of a menu button, and `/graves` lists in chat instead of a menu.
- **No XP in the grave.** There's no plugin call to give a player experience, so XP drops the normal vanilla way and the grave shows `XP: 0`.
- **No death message line.** Calcite doesn't pass the death message to plugins, so the grave's second line ("Steve was slain by Zombie") is left out.

And a few smaller ones:

- The original's teleport, fetch, unlock-cost and admin "modify" actions in its menus aren't there.
- Only the grave's owner can run `/graves unprotect`; in the original, a creative operator with access could press the button too.
- Graves are shown to players within 64 blocks, and their text updates once a second.
- Items from separate loot tables aren't saved, Curse of Vanishing items still vanish, and no grave is made with keepInventory on, all as in the original.

The plugin saves graves in Calcite's per-world plugin storage. Back up the world and the plugin data together. Don't run another plugin that also rewrites death drops.

## What I tested

With two players on a live Calcite server, then the same steps on a Fabric 26.4 server running Universal Graves 3.14.0 with protection set to 30 seconds:

| Case | Original on Fabric | This port on Calcite |
| --- | --- | --- |
| Owner dies with items | Grave with head and "Grave of", items and protection lines; nothing on the ground | The same |
| Another player clicks it while protected | Nothing happens | Nothing happens |
| Another player clicks it after protection ends | Opens and can take the items | Takes the items |
| Protection ends | Owner told it's no longer protected, head becomes a skull | The same |

On Calcite alone, with 120 seconds of protection:

- The owner ran `/graves unprotect 1` twice within 5 seconds. Ten seconds later, still inside the protection time, the other player clicked the grave and got the items, the helmet went onto their head, and the owner was told the grave had been broken.
- The owner got a compass pointing to the grave after respawning. Right-clicking the grave gave back the items, and the compass and grave both disappeared.

I didn't press the original's "Remove Protection" button on Fabric. Its behaviour here comes from the original's code: a confirm click within 5 seconds, after which anyone can open the grave.

Not tested yet: a server restart with graves still open, a full inventory, the grave limit and a death in the void.
