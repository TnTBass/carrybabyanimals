# Agent Notes for Common Code

This source root is loader-neutral CarryBabyAnimals code.

- Do not import Fabric, ModMenu, Fabric Permissions API, NeoForge, or future loader APIs here.
- Keep loader interfaces with the feature that uses them. Follow `network.CarryNetworkSender` and `permissions.CarryPermissions.PermissionResolver` for networking and permissions.
- Common code may use Minecraft classes only when the behavior is loader-neutral for the target Minecraft version.
- Payload semantics, config parsing, carry behavior, permissions defaults, ModStatus display rules, and testable render math belong here.
