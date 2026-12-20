# Carry Baby Animals

Carry Baby Animals is a Minecraft mod that lets players pick up, carry, pet, and safely put down baby animals.

This is a father-daughter project by Tyler and Jasmine, built around the kind of small Minecraft moment that should feel gentle, useful, and a little bit magical.

The mod is built around a simple idea: baby animals stay as real world entities, not inventory items. A carried baby remains attached to the player on the server, so the behavior is visible, multiplayer-safe, and tolerant of clients that do not have the mod installed.

## Requirements

All releases require **Java 25 or newer**. Choose the file for your Minecraft version and loader.

| Carry Baby Animals | Minecraft | Fabric Loader minimum | Fabric API baseline | NeoForge minimum |
| --- | --- | --- | --- | --- |
| 0.3.4 | 26.4.1 | 0.20.1 | 0.170.0+26.4.1 | 26.4.1.4-beta |
| 0.3.3 | 26.3 | 0.19.5 | 0.161.0+26.3 | 26.3.0.8-beta |
| 0.3.1–0.3.2 | 26.2 | 0.19.3 | 0.152.2+26.2 | 26.2.0.6-beta |
| 0.3.0 | 26.1.2 | 0.19.2 | 0.149.0+26.1.2 | 26.1.2.74 |
| 0.1.0–0.2.0 | 26.1.2 | 0.19.2 | 0.149.0+26.1.2 | Not available |

Fabric API is required only for Fabric builds. The API versions shown are the versions each release was built against; use these or newer compatible releases for the same Minecraft version. Newer loader versions must also support the Minecraft version in that row.

**Version 0.1.0 only:** Fabric Permissions API 0.7.0 or newer is also required. It became optional in 0.1.1.

Optional:

- Permission providers are optional, not required. On Fabric, providers integrate through Fabric API's permission API. On NeoForge, providers integrate through NeoForge's built-in permission API.

## Installation

Install Carry Baby Animals on the server to enable the gameplay.

For players and server admins, Carry Baby Animals is server-required and the client mod is highly recommended.

Marketplace environment metadata may list the client as optional because vanilla clients can still join and use the server-side carry behavior.

Players can also install the mod on their clients for the nicer held-in-arms rendering and first-person petting feedback. Players without the mod can still join a modded server and use the carry behavior through the vanilla passenger fallback.

## Features

- Pick up one baby animal at a time by sneak-right-clicking it with empty hands.
- Carry the baby while walking, sprinting, jumping, and swimming.
- Put the baby down again by sneak-right-clicking while carrying with empty hands.
- Nursery Mode refuses dangerous set-downs near lava, fire, damaging blocks, cramped spaces, and unsafe drops.
- Parent Reunion adds cosmetic hearts and a warm action-bar message when a safely set-down baby is returned near a matching adult.
- Server owners can opt into compatible baby animal entity types from other mods by listing full entity IDs in config.
- Pet the carried baby with left-click for heart particles.
- Block normal hand actions while carrying, so carrying feels like it occupies both hands.
- Drop the baby safely if the carry state becomes invalid, including logout, death, dimension changes, growth, or server shutdown.
- Keep a vanilla-compatible fallback by using the passenger system.
- Show a held-in-hands style render on modded clients.

## How To Use

1. Empty both hands.
2. Sneak-right-click a supported baby animal to pick it up.
3. Left-click while carrying to pet the baby.
4. Sneak-right-click again with empty hands to set the baby down.

Pickup and set-down messages use the animal's custom name when it has one, such as `Carrying KittyKat` and `Set down KittyKat`. Unnamed animals use the baby animal type, such as `Carrying baby Pig` and `Set down baby Pig`.

If Nursery Mode refuses a set-down, the baby stays carried and the player sees a playful action-bar message when Nursery Mode messages are enabled.

If Parent Reunion finds a compatible adult after a safe set-down, the baby and adult get heart particles and the player sees a short reunion message when those options are enabled.

Doors and trapdoors can still be used while carrying a baby animal.

## Client Compatibility

The server owns the gameplay state.

Players with the mod installed get the nicer client-side presentation: the normal passenger render is hidden and the baby is drawn near the carrier's hands.

Modded clients also get optional creature polish for carried babies. Tall and bulky babies such as horses, camels, llamas, pandas, and turtles use a safer tucked-side placement so first-person play stays readable. Petting can trigger small client-only reactions for animals such as chickens, rabbits, foxes, pandas, and turtles. After the client has observed a small carried baby for a while, sleepy carry visuals progress from a tucked drowsy pose into a clearer asleep presentation with calmer motion and, where the renderer supports it, a subtle breathing-style cue. These visuals are cosmetic only.

