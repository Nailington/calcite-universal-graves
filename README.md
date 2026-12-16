# Universal Graves for Calcite (unofficial port)

> [!IMPORTANT]
> This is an unofficial port of [Universal Graves](https://github.com/Patbox/UniversalGraves), a server-side Fabric mod by Patbox and contributors, to the [Calcite](https://github.com/ellipog/calcite) Minecraft server. The original is Fabric-only and licensed under the [GNU LGPL v3.0](https://github.com/Patbox/UniversalGraves/blob/main/LICENSE). This plugin is written in Calx, compiled to WebAssembly, and covers only part of the original's features (see Limits). It contains no upstream code or assets, and Patbox hasn't endorsed it. For the original mod, see [Modrinth](https://modrinth.com/mod/universal-graves) or its GitHub releases.

When you die, the items you would have dropped are saved in a private grave at the spot where you died. Experience still drops the vanilla way. Players don't need a client mod, and the server needs no external database.

- `/graves` lists your graves with their world, coordinates and how many stacks are left in each.
- `/grave` claims your oldest grave within five blocks of you in the same world. Nobody else can open your graves.

Each stack goes into an empty slot in your hotbar or main inventory, with all its enchantments, names and other data intact. If you run out of room, the rest stays in the grave: clear some space and run `/grave` again. Items never merge into existing stacks, replace armor you're wearing or fall on the ground.

## Build

> [!NOTE]
> This plugin needs a Calcite plugin event that isn't merged upstream yet. Until it is, build Calcite from the [`plugin-death-and-merchant-hooks`](https://github.com/Nailington/calcite/tree/plugin-death-and-merchant-hooks) branch. Both the server and the SDK you build against need the `player_death` event (event 53).

You need that Calcite checkout next to this one at `../calcite`, a [Calx](https://calxlang.com) nightly and LLVM's `wasm-ld` on your PATH. On Windows the Calx toolchain ships `ld.lld.exe` but not `wasm-ld`; copying `ld.lld.exe` to `wasm-ld.exe` somewhere on your PATH works.

```sh
calx fmt --check universal_graves.calx
calx build --target wasm32 universal_graves.calx
```

Or download `universal_graves.wasm` and `universal_graves.toml` from the [releases page](https://github.com/Nailington/calcite-universal-graves/releases).

## Install

Copy `universal_graves.wasm` and `universal_graves.toml` into the server's `plugins/` folder, add this to `plugins/capabilities.toml` and restart:

```toml
[plugins.universal_graves]
grant = ["commands", "events", "persistence", "world_write"]
```

The `universal_graves.use` permission controls who gets graves and who can claim them. If you take it away while graves still hold items, their owners can't get those items back, so empty the graves first.

## Limits

The plugin handles the death event after other plugins, saves each item with all its data in Calcite's per-player plugin storage, then removes those items from the death drops. A claim moves items into your inventory and updates the saved grave in a single step. If anything fails, Calcite throws away both changes. Whether a grave survives a crash depends on Calcite's journal and world saves, so back up the world and the plugin data together. Don't run another plugin that also rewrites death drops.

You can have up to 16 graves with items in them. After that, you drop your items normally when you die. No grave is made with keepInventory on, or when you had nothing to drop. Curse of Vanishing items still vanish, and loot from separate loot tables isn't saved. Calcite limits how much data one plugin call can write, which caps very large graves.

The original mod has features this port lacks: a grave block or marker you can see, graves expiring, putting armor back on automatically, rescuing items from the void, and admin commands. If you die somewhere you can't reach again, or someone renames the world, that grave is stuck. Claim your items before you remove the plugin.

## Testing

I built it with Calx nightly 202612160808. I ran it in Node.js with stand-in Calcite functions to check death capture, the distance limit, partial claims with a full inventory and repeated claims. That doesn't prove it works on a live server.

To test on a throwaway server with two players:

1. Die carrying named, enchanted and ordinary items. Check that XP drops normally, no items land on the ground and `/graves` lists the grave.
2. Have the other player try to claim it, then try yourself from far away and from another dimension. Nothing should move.
3. Leave one free slot and claim. Restart the server, free more slots and claim the rest. Check counts and enchantments, then run `/grave` again to make sure nothing duplicated.
4. Try several deaths in a row, keepInventory, Curse of Vanishing, a player without the permission and hitting the 16-grave cap. Make sure a failed claim leaves both inventory and grave unchanged before you use this on a world you care about.
