# Agent_Autonomous

<<<<<<< HEAD
Agente IA Autónomo con patrón Plan-And-Act, inspirado en OpenHands, Claude Code y otros agentes de IA.

## Arquitectura

```
+------------------------------------------------------------+
|                    Agent Loop                               |
|                                                             |
|   +----------+    +----------+    +-----------+              |
|   | Planner  |--> | Executor |--> |  Critic  |              |
|   |(decompose)   |(execute) |   |(verify) |              |
|   +----------+    +----------+    +-----------+              |
|        |                                  |                  |
|        |<------------------------------- |                  |
|        |      (observations)             |                  |
+------------------------------------------------------------+
```

## Características

- **Patrón Plan-And-Act**: Descomponer goals en pasos, ejecutar, verificar resultados
- **Replanificación Dinámica**: En caso de error, replanificar desde las observaciones
- **Memoria basada en Eventos**: Historial persistente de sesión
- **Multi-Provider**: OpenRouter, Anthropic, Ollama
- **Herramientas**: shell, read, write, grep, find, browse, search
- **Skills**: git, test, lint, format, build

## Instalación

```bash
pip install -r requirements.txt
# o
uv sync
```

## Uso
=======
Autonomous AI Agent with Plan-And-Act pattern, inspired by OpenHands, Claude Code, and other AI agents.

## Architecture

```
┌────────────────────────────────────────────────────┐
│                  Agent Loop                        │
│                                                    │
│  ┌──────────┐    ┌──────────┐    ┌────────────┐    │
│  │ Planner │───▶│ Executor│───▶│  Critic  │    │
│  │(decompose)   │(execute) │   │(verify)  │    │
│  └──────────┘    └──────────┘    └────────────┘    │
│       │                                  │           │
│       │◀─────────────────────────────── │           │
│       │       (observations)           │           │
└────────────────────────────────────────────────────┘
```

## Features

- **Plan-And-Act Pattern**: Decompose goals, execute steps, verify results
- **Dynamic Replanning**: On failure, replan from observations
- **Event-Sourced Memory**: Persistent session history
- **Multi-Provider**: OpenRouter, Anthropic, Ollama
- **Tools**: shell, read, write, grep, find, browse, search
- **Skills**: git, test, lint, format, build

## Installation

```bash
pip install -e .
# or
uv sync
```

## Usage
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95

### CLI

```bash
<<<<<<< HEAD
# Modo interactivo
python -m src.cli

# Goal único
python -m src.cli "list files in current directory"

# Con opciones
python -m src.cli "debug error" --provider openrouter --model haiku -v
```

### API Python
=======
# Interactive mode
python -m src.cli

# Single goal
python -m src.cli "list files in current directory"

# With options
python -m src.cli "debug error" --provider openrouter --model haiku -v
```

### Python API
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95

```python
from src import Agent, get_provider

<<<<<<< HEAD
# Crear agente
=======
# Create agent
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
agent = Agent(
    provider=get_provider("openrouter"),
    verbose=True
)

<<<<<<< HEAD
# Ejecutar goal
=======
# Run goal
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
result = agent.run("create a hello world file")
print(result)
```

<<<<<<< HEAD
## Herramientas Disponibles

| Herramienta | Descripción |
|------------|-------------|
| shell | Ejecutar comando de shell |
| read | Leer archivo |
| write | Escribir archivo |
| ls | Listar directorio |
| grep | Buscar patrón en archivos |
| find | Encontrar archivos por patrón |
| mkdir | Crear directorio |
| rm | Eliminar archivo/directorio |
| copy | Copiar archivo/directorio |
| browse | Obtener URL |
| search_web | Buscar en la web |

## Configuración

```bash
# Variables de entorno
export OPENROUTER_API_KEY=tu_clave
export ANTHROPIC_API_KEY=tu_clave
=======
## Available Tools

| Tool | Description |
|------|------------|
| shell | Execute shell command |
| read | Read file |
| write | Write file |
| ls | List directory |
| grep | Search pattern |
| find | Find files |
| mkdir | Create directory |
| rm | Remove file/dir |
| copy | Copy file/dir |
| browse | Fetch URL |
| search_web | Web search |

## Configuration

```bash
# Environment variables
export OPENROUTER_API_KEY=your_key
export ANTHROPIC_API_KEY=your_key  
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
export LLM_PROVIDER=openrouter
export AGENT_MEMORY_PATH=.agent_memory
```

<<<<<<< HEAD
## Historial de Sesión

Sesiones almacenadas en `.agent_memory/{session_id}.jsonl`:
=======
## Session History

Sessions stored in `.agent_memory/{session_id}.jsonl`:
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95

```json
{"timestamp":"2024-01-01T10:00:00","event":"Step 1: shell = OK"}
{"timestamp":"2024-01-01T10:00:01","event":"Step 2: read = contents"}
```

<<<<<<< HEAD
## Proyectos Similares
=======
## Similar Projects
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95

- [OpenHands](https://github.com/All-Hands/OpenHands)
- [Claude Code](https://github.com/anthropics/claude-code)
- [OpenClaw](https://github.com/anthropics/claude-code)

<<<<<<< HEAD
## Licencia
=======
## License
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95

MIT