Players without the mod can still connect to a modded server. They see the carried baby through Minecraft's normal passenger rendering, usually above the player. It is less polished, but the animal remains real, visible, and safe.

Carry Baby Animals does not make another mod's custom entity compatible with vanilla clients by itself. If another animal mod requires matching client mods, that requirement still belongs to that mod and server setup.

## Supported Animals

By default, Carry Baby Animals supports the normal passive baby animals that are reasonable to carry, including animals such as cows, pigs, sheep, chickens, goats, rabbits, cats, foxes, horses, donkeys, llamas, camels, pandas, turtles, and wolves.

No modded animal entity is enabled by default. Server owners can opt into compatible baby animal entities from other mods with full entity IDs in `allowedAnimals`, such as `examplemod:duck`.

Tamed animals follow ownership rules. Players can carry their own tamed baby animals by default. Carrying another player's tamed baby animals is disabled unless the server explicitly allows it.

## Configuration

Carry Baby Animals creates this file the first time the server starts:

```text
config/carrybabyanimals.json
```

Default config:

```jsonc
// Supported animal names: cow, pig, sheep, chicken, goat, rabbit, cat, fox, horse, donkey, mule, llama, trader_llama, camel, panda, turtle, wolf, dog
{
  "allowedAnimals": [],
  "blockedAnimals": [],
  "allowCarryingOtherPlayersTamedAnimals": false,
  "pettingCooldownTicks": 20,
  "cozyFeedbackEnabled": true,
  "carriedIdleSoundsEnabled": true,
  "carriedIdleSoundMinTicks": 160,
  "carriedIdleSoundMaxTicks": 360,
  "pettingMessagesEnabled": true,
  "nameAwareMessagesEnabled": true,
  "cozyParticlesEnabled": true,
  "sleepyBabiesEnabled": true,
  "sleepyAfterTicks": 1200,
  "sleepyMessageCooldownTicks": 600,
  "sleepyParticleCooldownTicks": 200,
  "nurseryModeEnabled": true,
  "nurseryBlockLava": true,
  "nurseryBlockFire": true,
  "nurseryBlockCactusAndDamage": true,
  "nurseryBlockSuffocation": true,
  "nurseryBlockDangerousFalls": true,
  "nurseryDangerousFallDistanceBlocks": 4,
  "nurseryMessagesEnabled": true,
  "parentReunionEnabled": true,
  "parentReunionRadiusBlocks": 8,
  "parentReunionCooldownTicks": 100,
  "parentReunionMessagesEnabled": true,
  "parentReunionParticlesEnabled": true
}
```

Options:

