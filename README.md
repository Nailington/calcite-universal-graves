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

Right-click your grave to open its menu, a 5-row screen with 36 item slots and a bottom bar: an info sign, Remove Protection (or Break Grave once unprotected, both with a 5-second confirm click), Take All Items and page buttons. Click an item to move it into your inventory, or sneak-click the grave to take everything at once. Armor and other equippable items go back on if that slot is free, and everything else goes into empty inventory slots. Whatever doesn't fit stays in the grave, and the grave disappears once it's empty.

For the first 15 minutes of server time, only you can open your grave. Other players who click it get nothing. When protection ends you're told `Your grave at x, y, z (Overworld) containing 3 item(s) is no longer protected!`, the head turns into a skeleton skull, and anyone can open it and take the items. If someone else empties or breaks your grave, you're told it `has been broken!`.

You can end the protection early with the menu's Remove Protection button or by running `/graves unprotect <number>`. Either warns `You can't reverse this action!`; click or run it again within 5 seconds to confirm, and other players can loot the grave straight away.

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
> This plugin needs Calcite plugin API additions that aren't merged upstream yet (`player_death` event 53 and plugin virtual menus). Until they land, build Calcite from the [`plugin-ports-preview`](https://github.com/Nailington/calcite/tree/plugin-ports-preview) branch. Both the server and the SDK you build against need those patches.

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

- Clicking an item in the grave menu moves it straight into your inventory rather than onto the cursor, because Calcite's click event doesn't say what the cursor holds.
- No XP is stored in the grave. There's no plugin call to give a player experience, so XP drops the normal vanilla way and the grave shows `XP: 0`.
- No death message line. Calcite doesn't pass the death message to plugins, so the grave's second line ("Steve was slain by Zombie") is left out.

And a few smaller ones:

- `/graves` lists your graves in chat rather than in a menu.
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
| Another player clicks it after protection ends | Opens and can take the items | The same |
| Protection ends | Owner told it's no longer protected, head becomes a skull | The same |

On Calcite alone:

- In a live Minecraft 26.4 client, right-clicking a grave opened the 5-row menu with the stored items and bottom-bar buttons, and confirming Remove Protection switched the lock button to Break Grave so a second player could open the grave.
- A scripted two-player run against the Wasmtime server covered refusal while protected, the owner opening the menu and confirming Remove Protection, the other player opening it, taking a single item, Take All, helmet equipping, and the grave disappearing.
- With 120 seconds of protection, the owner ran `/graves unprotect 1` twice within 5 seconds, the other player looted the grave 10 seconds later, and the owner was told the grave had been broken.
- The owner got a compass pointing to the grave after respawning, and both the compass and the grave disappeared once emptied.

Not tested yet: a server restart with graves still open, a full inventory, the grave limit and a death in the void.
