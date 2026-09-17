# dstreefkerk-skills

Personal Claude Code plugin repo — skills, agents, and commands packaged for portability.

## Plugins

| Plugin | Contents | Category |
|--------|----------|----------|
| `powershell` | skill: `powershell` | development |
| `sentinel` | skills: `codeless-connectors`, `kql-expert`, `sentinel-arm-generator`, `sentinel-use-case-documentor` | security |
| `cyber` | skill: `cyber-impact-statement` | security |
| `threat-modeling` | skills: `threat-modeling`, `threat-modeling-artefacts` — **managed by the publish workflow in the private `threat-modeling-skill` repo; do not hand-edit** | security |
| `tech-researcher` | agents: `research-critic`, `deep-research-specialist`; command: `research` | productivity |
| `reflect` | skill: `reflect` | productivity |
| `productivity` | skills: `slide-notes`, `stream-transcript` | productivity |

## Directory Structure

```
claude-skills/
├── plugins/
│   ├── powershell/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/powershell/
│   │       ├── SKILL.md
│   │       └── resources/
│   ├── sentinel/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/
│   │       ├── codeless-connectors/
│   │       ├── kql-expert/
│   │       ├── sentinel-arm-generator/
│   │       └── sentinel-use-case-documentor/
│   ├── cyber/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/cyber-impact-statement/
│   ├── threat-modeling/                 <- synced from private repo; do not hand-edit
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/
│   │       ├── threat-modeling/
│   │       └── threat-modeling-artefacts/
│   ├── tech-researcher/
│   │   ├── .claude-plugin/plugin.json
│   │   ├── agents/
│   │   │   ├── research-critic.md
│   │   │   └── deep-research-specialist.md
│   │   └── commands/
│   │       └── research.md
│   ├── reflect/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/reflect/
│   └── productivity/
│       ├── .claude-plugin/plugin.json
│       └── skills/
│           ├── slide-notes/
│           └── stream-transcript/
├── .claude-plugin/
│   ├── marketplace.json
│   └── plugin.json
└── CLAUDE.md
```

## Local Testing

```bash
# Test a single plugin
claude --plugin-dir ./plugins/sentinel

# Test all plugins
claude \
  --plugin-dir ./plugins/powershell \
  --plugin-dir ./plugins/sentinel \
  --plugin-dir ./plugins/cyber \
  --plugin-dir ./plugins/tech-researcher \
  --plugin-dir ./plugins/reflect \
  --plugin-dir ./plugins/productivity
```