- `allowedAnimals`: List of animal names or full entity IDs that are allowed to be carried. Leave this empty to allow the full default supported set. Add full IDs such as `examplemod:duck` to opt into compatible baby animal entities from other mods.
- `blockedAnimals`: List of animal names or full entity IDs to block. This removes animals from either the default supported set or from `allowedAnimals`.
- `allowCarryingOtherPlayersTamedAnimals`: Allows players to carry another player's tamed baby animal when the permission node also allows it. Default: `false`.
- `pettingCooldownTicks`: Cooldown between successful petting effects, in server ticks. Default: `20`, which is about one second. Values of `0` or lower reset to the default.
- `cozyFeedbackEnabled`: Master switch for cosmetic carried-baby feedback. Default: `true`.
- `carriedIdleSoundsEnabled`: Allows occasional carried-baby ambient sounds. Default: `true`.
- `carriedIdleSoundMinTicks`: Minimum delay between carried idle sounds. Default: `160`, which is about eight seconds.
- `carriedIdleSoundMaxTicks`: Maximum delay between carried idle sounds. Default: `360`, which is about eighteen seconds. Values below the minimum are raised to the minimum.
- `pettingMessagesEnabled`: Enables varied petting and sleepy action-bar messages. Default: `true`.
- `nameAwareMessagesEnabled`: Uses a baby's custom name in cozy feedback messages when it has one. Default: `true`.
- `cozyParticlesEnabled`: Enables gentle cosmetic carried-baby feedback particles. Default: `true`.
- `sleepyBabiesEnabled`: Enables sleepy carried-baby moments after a baby has been held for a while. Default: `true`.
- `sleepyAfterTicks`: Minimum carried duration before sleepy moments can start. Default: `1200`, which is about one minute.
- `sleepyMessageCooldownTicks`: Minimum spacing between sleepy action-bar messages for one carried baby. Default: `600`, which is about thirty seconds.
- `sleepyParticleCooldownTicks`: Minimum spacing between sleepy particle effects for one carried baby. Default: `200`, which is about ten seconds.
- `nurseryModeEnabled`: Master switch for refusing unsafe player set-downs. Default: `true`.
- `nurseryBlockLava`: Refuses set-downs in or next to lava. Default: `true`.
- `nurseryBlockFire`: Refuses set-downs on fire, campfires, soul campfires, magma blocks, and similar burning hazards. Default: `true`.
- `nurseryBlockCactusAndDamage`: Refuses set-downs on cactus and other obvious damaging blocks. Default: `true`.
- `nurseryBlockSuffocation`: Refuses cramped set-downs where the baby would collide or suffocate. Default: `true`.
- `nurseryBlockDangerousFalls`: Refuses set-downs over unsafe drops. Default: `true`.
- `nurseryDangerousFallDistanceBlocks`: Drop distance that counts as unsafe for Nursery Mode. Default: `4`.
- `nurseryMessagesEnabled`: Enables playful Nursery Mode refusal action-bar messages. Default: `true`.
- `parentReunionEnabled`: Master switch for cosmetic Parent Reunion feedback after safe player set-downs. Default: `true`.
- `parentReunionRadiusBlocks`: Search radius for a compatible adult near the set-down baby. Default: `8`.
- `parentReunionCooldownTicks`: Minimum spacing between reunion feedback for the same baby or carrier. Default: `100`, which is about five seconds.
- `parentReunionMessagesEnabled`: Enables warm Parent Reunion action-bar messages. Default: `true`.
- `parentReunionParticlesEnabled`: Enables heart particles around the baby and adult. Default: `true`.

Cozy Feedback is cosmetic and server-owned. It uses ordinary Minecraft sounds, particles, and action-bar messages, so vanilla clients can see or hear the feedback without installing the mod.

Nursery Mode is also server-owned and vanilla-client compatible. It validates the server's planned set-down position before the baby is detached. If the spot is unsafe, the carry state remains active and no client-side mod is required for the refusal to work.

Parent Reunion is server-owned, cosmetic, and vanilla-client compatible. It only runs after Nursery Mode allows a deliberate set-down and never moves the baby or adult. Compatible adults are the same animal type, adult, alive, nearby, and in the same loaded server level. Tamed animals only reunite with adults that have the same owner identity.

Client visual config is separate from server gameplay config. Modded clients create:

```text
config/carrybabyanimals-client.json
```

Default client visual config:

```json
{
  "carriedBabyReactionsEnabled": true,
  "largeBabyTuckedPoseEnabled": true,
  "firstPersonLargeBabyVisibilityMode": "LOWERED",
  "sleepyCarryVisualsEnabled": true,
  "animalReactionIntensity": 0.75,
  "disabledCarriedReactionAnimals": []
}
```

Client visual options:

- `carriedBabyReactionsEnabled`: Enables small modded-client-only carried reactions during local feedback moments. Default: `true`.
- `largeBabyTuckedPoseEnabled`: Enables safer tucked-side placement for tall and bulky carried babies. Default: `true`.
- `firstPersonLargeBabyVisibilityMode`: Controls local first-person handling for medium, tall, and bulky babies. Values: `TUCKED`, `LOWERED`, or `HIDE_WHEN_OBSTRUCTING`. Default: `LOWERED`.
- `sleepyCarryVisualsEnabled`: Enables render-only sleepy/asleep presentation for eligible small carried babies after the client has locally observed the carry for a while. Sleepy babies tuck lower, asleep babies settle into calmer motion, and unsafe reaction-specific poses fall back to stillness. Default: `true`.
- `animalReactionIntensity`: Scales cosmetic reaction motion from `0.0` through `1.0`. Default: `0.75`.
- `disabledCarriedReactionAnimals`: Full entity IDs that should use the generic safe fallback instead of a named carried reaction, such as `["minecraft:panda", "examplemod:duck"]`.

These client settings do not add permissions, do not affect pickup or set-down rules, and are never required by vanilla clients.

Fabric clients can change these same client visual settings from ModMenu's Carry Baby Animals config screen when ModMenu is installed. NeoForge clients can change them from NeoForge's built-in Mods screen. Without an in-game config screen, Carry Baby Animals still uses `config/carrybabyanimals-client.json`.

