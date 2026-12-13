# Skills

Agent skills. Each folder in `skills/` is one skill, described by its `SKILL.md`.

| Skill | What it's for |
|---|---|
| `apple-hig` | Designing and reviewing macOS UI against Apple's Human Interface Guidelines |
| `extract-prose` | Making writing match a target style instead of sounding like an LLM |
| `gc-design-system` | Building and reviewing UI with the GC Design System (GCDS) |
| `modal-gpu` | Running GPU jobs on Modal cheaply: GPU choice, images, Volumes, cost ledgers, idle billing |
| `react-mapping` | Building maps in React with MapLibre GL JS and react-map-gl |

Skill descriptions should be max 1k characters, skills should be relatively agnostic to the workspace they're being pulled into, i.e, `gc-design-system` shouldn't need to make reference to the workspace that it's being utilized in, `modal-gpu` doesn't need to know about environments, actual research, serving engines, models, etc.

## Use

Copy a skill folder into your agent's skills directory.

## Licence

[MIT](LICENSE). Some skills summarise third-party documentation (Apple's HIG, GCDS, MapLibre, Modal); those
works belong to their owners.
