# Universal Graves for Calcite (unofficial port)

> [!IMPORTANT]
> **This is an unofficial port of [Universal Graves](https://github.com/Patbox/UniversalGraves), the Fabric mod by Patbox and contributors, to the [Calcite](https://github.com/ellipog/calcite) server, written as a Calx WASM plugin.** The original is Fabric-only and server-side. It is licensed under [GNU LGPL v3.0](https://github.com/Patbox/UniversalGraves/blob/main/LICENSE). This port reimplements a subset of its behavior (see below). It bundles no upstream code or assets, and Patbox has not endorsed it. For the original mod, use [Modrinth](https://modrinth.com/mod/universal-graves) or its GitHub releases.

On death, eligible inventory and equipment drops go into a private saved record at the death block. XP stays vanilla. No client mod, Fabric loader, external database, or network service is needed.

- Use **/graves** to list your world names, coordinates and remaining stack counts.
- Use **/grave** within five blocks of the block center in the same world to claim the oldest matching grave. Only your own records are accessible.
- Make room and repeat if needed. Each stack uses one empty hotbar or main inventory slot. Items retain their NBT; nothing merges, overwrites equipped gear or spills onto the ground.

## Build and install

> [!NOTE]
> Until the hooks this port needs are merged upstream, build Calcite from the [`plugin-death-and-merchant-hooks`](https://github.com/Nailington/calcite/tree/plugin-death-and-merchant-hooks) branch.

Use sibling checkouts of this repository and Calcite. The SDK path in `calx.toml` is `../calcite/plugins/sdk`. Both the SDK and running server must support mutable **player_death (event 53)**; API version 1.0 alone is not sufficient. This project does not patch the server.

With Calx and LLVM's `wasm-ld` on PATH, run from this folder:

```sh
calx fmt --check universal_graves.calx
calx build --target wasm32 universal_graves.calx
```

Copy **universal_graves.wasm** and **universal_graves.toml** together into the server's `plugins/` directory, merge this grant into `plugins/capabilities.toml`, and restart:

```toml
[plugins.universal_graves]
grant = ["commands", "events", "persistence", "world_write"]
```
 The player permission `universal_graves.use` controls capture and retrieval; keep it enabled until existing graves have been emptied.

## Storage and limits

The late event handler saves the complete item compounds via Calcite's player-owned saved data and clears only the event's drops. Claims stage inventory and saved-record writes in the same callback. Errors propagate to the host so it can discard pending changes. Durability and crash consistency depend on Calcite's journal and world saves. Back up the world and plugin data together. Avoid other handlers that replace the same death drops.

At 16 outstanding graves, further deaths drop normally. Empty drops, keepInventory, vanishing items and separate loot tables do not create stored items. Large records are subject to host budgets. There is no physical marker, expiry, automatic equipment restoration, remote rescue or administrative recovery. Inaccessible locations (including void deaths) or renamed worlds may strand graves. Recover items before removing the plugin.

## Verification

Built with Calx nightly 202612160808. A Node WebAssembly smoke check with mocked Calcite imports exercised subscription, clearing drops, distance rejection, partial recovery, full inventory and repeated claims. This does not verify the live host.

On a disposable server, test with two players:

1. Die with named, enchanted and ordinary items. Check vanilla XP, no duplicate ground drops, and the owner's /graves listing.
2. Try claiming with the other player, from far away and in another dimension. Confirm nothing moves.
3. Free one slot nearby and claim. Restart the server, free more slots and finish. Check counts and components, then repeat /grave to rule out duplication.
4. Test multiple deaths, keepInventory, vanishing, permission denial and the 16-grave cap. Verify failed writes roll back before using a production world.