Supported animal names:

```text
cow, pig, sheep, chicken, goat, rabbit, cat, fox, horse, donkey, mule, llama, trader_llama, camel, panda, turtle, wolf, dog
```

Animal name notes:

- `dog` means tamed wolves only.
- `wolf` means wolves generally, with normal tamed ownership rules still applied.
- Full entity IDs such as `examplemod:duck` are accepted in `allowedAnimals` and `blockedAnimals`.
- Unknown names, malformed IDs, and IDs for entity types that are not present on the server are logged and ignored. If an allow list contains only unknown entries, carrying stays restricted instead of accidentally allowing everything.
- Modded entities are never allowed by default. They must be explicitly listed in `allowedAnimals`, and existing carry permission nodes still apply.
- Carrying occupying the player's hands is part of the mod design and is not configurable.

Example: allow only common farm animals:

```jsonc
// Supported animal names: cow, pig, sheep, chicken, goat, rabbit, cat, fox, horse, donkey, mule, llama, trader_llama, camel, panda, turtle, wolf, dog
{
  "allowedAnimals": ["cow", "pig", "sheep", "chicken", "goat"],
  "blockedAnimals": [],
  "allowCarryingOtherPlayersTamedAnimals": false,
  "pettingCooldownTicks": 20,
  "cozyFeedbackEnabled": true,
  "carriedIdleSoundsEnabled": true,
  "carriedIdleSoundMinTicks": 160,
  "carriedIdleSoundMaxTicks": 360,
  "pettingMessagesEnabled": true,
  "nameAwareMessagesEnabled": true,
  "cozyParticlesEnabled": true,
  "sleepyBabiesEnabled": true,
  "sleepyAfterTicks": 1200,
  "sleepyMessageCooldownTicks": 600,
  "sleepyParticleCooldownTicks": 200,
  "nurseryModeEnabled": true,
  "nurseryBlockLava": true,
  "nurseryBlockFire": true,
  "nurseryBlockCactusAndDamage": true,
  "nurseryBlockSuffocation": true,
  "nurseryBlockDangerousFalls": true,
  "nurseryDangerousFallDistanceBlocks": 4,
  "nurseryMessagesEnabled": true,
  "parentReunionEnabled": true,
  "parentReunionRadiusBlocks": 8,
  "parentReunionCooldownTicks": 100,
  "parentReunionMessagesEnabled": true,
  "parentReunionParticlesEnabled": true
}
```

Example: allow cows plus a compatible baby animal entity from another mod:

```jsonc
// Supported animal names: cow, pig, sheep, chicken, goat, rabbit, cat, fox, horse, donkey, mule, llama, trader_llama, camel, panda, turtle, wolf, dog
{
  "allowedAnimals": ["cow", "examplemod:duck"],
  "blockedAnimals": ["turtle"],
  "allowCarryingOtherPlayersTamedAnimals": false,
  "pettingCooldownTicks": 20,
  "cozyFeedbackEnabled": true,
  "carriedIdleSoundsEnabled": true,
  "carriedIdleSoundMinTicks": 160,
  "carriedIdleSoundMaxTicks": 360,
  "pettingMessagesEnabled": true,
  "nameAwareMessagesEnabled": true,
  "cozyParticlesEnabled": true,
  "sleepyBabiesEnabled": true,
  "sleepyAfterTicks": 1200,
  "sleepyMessageCooldownTicks": 600,
  "sleepyParticleCooldownTicks": 200,
  "nurseryModeEnabled": true,
  "nurseryBlockLava": true,
  "nurseryBlockFire": true,
  "nurseryBlockCactusAndDamage": true,
  "nurseryBlockSuffocation": true,
  "nurseryBlockDangerousFalls": true,
  "nurseryDangerousFallDistanceBlocks": 4,
  "nurseryMessagesEnabled": true,
  "parentReunionEnabled": true,
  "parentReunionRadiusBlocks": 8,
  "parentReunionCooldownTicks": 100,
  "parentReunionMessagesEnabled": true,
  "parentReunionParticlesEnabled": true
}
```

Example: allow the default set except turtles and pandas:

