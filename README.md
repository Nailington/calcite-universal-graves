# Universal Graves for Calcite (unofficial port)

> [!IMPORTANT]
> This is an unofficial port of [Universal Graves](https://github.com/Patbox/UniversalGraves), a server-side Fabric mod by Patbox and contributors, to the [Calcite](https://github.com/ellipog/calcite) Minecraft server. The original is Fabric-only and licensed under the [GNU LGPL v3.0](https://github.com/Patbox/UniversalGraves/blob/main/LICENSE). This plugin is written in Calx, compiled to WebAssembly, and covers only part of the original's features (see Differences). It contains no upstream code or assets, and Patbox hasn't endorsed it. For the original mod, see [Modrinth](https://modrinth.com/mod/universal-graves) or its GitHub releases.

When you die, the items you would have dropped are saved in a grave at the spot where you died. Players don't need a client mod, and the server needs no external database.

- `/graves` lists your graves in the world you're in, with coordinates, how many stacks are left and how long they're protected.
- `/grave` opens the nearest grave within five blocks that you're allowed to take from.

The loot rules follow the original's defaults. Only the owner can take items from a grave for the first 15 minutes of server time. After that anyone can, so a grave left too long can be looted by other players. A player who tries too early is told whose grave it is and how many seconds of protection are left. Graves never expire on their own.

Each stack goes into an empty slot in your hotbar or main inventory, with all its enchantments, names and other data intact. If you run out of room, the rest stays in the grave: clear some space and run `/grave` again. Items never merge into existing stacks, replace armor you're wearing or fall on the ground.

## Settings

`plugins/universal_graves/config.toml`, read when the server starts:

```toml
# Seconds of server time that only the owner may open a grave, or -1 to protect it forever.
non_owner_protection_time = 900
# Graves a player can have in one world before new deaths drop items normally. -1 for no limit.
max_graves_per_player = 16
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
grant = ["commands", "events", "persistence", "world_write"]
```

The `universal_graves.use` permission controls who gets graves and who can open them.

Upgrading from 0.1: 0.1 kept graves in each player's own record. 0.2 moves them into the world's grave list the first time their owner runs `/grave` or `/graves` in that world, and their protection starts again from that moment.

## Differences from the original

- There's no grave block, hologram or menu. You use `/grave` and `/graves` instead of clicking a grave.
- Experience isn't stored in the grave and drops the normal vanilla way, because Calcite's plugin API can't give a player experience yet.
- No grave compass, no grave expiry or `breaking_time`, no paying to unlock, no remote unlocking and no admin commands.
- Items from separate loot tables aren't saved, Curse of Vanishing items still vanish, and no grave is made with keepInventory on.
- If you die somewhere you can't get back to, such as the void, that grave is stuck. Claim your items before you remove the plugin.

The plugin saves graves in Calcite's per-world plugin storage. A claim moves items into your inventory and updates the grave in one step, and if anything fails Calcite drops both changes. Whether a grave survives a crash depends on Calcite's journal and world saves, so back up the world and the plugin data together. Don't run another plugin that also rewrites death drops.

## What I tested

On a live Calcite server with two players and a 30-second protection time, then the same steps on a Fabric 26.4 server running Universal Graves 3.14.0 with `universal_graves:protection_time` set to 30:

| Case | Original on Fabric | This port on Calcite |
| --- | --- | --- |
| Owner dies with items | Grave made, nothing on the ground | Grave made, nothing on the ground |
| Another player opens it within 30 seconds | Refused, "Protected for 5s" | Refused, "protected for 26 more seconds" |
| Owner opens it within 30 seconds | Not tested | Recovers the items |
| Another player opens it after 30 seconds | Opens and can take the items | Recovers the owner's items |
| Named sword and diamonds | Not tested | Returned with the name intact |

Not tested yet: a server restart with graves still open, a full inventory, and the per-player limit.
