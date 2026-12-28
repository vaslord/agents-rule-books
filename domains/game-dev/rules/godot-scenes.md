# Godot scene boundaries

- Make a node a child when it should leave the scene along with its parent. Give independently managed nodes a separate place in the tree. [Godot][scenes]
- Let a common parent connect reusable scenes and supply their dependencies. For example, a level can pass a target to an enemy without requiring the enemy to know the level layout. [Godot][scenes]

Sources reviewed 2026-12-28.

[scenes]: https://docs.godotengine.org/en/stable/tutorials/best_practices/scene_organization.html