```jsonc
// Supported animal names: cow, pig, sheep, chicken, goat, rabbit, cat, fox, horse, donkey, mule, llama, trader_llama, camel, panda, turtle, wolf, dog
{
  "allowedAnimals": [],
  "blockedAnimals": ["turtle", "panda"],
  "allowCarryingOtherPlayersTamedAnimals": false,
  "pettingCooldownTicks": 20,
  "cozyFeedbackEnabled": true,
  "carriedIdleSoundsEnabled": true,
  "carriedIdleSoundMinTicks": 160,
  "carriedIdleSoundMaxTicks": 360,
  "pettingMessagesEnabled": true,
  "nameAwareMessagesEnabled": true,
  "cozyParticlesEnabled": true,
  "sleepyBabiesEnabled": true,
  "sleepyAfterTicks": 1200,
  "sleepyMessageCooldownTicks": 600,
  "sleepyParticleCooldownTicks": 200,
  "nurseryModeEnabled": true,
  "nurseryBlockLava": true,
  "nurseryBlockFire": true,
  "nurseryBlockCactusAndDamage": true,
  "nurseryBlockSuffocation": true,
  "nurseryBlockDangerousFalls": true,
  "nurseryDangerousFallDistanceBlocks": 4,
  "nurseryMessagesEnabled": true,
  "parentReunionEnabled": true,
  "parentReunionRadiusBlocks": 8,
  "parentReunionCooldownTicks": 100,
  "parentReunionMessagesEnabled": true,
  "parentReunionParticlesEnabled": true
}
```

Example: allow trusted servers to carry other players' tamed babies and slow petting feedback:

```jsonc
// Supported animal names: cow, pig, sheep, chicken, goat, rabbit, cat, fox, horse, donkey, mule, llama, trader_llama, camel, panda, turtle, wolf, dog
{
  "allowedAnimals": [],
  "blockedAnimals": [],
  "allowCarryingOtherPlayersTamedAnimals": true,
  "pettingCooldownTicks": 60,
  "cozyFeedbackEnabled": true,
  "carriedIdleSoundsEnabled": true,
  "carriedIdleSoundMinTicks": 160,
  "carriedIdleSoundMaxTicks": 360,
  "pettingMessagesEnabled": true,
  "nameAwareMessagesEnabled": true,
  "cozyParticlesEnabled": true,
  "sleepyBabiesEnabled": true,
  "sleepyAfterTicks": 1200,
  "sleepyMessageCooldownTicks": 600,
  "sleepyParticleCooldownTicks": 200,
  "nurseryModeEnabled": true,
  "nurseryBlockLava": true,
  "nurseryBlockFire": true,
  "nurseryBlockCactusAndDamage": true,
  "nurseryBlockSuffocation": true,
  "nurseryBlockDangerousFalls": true,
  "nurseryDangerousFallDistanceBlocks": 4,
  "nurseryMessagesEnabled": true,
  "parentReunionEnabled": true,
  "parentReunionRadiusBlocks": 8,
  "parentReunionCooldownTicks": 100,
  "parentReunionMessagesEnabled": true,
  "parentReunionParticlesEnabled": true
}
```

## Permissions

Carry Baby Animals can integrate with loader permission providers, but a permission provider is not required. Fabric servers use Fabric API's permission API. NeoForge servers use NeoForge's built-in permission API.

If a loader permission provider is active:

- `carrybabyanimals.nursery.bypass` defaults to disabled unless a permission provider explicitly grants it.
- All other Carry Baby Animals permissions delegate to your permission provider and use the defaults listed below when the provider has no explicit rule.

If no loader permission provider is active:

- All players can carry untamed baby animals.
- Players can carry their own tamed baby animals.
- Players cannot carry another player's tamed baby animals.
- The reserved reload permission falls back to vanilla game-master command permission when exposed.
- The Nursery Mode bypass permission falls back to vanilla game-master command permission on Fabric. On NeoForge, it is granted only through the loader permission provider.

Permission nodes:

```text
carrybabyanimals.carry
carrybabyanimals.carry.tamed
carrybabyanimals.carry.others_tamed
carrybabyanimals.nursery.bypass
carrybabyanimals.reload
```

Default behavior:

- `carrybabyanimals.carry`: allowed by default.
- `carrybabyanimals.carry.tamed`: allowed by default for the player's own tamed baby animals.
- `carrybabyanimals.carry.others_tamed`: denied by default.
- `carrybabyanimals.nursery.bypass`: defaults to disabled with a loader permission provider active. Without a provider, Fabric falls back to vanilla game-master command permission, while NeoForge requires an explicit provider grant.
- `carrybabyanimals.reload`: reserved for reload support and defaults to vanilla game-master command permission when exposed.
