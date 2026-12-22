# Universal Graves for Calcite (unofficial port)

> [!IMPORTANT]
> This is an unofficial Calcite port of [Universal Graves](https://github.com/Patbox/UniversalGraves), the server-side Fabric mod by Patbox and contributors. The port runs as a Calx WebAssembly plugin. Patbox hasn't endorsed it. For the original Fabric mod, see [Modrinth](https://modrinth.com/mod/universal-graves).

Players don't need a client mod, and the server needs no external database.

## How it works

When you die, a grave appears near where you died and your items go into it instead of onto the ground. You're told `Created grave at x, y, z (Overworld)`. Like the original, the grave is a barrier block with your head and a few lines of text above it:

```
Grave of Steve
Items: 3 XP: 0
Protected for 14m32s
```

When you respawn you get a compass named "Grave of Steve" that points to it. The compass disappears once the grave is gone.

Right-click your grave to open its menu, a 5-row screen with 36 item slots and a bottom bar: an info sign, Remove Protection (or Break Grave once unprotected, both with a 5-second confirm click), Take All Items and page buttons. Left-click or shift-left-click an item to move the stack into an empty inventory slot, or sneak-click the grave to take everything at once. Armor and other equippable items go back on if that slot is free, and everything else goes into empty inventory slots. Whatever doesn't fit stays in the grave, and the grave disappears once it's empty.

For the first 15 minutes of server time, only you can open your grave. Other players who click it get nothing. When protection ends you're told `Your grave at x, y, z (Overworld) containing 3 item(s) is no longer protected!`, the head turns into a skeleton skull, and anyone can open it and take the items. If someone else empties or breaks your grave, you're told it `has been broken!`.

You can end the protection early with the menu's Remove Protection button or by running `/graves unprotect <number>`. Either warns `You can't reverse this action!`; click or run it again within 5 seconds to confirm, and other players can loot the grave straight away.

- `/graves` lists your graves in the world you're in, numbered, with their position, item count and protection time.
- `/graves all` lists everyone's graves, for operators, like the original's `/graves all`.
- Creative operators can open any grave, as with the original's `universal_graves.can_open_others`.

Graves save the XP represented by your level and progress bar, not the capped vanilla death drop. Taking the first item or using Take All returns that XP once, on top of any XP earned since respawning. Older graves retain only the amount originally saved. With no dropped items and no dropped XP, the plugin skips grave creation to avoid duplicating XP with `keepInventory`. This also skips a level-zero death with only a partial bar and no items.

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

## License

The Calcite port and the original Fabric mod both use the GNU Lesser General Public License, version 3 only (`LGPL-3.0-only`). See [LICENSE](LICENSE), the incorporated [GPLv3 terms](COPYING) and [NOTICE](NOTICE) for credits and changes.

Each [release](https://github.com/Nailington/calcite-universal-graves/releases) includes a `universal-graves-<tag>-source.zip` with the matching plugin source, build instructions and license notices. Use the README in that archive when building an older version.

## Build

> [!NOTE]
> Requires upstream Calcite plugin API 1.6 or newer for `player_experience`. Built against upstream `29696a930` (SDK 1.7). No fork is required.

You need that Calcite checkout next to this one at `../calcite`, a [Calx](https://calxlang.com) nightly and LLVM's `wasm-ld` on your PATH. On Windows the Calx toolchain ships `ld.lld.exe` but not `wasm-ld`; copying `ld.lld.exe` to `wasm-ld.exe` somewhere on your PATH works.

For v0.6.0, run these commands from the plugin directory if you don't already have the matching SDK at `../calcite`:

```sh
git clone https://github.com/ellipog/calcite.git ../calcite
git -C ../calcite checkout --detach 29696a930bed21ba614c9f29d88fec2ebcaa7237
```

```sh
calx fmt --check universal_graves.calx
calx build --target wasm32 --release universal_graves.calx
```

Or download `universal_graves.wasm` and `universal_graves.toml` from the [releases page](https://github.com/Nailington/calcite-universal-graves/releases).

## Releases

Pushes and pull requests build the WASM and directory bundle. To release, update the version in both manifests and push the matching tag, for example `v0.6.1`. GitHub Actions publishes the files and checksums, then submits the same `.calcite` file to the [Studio project](https://calcitemc.com/plugins/studio/project?id=universal_graves) for review.

The publisher needs a Creator Studio key stored as the GitHub environment secret `studio / CALCITE_CREATOR_KEY`. Only the submission step receives it. To retry an existing GitHub release, run **Submit Graves to Studio** from main with its tag. The workflow won't replace an existing Studio version.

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

- No death message line. Calcite doesn't pass the death message to plugins, so the grave's second line ("Steve was slain by Zombie") is left out.

And a few smaller ones:

- `/graves` lists your graves in chat rather than in a menu.
- The original's teleport, fetch, unlock-cost and admin "modify" actions in its menus aren't there.
- Only the grave's owner can run `/graves unprotect`; in the original, a creative operator with access could press the button too.
- Graves are shown to players within 64 blocks, and their text updates once a second.
- Items from separate loot tables aren't saved, Curse of Vanishing items still vanish, and no grave is made with keepInventory on, all as in the original.

The plugin saves graves in Calcite's per-world plugin storage. Back up the world and the plugin data together. Don't run another plugin that also rewrites death drops.

## Verification

Version 0.5.0 passed a WASM load and event-registration check against a mock host. The live tests below used the previous fork-based menu implementation. Retest item transfers, full inventories, two simultaneous viewers and menu closure before deploying the upstream port.

### Earlier live tests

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
