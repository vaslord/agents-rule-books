# Game development skills

[GodotPrompter v1.19.0](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills) by [Jan Mesarč](https://github.com/jame581) provides 60 optional workflows for Godot 4.3–4.8. Prefix each name with `game-dev/` when selecting skills. For example, use `--skill game-dev/player-controller` for movement. Check the project's engine version and scripting language before following an example.

The installer fetches each selected directory with its reference files. It skips unrelated skills, plugin hooks and agent definitions. Select related workflows separately if needed. Install Godot, export templates, .NET, platform SDKs and addons separately when the task needs them. Use a matching addon release for the project's engine version. Local guidance works offline. A live API, multiplayer host or store release may need network access and credentials.

At runtime, `godot-mentor` and `godot-brainstorming` can save preferences under `~/.godot-prompter/state/`. Review project instruction edits separately. [Upstream behavior](https://github.com/jame581/GodotPrompter/blob/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/SECURITY.md).

Catalog reviewed 2026-12-28. The [manifest](skills.json) lists the pinned sources and required files.

## Planning and project setup

| Skill | When to use it |
| --- | --- |
| [using-godot-prompter](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/using-godot-prompter) | Choose a GodotPrompter workflow and check how the agent discovers skills. |
| [godot-project-setup](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/godot-project-setup) | Start a Godot 4 project with folders, input actions and autoloads. |
| [godot-grill](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/godot-grill) | Resolve open design decisions before implementing a game system. |
| [godot-brainstorming](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/godot-brainstorming) | Plan a feature, its scene tree and implementation tasks. |
| [godot-mentor](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/godot-mentor) | Teach Godot concepts while building a feature. |

## Architecture and programming

| Skill | When to use it |
| --- | --- |
| [scene-organization](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/scene-organization) | Split scenes, compose nodes and define ownership. |
| [component-system](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/component-system) | Extract reusable behaviors into node components. |
| [dependency-injection](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/dependency-injection) | Choose how scenes receive collaborators and resources. |
| [event-bus](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/event-bus) | Route events between otherwise independent nodes. |
| [state-machine](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/state-machine) | Model explicit states and transitions. |
| [resource-pattern](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/resource-pattern) | Define custom Resources for game data. |
| [gdscript-patterns](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/gdscript-patterns) | Write typed GDScript with exports, signals and coroutines. |
| [gdscript-advanced](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/gdscript-advanced) | Optimize GDScript and work with editor tools and metaprogramming. |
| [csharp-godot](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/csharp-godot) | Set up Godot .NET or connect C# and GDScript. |
| [csharp-signals](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/csharp-signals) | Declare, emit and await Godot signals in C#. |
| [multithreading](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/multithreading) | Move expensive work off the main thread. |
| [gdextension](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/gdextension) | Build native Godot extensions in C++ or Rust. |
| [addon-development](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/addon-development) | Build editor plugins and tool scripts. |

## Gameplay

| Skill | When to use it |
| --- | --- |
| [math-essentials](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/math-essentials) | Work with vectors, transforms and interpolation. |
| [input-handling](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/input-handling) | Map actions and process keyboard, controller and touch input. |
| [player-controller](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/player-controller) | Implement 2D or 3D player movement. |
| [physics-system](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/physics-system) | Configure bodies, collisions, raycasts and physics interpolation. |
| [ai-navigation](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/ai-navigation) | Implement pathfinding, steering and avoidance. |
| [ability-system](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/ability-system) | Model abilities, costs, cooldowns and effects. |
| [inventory-system](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/inventory-system) | Implement items, stacks and inventory transactions. |
| [dialogue-system](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/dialogue-system) | Build a dialogue system without a third-party addon. |
| [procedural-generation](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/procedural-generation) | Generate levels or terrain using noise and seeded randomness. |
| [save-load](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/save-load) | Persist game state and handle save format changes. |

## Graphics, animation and sound

| Skill | When to use it |
| --- | --- |
| [2d-essentials](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/2d-essentials) | Build 2D maps, parallax, lighting and canvas layers. |
| [3d-essentials](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/3d-essentials) | Set up meshes, materials, lights and 3D environments. |
| [assets-pipeline](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/assets-pipeline) | Configure imports for textures, models and other assets. |
| [camera-system](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/camera-system) | Implement camera follow, smoothing and shake. |
| [animation-system](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/animation-system) | Coordinate AnimationPlayer clips and AnimationTree states. |
| [tween-animation](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/tween-animation) | Animate properties using tweens and callbacks. |
| [rendering-pipeline](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/rendering-pipeline) | Select a renderer and plan lighting and frame budgets. |
| [shader-basics](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/shader-basics) | Write spatial, canvas or visual shaders. |
| [particles-vfx](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/particles-vfx) | Configure 2D and 3D particle effects. |
| [audio-system](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/audio-system) | Route audio buses and control playback and mixing. |

## Interface and localization

| Skill | When to use it |
| --- | --- |
| [godot-ui](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/godot-ui) | Build menus and interfaces with Control nodes and themes. |
| [hud-system](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/hud-system) | Show health, scores and other in-game indicators. |
| [responsive-ui](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/responsive-ui) | Adapt layout and scaling to different resolutions. |
| [localization](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/localization) | Translate strings and handle locale changes. |

## Networking and deployment

| Skill | When to use it |
| --- | --- |
| [multiplayer-basics](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/multiplayer-basics) | Set up multiplayer peers, RPCs and authority. |
| [multiplayer-sync](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/multiplayer-sync) | Replicate state and handle latency and interpolation. |
| [dedicated-server](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/dedicated-server) | Build and run a headless game server. |
| [web-services](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/web-services) | Connect a Godot client to HTTP APIs or WebSockets. |
| [export-pipeline](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/export-pipeline) | Configure export presets and distribute game builds. |
| [web-export](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/web-export) | Export a Godot game for the browser and configure hosting. |
| [mobile-development](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/mobile-development) | Prepare Android and iOS builds, permissions and lifecycle handling. |
| [xr-development](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/xr-development) | Build VR or AR interactions with OpenXR. |

## Testing and maintenance

| Skill | When to use it |
| --- | --- |
| [godot-code-review](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/godot-code-review) | Review GDScript or C# for Godot-specific issues. |
| [godot-debugging](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/godot-debugging) | Diagnose script errors and inspect the running scene. |
| [godot-optimization](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/godot-optimization) | Profile frame time, draw calls, physics and memory. |
| [godot-testing](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/godot-testing) | Write and run GUT or gdUnit4 tests. |

## Third-party addons

| Skill | When to use it |
| --- | --- |
| [beehave](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/beehave) | Build GDScript behavior trees with Beehave. |
| [dialogue-manager](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/dialogue-manager) | Author dialogue files with Dialogue Manager. |
| [limboai](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/limboai) | Combine behavior trees and hierarchical state machines with LimboAI. |
| [phantom-camera](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/phantom-camera) | Set up camera rigs and transitions with Phantom Camera. |
| [popochiu](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/popochiu) | Build a point-and-click adventure using Popochiu. |
| [terrain3d](https://github.com/jame581/GodotPrompter/tree/c44b1fef14b518d203d1ac6fb47d3d6b0e97dd3b/skills/terrain3d) | Sculpt and query terrain with Terrain3D. |
