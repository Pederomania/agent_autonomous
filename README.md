# agent_autonomous v2

> Runtime de ejecución autónoma sobre Linux.  
> Memoria persistente multicapa. Multi-LLM. Resiliente a fallos reales.

**Versión del documento:** 2.0  
**Estado:** Especificación arquitectónica completa — lista para implementación

---

## 1. Qué es esto

`agent_autonomous` es un sistema de agente autónomo diseñado para ejecutar tareas complejas directamente sobre un sistema operativo Linux. No es un wrapper de CLI. No es un chatbot con tools. No es una demo.

Es un **runtime de decisiones** que:

- Descompone objetivos complejos en jerarquías de sub-objetivos ejecutables
- Ejecuta acciones reales sobre el sistema (shell, archivos, procesos, red)
- Mantiene estado centralizado consistente durante toda la ejecución
- Aprende de sesiones pasadas mediante memoria semántica persistente
- Falla, evalúa, replantea, y continúa — con criterios explícitos en cada paso
- Funciona con cualquier LLM: local (Ollama) o cloud (OpenRouter / API key propia)

El entorno de referencia es una VM Linux aislada. El agente tiene acceso completo al sistema operativo. Esto es intencional y está modelado explícitamente en el sistema de seguridad de tools.

---

## 2. Por qué existe

Sistemas como OpenHands, Hermes u OpenClaw resuelven bien el problema en sus términos. Ninguno ofrece simultáneamente:

- Control total del stack sin dependencias de plataforma externa
- Memoria persistente real con tres capas diferenciadas
- Soporte nativo Ollama local + cualquier proveedor cloud con API key
- Estado del agente centralizado y consistente — sin fuentes múltiples que divergen
- Arquitectura diseñada para ser entendida, modificada y extendida completamente

`agent_autonomous` existe porque entender y controlar cada capa del sistema no es opcional — es el objetivo.

---

## 3. Arquitectura general

```
agent_autonomous/
├── core/
│   ├── agent_state.py        # Estado centralizado del agente (M1)
│   ├── runtime.py            # Loop principal de ejecución
│   ├── session.py            # Encapsulado de sesión
│   └── health.py             # Health check de componentes (A6)
├── planner/
│   ├── planner.py            # Generación y descomposición de planes
│   ├── goal_hierarchy.py     # Árbol de objetivos y sub-objetivos (M7)
│   └── uncertainty.py        # Estimación de riesgo por paso (M5)
├── executor/
│   ├── executor.py           # Executor con contrato estricto (M2)
│   ├── feedback.py           # Tool feedback loop (M6)
│   └── guarantees.py         # Idempotencia y execution guarantees (M10)
├── reflector/
│   └── reflector.py          # Modelo de reflexión explícito (M8)
├── memory/
│   ├── working/
│   │   ├── working_memory.py
│   │   └── compressor.py     # Context compression (M4)
│   ├── episodic/
│   │   ├── episodic_memory.py
│   │   └── migrations.py     # Schema versioning (A5)
│   └── semantic/
│       └── semantic_memory.py
├── llm/
│   ├── base.py               # Interfaz abstracta
│   ├── providers/            # Ollama, OpenRouter, OpenAI, Anthropic, Generic
│   ├── router.py             # Selección y fallback
│   ├── validator.py          # LLM output validation (A9)
│   └── cost_tracker.py       # Token y cost tracking (A2)
├── tools/
│   ├── registry.py           # Tool registry y dispatch
│   ├── safety.py             # Tool safety model (M3)
│   ├── snapshot.py           # System snapshot (A3)
│   ├── composition.py        # Tool composition (A8)
│   └── impl/
│       ├── shell.py
│       ├── file.py
│       ├── process.py
│       ├── network.py
│       └── system.py
├── prompts/
│   └── manager.py            # Prompt management y versionado (A1)
├── introspection/
│   └── inspector.py          # Agent introspection (A4)
├── scheduler/
│   └── task_queue.py         # Task queue y scheduling (A7)
├── observer/
│   └── observer.py           # Logging estructurado, trazas
├── eval/
│   └── harness.py            # Benchmark y eval suite (A10)
└── config.yaml
```

---

## 4. AgentState — Estado centralizado (M1)

**El problema que resuelve:** sin un objeto de estado centralizado, el runtime consulta Session, Plan, WorkingMemory y flags dispersos que pueden divergir. Cualquier inconsistencia entre ellos produce comportamiento indefinido.

`AgentState` es la única fuente de verdad durante una sesión activa. Todo módulo que necesite saber "qué está pasando" lee de aquí.

```python
@dataclass
class AgentState:
    # Identidad de sesión
    session_id: str
    created_at: datetime

    # Objetivo y jerarquía
    root_goal: Goal                     # Objetivo raíz (M7)
    active_goal: Goal                   # Sub-objetivo en ejecución
    goal_stack: list[Goal]              # Pila de objetivos activos

    # Plan en curso
    current_plan: Plan
    active_step: PlanStep | None
    step_history: list[StepRecord]

    # Control de ejecución
    mode: RuntimeMode                   # autonomous | supervised | dry_run | step
    status: AgentStatus                 # idle | planning | executing | reflecting | replanning | suspended | done | failed
    iteration: int                      # número de ciclo actual
    replanning_count: int

    # Contexto del sistema
    system_context: SystemContext       # OS, arch, RAM, disk, user, cwd

    # Flags de control
    interrupt_requested: bool = False   # señal externa de pausa
    abort_requested: bool = False       # señal externa de cancelación
    snapshot_id: str | None = None      # snapshot activo del sistema (A3)

    # Scratchpad del agente
    scratch: dict = field(default_factory=dict)  # espacio libre para el LLM

    def transition(self, new_status: AgentStatus) -> None:
        """Transición de estado con logging automático."""
        previous = self.status
        self.status = new_status
        observer.state_transition(previous, new_status, self.session_id)

    def is_terminal(self) -> bool:
        return self.status in (AgentStatus.DONE, AgentStatus.FAILED)

    def serialize(self) -> dict:
        """Serialización completa para persistencia y resume."""
        ...
```

### Máquina de estados del agente

```
IDLE
 └─► PLANNING ──────────────────────────────┐
       └─► EXECUTING                        │
             ├─► REFLECTING                 │
             │     ├─► EXECUTING (continue) │
             │     ├─► REPLANNING ──────────┘
             │     └─► DONE / FAILED
             └─► SUSPENDED (interrupt)
                   └─► EXECUTING (resume)
```

Cada transición es explícita, logeada, y persiste en la sesión. No hay estados implícitos.

---

## 5. Goal Hierarchy — Jerarquía de objetivos (M7)

**El problema que resuelve:** un objetivo único plano no modela la realidad. "Configurar un servidor de producción" tiene fases, dependencias, y sub-objetivos que pueden fallar independientemente o ejecutarse en paralelo.

```python
@dataclass
class Goal:
    id: str
    description: str
    parent_id: str | None           # None si es root goal
    children: list[Goal]
    priority: int                   # 1-10
    status: GoalStatus              # pending | active | complete | failed | skipped
    depends_on: list[str]           # IDs de goals que deben completarse antes
    success_criteria: str           # evaluable por el reflector
    estimated_risk: float           # 0.0 - 1.0 (M5)

    def is_leaf(self) -> bool:
        return len(self.children) == 0

    def is_ready(self, completed_ids: set[str]) -> bool:
        return all(dep in completed_ids for dep in self.depends_on)
```

**Ejemplo de jerarquía real:**

```
root: "configurar servidor nginx con reverse proxy y TLS"
 ├── goal_01: "verificar estado del sistema"         [riesgo: 0.05]
 ├── goal_02: "instalar nginx"                       [riesgo: 0.15]
 │     ├── goal_02a: "actualizar índice de paquetes"
 │     └── goal_02b: "instalar y verificar servicio"
 ├── goal_03: "configurar sitio virtual"             [riesgo: 0.30, depends: goal_02]
 ├── goal_04: "obtener certificado TLS"              [riesgo: 0.40, depends: goal_03]
 └── goal_05: "validar configuración completa"       [riesgo: 0.10, depends: goal_04]
```

```python
class GoalHierarchyManager:
    def decompose(self, objective: str, context: SystemContext) -> Goal:
        """LLM genera árbol de goals desde objetivo en lenguaje natural."""

    def next_ready_goal(self, state: AgentState) -> Goal | None:
        """Retorna el próximo goal listo para ejecutar según dependencias."""

    def mark_complete(self, goal_id: str, state: AgentState) -> None:
        """Propaga completado al árbol y evalúa si el parent se completa."""

    def mark_failed(self, goal_id: str, state: AgentState, error: str) -> GoalFailureAction:
        """Decide si fallar el parent, replanificar, o saltar al siguiente."""
```

---

## 6. Executor — Contrato estricto (M2)

**El problema que resuelve:** sin un contrato explícito, el executor se convierte en el punto donde cada módulo interpreta el formato de entrada/salida de forma diferente. Es el lugar más común de ruptura en implementación.

### Contrato de entrada

El executor recibe **exactamente** un `ExecutionContext`. Nada más.

```python
@dataclass
class ExecutionContext:
    step: PlanStep                  # paso a ejecutar
    state: AgentState               # estado actual del agente
    memory_snapshot: MemorySnapshot # working memory comprimida relevante (M4)
    tool_registry: ToolRegistry     # tools disponibles
    dry_run: bool = False           # si True, simula sin ejecutar
```

### Contrato de salida

El executor devuelve **exactamente** un `ExecutionResult`. Sin excepciones sin capturar.

```python
@dataclass
class ExecutionResult:
    step_id: str
    status: ExecutionStatus         # success | partial | failed | skipped | dry_run
    output: str                     # stdout / resultado principal
    error: str | None               # mensaje de error si aplica
    tool_used: str | None           # nombre de la tool invocada
    tool_input: dict                # parámetros exactos enviados a la tool
    tool_output: ToolResult         # resultado crudo de la tool
    duration_ms: int
    tokens_used: int                # para cost tracking (A2)
    side_effects: list[SideEffect]  # acciones irreversibles realizadas (M10)
    idempotency_key: str            # para deduplicación en resume (M9)
```

### Implementación

```python
class Executor:
    async def execute(self, ctx: ExecutionContext) -> ExecutionResult:

        # 1. Validar contexto
        self._validate_context(ctx)

        # 2. Comprobar idempotencia — ¿ya ejecutamos este step?
        if cached := self.guarantees.check_idempotency(ctx.step.id, ctx.state.session_id):
            return cached  # devuelve resultado previo sin re-ejecutar (M9, M10)

        # 3. Safety check antes de ejecutar (M3)
        safety_result = self.safety.evaluate(ctx.step)
        if safety_result.blocked:
            return ExecutionResult.blocked(ctx.step.id, safety_result.reason)
        if safety_result.requires_confirmation and ctx.state.mode == RuntimeMode.SUPERVISED:
            await self._request_confirmation(ctx.step, safety_result)

        # 4. Snapshot si la acción es destructiva (A3)
        snapshot_id = None
        if safety_result.risk_level >= RiskLevel.DESTRUCTIVE:
            snapshot_id = await self.snapshot.take(ctx.state.session_id, ctx.step.id)

        # 5. LLM decide qué tool usar y con qué parámetros
        tool_call = await self._llm_select_tool(ctx)

        # 6. Validar output del LLM antes de ejecutar (A9)
        validated_call = self.llm_validator.validate_tool_call(tool_call, self.tool_registry)
        if not validated_call.ok:
            return ExecutionResult.failed(ctx.step.id, f"LLM output inválido: {validated_call.error}")

        # 7. Ejecutar tool
        tool_result = await self.tool_registry.execute(validated_call.tool_name, validated_call.params)

        # 8. Feedback loop — evaluar resultado y refinar si procede (M6)
        refined_result = await self.feedback.evaluate_and_refine(tool_result, ctx, max_refinements=2)

        # 9. Registrar idempotency key (M10)
        result = ExecutionResult.from_tool_result(ctx.step.id, refined_result, snapshot_id)
        self.guarantees.register(result)

        return result
```

---

## 7. Tool Safety Model (M3)

**El problema que resuelve:** acceso total al sistema operativo sin clasificación de riesgo significa que un LLM con salida degradada puede ejecutar acciones destructivas sin ningún mecanismo de control.

No es un sandbox. Es un modelo de riesgo con logging obligatorio y confirmación configurable.

### Clasificación de riesgo

```python
class RiskLevel(IntEnum):
    READ_ONLY    = 1   # ls, cat, ps, df — sin efecto en el sistema
    REVERSIBLE   = 2   # crear archivos, instalar paquetes, escribir config
    DESTRUCTIVE  = 3   # eliminar archivos, detener servicios, modificar permisos
    CRITICAL     = 4   # rm -rf, format, modificar /etc/passwd, reboot, iptables
```

### Safety evaluator

```python
@dataclass
class SafetyResult:
    risk_level: RiskLevel
    blocked: bool
    requires_confirmation: bool     # en modo SUPERVISED
    reason: str
    suggested_alternative: str | None

class ToolSafetyModel:
    def __init__(self, policy: SafetyPolicy):
        self.policy = policy

    def evaluate(self, step: PlanStep) -> SafetyResult:
        risk = self._classify_risk(step)

        # Siempre bloqueado
        if self._matches_blocklist(step):
            return SafetyResult(risk, blocked=True, reason="comando en blocklist")

        # Crítico: bloquear si política lo requiere
        if risk == RiskLevel.CRITICAL and self.policy.block_critical:
            return SafetyResult(risk, blocked=True, reason="acción crítica bloqueada por política")

        # Destructivo: requiere confirmación en modo supervisado
        if risk == RiskLevel.DESTRUCTIVE:
            return SafetyResult(risk, blocked=False, requires_confirmation=True, reason="acción destructiva")

        return SafetyResult(risk, blocked=False, requires_confirmation=False, reason="ok")

    def _classify_risk(self, step: PlanStep) -> RiskLevel:
        """Clasifica por tool + parámetros + patrones de comando."""
        ...
```

### Política configurable

```yaml
# config.yaml
tools:
  safety:
    block_critical: false            # en VM: false; en producción: true
    require_confirmation_destructive: true   # solo en modo supervised
    log_all_destructive: true        # siempre
    blocklist:
      - "rm -rf /"
      - "dd if=/dev/zero"
      - "mkfs"
      - "> /etc/passwd"
    allowlist_critical:              # críticos explícitamente permitidos
      - "reboot"                     # necesario para tareas de sistema
```

---

## 8. Reflection Model — Reflexión explícita (M8)

**El problema que resuelve:** sin criterios explícitos, la "reflexión" es una llamada al LLM sin estructura que produce veredictos arbitrarios. La autonomía real requiere evaluación reproducible con criterios definidos.

### Criterios de evaluación

El reflector evalúa cada step contra **cuatro dimensiones**:

```python
@dataclass
class ReflectionInput:
    step: PlanStep
    result: ExecutionResult
    state: AgentState
    recent_history: list[StepRecord]    # últimos N steps para detectar loops

@dataclass
class ReflectionOutput:
    verdict: Verdict                    # continue | retry | replan | abort
    confidence: float                   # 0.0 - 1.0
    dimensions: ReflectionDimensions
    reasoning: str                      # explicación del LLM
    hint: str | None                    # instrucción para retry/replan

@dataclass
class ReflectionDimensions:
    goal_progress: float        # ¿el resultado acerca al objetivo? (0-1)
    execution_quality: float    # ¿la ejecución fue correcta? (0-1)
    side_effect_risk: float     # ¿se generaron side effects problemáticos? (0-1)
    loop_detected: bool         # ¿el agente está repitiendo sin avanzar?
```

### Lógica de veredicto

```python
class Reflector:
    async def evaluate(self, input: ReflectionInput) -> ReflectionOutput:

        # Heurísticas antes de llamar al LLM (rápido, sin tokens)
        if input.result.status == ExecutionStatus.SUCCESS:
            if self._meets_success_criteria(input.step, input.result):
                return ReflectionOutput(verdict=Verdict.CONTINUE, confidence=0.95, ...)

        # Detección de loop (sin LLM)
        if self._detect_loop(input.recent_history):
            return ReflectionOutput(verdict=Verdict.REPLAN, confidence=1.0,
                                    reasoning="loop detectado: mismo step fallando 3+ veces")

        # LLM evalúa casos ambiguos
        llm_evaluation = await self._llm_evaluate(input)
        validated = self.llm_validator.validate_reflection(llm_evaluation)

        # Mapa de veredicto basado en dimensiones
        return self._compute_verdict(validated)

    def _compute_verdict(self, dims: ReflectionDimensions) -> Verdict:
        if dims.loop_detected:
            return Verdict.REPLAN
        if dims.goal_progress > 0.8 and dims.execution_quality > 0.7:
            return Verdict.CONTINUE
        if dims.execution_quality < 0.3 and not dims.loop_detected:
            return Verdict.RETRY
        if dims.side_effect_risk > 0.8:
            return Verdict.ABORT
        return Verdict.REPLAN
```

---

## 9. Planner con incertidumbre (M5)

**El problema que resuelve:** un planner determinista genera planes únicos asumiendo que el entorno es predecible. En Linux real, cada step tiene probabilidad de fallo que varía con el contexto.

```python
@dataclass
class PlanStep:
    id: str
    index: int
    description: str
    tool: str | None
    expected_output: str
    success_criteria: str
    estimated_risk: float           # 0.0 - 1.0 (M5): estimado por el LLM
    alternatives: list[StepAlternative]  # rutas alternativas si falla (M5)
    fallback: str | None
    depends_on: list[str]
    status: StepStatus
    max_retries: int = 2

@dataclass
class StepAlternative:
    description: str                # descripción de la alternativa
    condition: str                  # cuándo usar esta alternativa
    tool: str
    priority: int                   # orden de preferencia
```

**Ejemplo de plan con alternativas:**

```json
{
  "step": "instalar dependencias Python",
  "tool": "shell",
  "estimated_risk": 0.25,
  "alternatives": [
    {
      "description": "usar pip con --break-system-packages si falla entorno virtual",
      "condition": "exit_code != 0 and 'externally-managed-environment' in stderr",
      "tool": "shell",
      "priority": 1
    },
    {
      "description": "instalar desde requirements.txt si falla instalación individual",
      "condition": "exit_code != 0 and 'No module named' in stderr",
      "tool": "shell",
      "priority": 2
    }
  ]
}
```

---

## 10. Tool Feedback Loop (M6)

**El problema que resuelve:** sin evaluación del resultado de la tool, el agente acepta cualquier output como válido y continúa, repitiendo los mismos errores indefinidamente.

```python
class ToolFeedbackLoop:
    async def evaluate_and_refine(
        self,
        tool_result: ToolResult,
        ctx: ExecutionContext,
        max_refinements: int = 2,
    ) -> ToolResult:

        refinement_count = 0
        current_result = tool_result

        while refinement_count < max_refinements:
            evaluation = await self._evaluate(current_result, ctx)

            if evaluation.acceptable:
                break

            if evaluation.refinement_strategy == "retry_with_different_params":
                new_params = await self._llm_refine_params(ctx, current_result, evaluation)
                current_result = await ctx.tool_registry.execute(
                    ctx.step.tool, new_params
                )

            elif evaluation.refinement_strategy == "try_alternative":
                alt = ctx.step.next_alternative()
                if alt:
                    current_result = await ctx.tool_registry.execute(alt.tool, alt.params)
                else:
                    break

            refinement_count += 1

        # Registrar en memoria episódica: qué salió mal y cómo se refinó
        await self._record_feedback(tool_result, current_result, ctx)

        return current_result
```

---

## 11. Context Compression (M4)

**El problema que resuelve:** las sesiones largas acumulan historial que supera la ventana de contexto del LLM, degradando la calidad de las respuestas y disparando el coste en tokens.

### Estrategia de compresión por capas

```python
class ContextCompressor:
    def __init__(self, max_tokens: int = 6000):
        self.max_tokens = max_tokens

    async def compress(self, memory: WorkingMemory) -> MemorySnapshot:
        """
        Genera un snapshot comprimido de la working memory
        para inyectar en el contexto del LLM.
        """
        snapshot = MemorySnapshot()

        # Capa 1: siempre incluir (no comprimible)
        snapshot.objective = memory.objective
        snapshot.active_goal = memory.state.active_goal
        snapshot.active_step = memory.state.active_step
        snapshot.system_context = memory.system_context

        # Capa 2: últimos N steps sin comprimir (ventana reciente)
        snapshot.recent_steps = memory.step_history[-5:]

        # Capa 3: steps anteriores comprimidos por LLM
        older_steps = memory.step_history[:-5]
        if older_steps:
            snapshot.history_summary = await self._llm_summarize(older_steps)

        # Capa 4: si aún excede el límite, comprimir más agresivamente
        if self._count_tokens(snapshot) > self.max_tokens:
            snapshot = await self._aggressive_compress(snapshot)

        return snapshot

    async def _llm_summarize(self, steps: list[StepRecord]) -> str:
        """LLM resume N steps en 3-5 frases relevantes para el objetivo actual."""
        ...

    async def _aggressive_compress(self, snapshot: MemorySnapshot) -> MemorySnapshot:
        """Reduce a: objetivo + último step + summary de todo lo anterior."""
        ...
```

---

## 12. Interrupt & Resume real (M9)

**El problema que resuelve:** si el proceso muere a mitad de una tool execution (kill, reboot de VM, OOM), el sistema debe poder retomar desde un estado consistente, no desde cero ni desde un estado corrupto.

### Mecanismo de persistencia de estado

```python
class SessionPersistence:
    def checkpoint(self, state: AgentState) -> None:
        """
        Persiste el estado completo del agente de forma atómica.
        Llamado: antes de cada tool execution, después de cada step.
        Usa escritura atómica (write-to-temp + rename) para evitar
        archivos corruptos en caso de fallo a mitad de escritura.
        """
        tmp_path = self.checkpoint_path.with_suffix(".tmp")
        with open(tmp_path, "w") as f:
            json.dump(state.serialize(), f)
        tmp_path.rename(self.checkpoint_path)   # operación atómica en Linux

    def restore(self, session_id: str) -> AgentState | None:
        """Recupera el último checkpoint válido de una sesión."""
        ...
```

### Idempotencia de steps (M10)

```python
class ExecutionGuarantees:
    """
    Garantiza que un step no se ejecuta dos veces con el mismo efecto,
    incluso si el runtime se reinicia entre medio.
    """
    def check_idempotency(self, step_id: str, session_id: str) -> ExecutionResult | None:
        """
        Retorna el resultado previo si el step ya fue ejecutado exitosamente.
        Consulta SQLite — persiste entre reinicios del proceso.
        """
        ...

    def register(self, result: ExecutionResult) -> None:
        """Registra step completado con su idempotency_key."""
        ...

    def classify_step(self, step: PlanStep) -> IdempotencyClass:
        """
        IDEMPOTENT: apt install, mkdir -p, systemctl enable
        NON_IDEMPOTENT: rm, mv, comandos con side effects únicos
        UNKNOWN: requiere análisis del LLM
        """
        ...
```

**Flujo de resume tras fallo:**

```
agent resume --session <id>
  └─► cargar último checkpoint
        └─► verificar qué steps ya están en SQLite como completados
              └─► skip steps idempotentes ya ejecutados
                    └─► re-evaluar steps NON_IDEMPOTENT (¿el efecto ya ocurrió?)
                          └─► continuar desde el primer step pendiente
```

---

## 13. Capa LLM — Completa (M2 + A2 + A9)

### Interfaz base

```python
class LLMProvider(ABC):
    @abstractmethod
    async def generate(
        self,
        messages: list[Message],
        tools: list[ToolSchema] | None = None,
        stream: bool = False,
        temperature: float = 0.2,
        max_tokens: int = 4096,
    ) -> LLMResponse:
        ...

    @abstractmethod
    async def embed(self, text: str) -> list[float]:
        ...

@dataclass
class LLMResponse:
    content: str
    tool_calls: list[ToolCall] | None
    usage: TokenUsage                   # prompt_tokens, completion_tokens, total
    provider: str
    model: str
    latency_ms: int
    cost_usd: float | None              # None si modelo local (A2)
```

### LLM Output Validator (A9)

```python
class LLMOutputValidator:
    def validate_plan(self, raw_output: str, schema: type[Plan]) -> ValidationResult:
        """
        Valida que el LLM devolvió JSON válido que cumple el schema del Plan.
        Intenta parsear, valida con Pydantic, retorna error descriptivo si falla.
        """
        ...

    def validate_tool_call(self, tool_call: ToolCall, registry: ToolRegistry) -> ValidationResult:
        """
        Verifica:
        - El tool_name existe en el registry
        - Los parámetros cumplen el schema de la tool
        - No hay parámetros inesperados
        - Tipos correctos (no string donde se espera int, etc.)
        """
        ...

    def validate_reflection(self, raw_output: str) -> ValidationResult:
        """
        Verifica que el veredicto es uno de los valores válidos
        y que las dimensiones están en rango [0.0, 1.0].
        """
        ...
```

### Cost & Token Tracker (A2)

```python
class CostTracker:
    PRICING: dict[str, float] = {
        "openai/gpt-4o":                    0.000005,   # por token
        "anthropic/claude-sonnet-4":        0.000003,
        "deepseek/deepseek-chat":           0.00000014,
        "ollama/*":                         0.0,        # local = sin coste
    }

    def record(self, response: LLMResponse) -> None:
        ...

    def session_summary(self, session_id: str) -> CostSummary:
        """Total tokens, coste estimado, breakdown por modelo."""
        ...

    def budget_check(self, budget_usd: float) -> bool:
        """Retorna False si el coste acumulado supera el presupuesto."""
        ...
```

### Configuración de proveedores

```yaml
llm:
  primary:
    provider: ollama
    model: qwen2.5:14b
    base_url: http://localhost:11434
    temperature: 0.2
    max_tokens: 4096

  fallback:
    provider: openrouter
    model: deepseek/deepseek-chat
    api_key: ${OPENROUTER_API_KEY}

  embedding:
    provider: ollama
    model: nomic-embed-text

  budget:
    max_usd_per_session: 0.50       # 0 = sin límite
    warn_at_usd: 0.30

  routing:
    planning:    primary
    execution:   primary
    reflection:  primary
    embedding:   embedding
    fallback_on_error: true
```

**Modelos recomendados:**

| Uso | Local (Ollama) | Cloud (OpenRouter) |
|---|---|---|
| Planificación | `qwen2.5:14b`, `deepseek-r1:14b` | `claude-sonnet-4`, `gpt-4o` |
| Ejecución | `qwen2.5:7b` | `deepseek/deepseek-chat` |
| Reflexión | `qwen2.5:14b` | `mistralai/mistral-large` |
| Embeddings | `nomic-embed-text` | — |

---

## 14. Sistema de memoria — Completo

### 14.1 Working Memory

```python
@dataclass
class WorkingMemory:
    session_id: str
    objective: str
    plan: Plan
    goal_tree: Goal                     # árbol completo (M7)
    action_history: list[StepRecord]
    system_context: SystemContext
    scratch: dict

    def get_compressed_snapshot(self, compressor: ContextCompressor) -> MemorySnapshot:
        """Para inyectar en prompts LLM."""
        return compressor.compress(self)
```

### 14.2 Episodic Memory

**Schema SQL (con versionado — A5):**

```sql
-- Tabla de versión del schema
CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER NOT NULL,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    schema_version INTEGER NOT NULL DEFAULT 2,
    objective TEXT NOT NULL,
    root_goal_json TEXT,                -- árbol de goals serializado (M7)
    status TEXT CHECK(status IN ('success','failure','partial','abandoned')),
    mode TEXT,
    started_at TIMESTAMP,
    ended_at TIMESTAMP,
    steps_total INTEGER,
    steps_ok INTEGER,
    steps_failed INTEGER,
    replanning_count INTEGER,
    tokens_used INTEGER,
    cost_usd REAL,
    summary TEXT,
    tags TEXT,                          -- JSON array
    os_context TEXT                     -- JSON: OS, arch, hostname
);

CREATE TABLE steps (
    id TEXT PRIMARY KEY,
    session_id TEXT REFERENCES sessions(id),
    step_index INTEGER,
    goal_id TEXT,                       -- qué goal ejecutaba este step (M7)
    description TEXT,
    tool TEXT,
    input TEXT,
    output TEXT,
    status TEXT,
    risk_level INTEGER,                 -- RiskLevel (M3)
    duration_ms INTEGER,
    tokens_used INTEGER,
    error TEXT,
    recovery_strategy TEXT,
    idempotency_key TEXT,               -- para deduplicación (M10)
    snapshot_id TEXT                    -- snapshot tomado antes si destructivo (A3)
);

CREATE TABLE tool_feedback (             -- registro del feedback loop (M6)
    id TEXT PRIMARY KEY,
    session_id TEXT,
    step_id TEXT,
    original_output TEXT,
    refined_output TEXT,
    refinements_count INTEGER,
    strategy_used TEXT
);
```

**Migrations:**

```python
class EpisodicMigrations:
    MIGRATIONS: dict[int, str] = {
        1: "ALTER TABLE sessions ADD COLUMN mode TEXT",
        2: "ALTER TABLE sessions ADD COLUMN root_goal_json TEXT; "
           "ALTER TABLE steps ADD COLUMN goal_id TEXT",
        # futuras migraciones aquí
    }

    def migrate(self, db: Connection) -> None:
        current = self.get_version(db)
        target = max(self.MIGRATIONS.keys())
        for version in range(current + 1, target + 1):
            db.executescript(self.MIGRATIONS[version])
            self.set_version(db, version)
```

### 14.3 Semantic Memory

```python
class SemanticMemory:
    def __init__(self, persist_dir: str, embedding_provider: LLMProvider):
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection("agent_knowledge")
        self.embedder = embedding_provider

    async def ingest(self, session: Session, summary: str) -> None:
        embedding = await self.embedder.embed(summary)
        self.collection.add(
            ids=[session.id],
            embeddings=[embedding],
            documents=[summary],
            metadatas=[{
                "objective_type": self._classify_objective(session.objective),
                "tools_used": json.dumps(session.tools_used),
                "outcome": session.status.value,
                "replanning_count": session.replanning_count,
                "os": session.system_context.os,
                "tags": json.dumps(session.tags),
            }]
        )

    async def recall(
        self,
        objective: str,
        top_k: int = 5,
        min_similarity: float = 0.72,
        filters: dict | None = None,
    ) -> list[MemoryRecord]:
        embedding = await self.embedder.embed(objective)
        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
            where=filters,
        )
        return [r for r in results if r.similarity >= min_similarity]
```

---

## 15. System Snapshot (A3)

**El problema que resuelve:** antes de acciones destructivas, el agente debe poder revertir el estado del sistema si la operación produce un resultado inesperado.

```python
class SystemSnapshot:
    async def take(self, session_id: str, step_id: str) -> str:
        """
        Captura el estado relevante del sistema antes de una acción destructiva.
        No es un backup completo — es un diff inteligente del área de efecto.
        Retorna snapshot_id.
        """
        snapshot = {
            "id": str(uuid4()),
            "session_id": session_id,
            "step_id": step_id,
            "timestamp": datetime.utcnow().isoformat(),
            "cwd_listing": await self.tools.shell.run("find . -maxdepth 3 -type f"),
            "running_services": await self.tools.shell.run("systemctl list-units --state=active"),
            "open_ports": await self.tools.shell.run("ss -tlnp"),
            "env": await self.tools.system.get_env(),
        }
        self._persist(snapshot)
        return snapshot["id"]

    async def diff(self, snapshot_id: str) -> SnapshotDiff:
        """Compara estado actual con el snapshot para mostrar qué cambió."""
        ...

    async def restore(self, snapshot_id: str) -> RestoreResult:
        """
        Intenta revertir cambios conocidos.
        No garantiza restauración completa — reporta qué pudo y qué no.
        """
        ...
```

---

## 16. Prompt Management (A1)

**El problema que resuelve:** sin versionado de prompts es imposible saber si una regresión de comportamiento se debe a un cambio de modelo o a un cambio de prompt. Los prompts son código.

```python
class PromptManager:
    """
    Carga prompts desde archivos .jinja2 versionados.
    Permite A/B testing entre versiones.
    Registra qué versión de prompt produjo cada respuesta.
    """
    def get(
        self,
        name: str,
        version: str = "latest",
        variables: dict | None = None,
    ) -> str:
        template = self._load_template(name, version)
        return template.render(**(variables or {}))

    def record_usage(self, name: str, version: str, response: LLMResponse) -> None:
        """Asocia versión de prompt con la respuesta para análisis posterior."""
        ...
```

**Estructura de prompts:**

```
prompts/
├── planning/
│   ├── v1_create_plan.jinja2
│   └── v2_create_plan.jinja2        # versión activa
├── execution/
│   └── v1_select_tool.jinja2
├── reflection/
│   └── v1_evaluate_step.jinja2
└── memory/
    └── v1_summarize_session.jinja2
```

---

## 17. Agent Introspection (A4)

**El problema que resuelve:** un agente que no puede describir su propio estado no puede ser supervisado, debuggeado, ni coordinado con otros agentes.

```python
class AgentInspector:
    def snapshot(self, state: AgentState) -> IntrospectionReport:
        return IntrospectionReport(
            session_id=state.session_id,
            status=state.status.value,
            current_goal=state.active_goal.description,
            goal_tree_summary=self._summarize_goal_tree(state.root_goal),
            active_step=state.active_step.description if state.active_step else None,
            steps_completed=len([s for s in state.step_history if s.status == "success"]),
            steps_failed=len([s for s in state.step_history if s.status == "failed"]),
            replanning_count=state.replanning_count,
            memory_usage=self._memory_stats(),
            tokens_used=self._token_stats(),
            cost_usd=self._cost_stats(),
            active_snapshot=state.snapshot_id,
        )

    def to_prompt_context(self, state: AgentState) -> str:
        """
        Serializa el estado del agente en formato inyectable en un prompt.
        Útil para: supervisión humana, coordinación multi-agente futura,
        logging enriquecido.
        """
        ...
```

**CLI:**
```bash
agent inspect                        # estado actual del agente
agent inspect --session <id>         # estado de sesión específica
agent inspect --memory semantic      # contenido de la memoria semántica
agent inspect --cost                 # resumen de tokens y coste
```

---

## 18. Health Check (A6)

**El problema que resuelve:** fallo silencioso. El agente arranca, Ollama no responde, y el sistema falla en el primer LLM call en vez de al inicio donde es diagnosticable.

```python
class HealthChecker:
    async def check_all(self) -> HealthReport:
        checks = await asyncio.gather(
            self._check_ollama(),
            self._check_openrouter(),
            self._check_chroma(),
            self._check_sqlite(),
            self._check_disk_space(),
            self._check_shell_tool(),
            return_exceptions=True
        )
        return HealthReport.from_checks(checks)

    async def _check_ollama(self) -> CheckResult:
        """Verifica que Ollama responde y el modelo configurado está disponible."""
        ...

    async def _check_disk_space(self) -> CheckResult:
        """Alerta si el disco está por debajo del umbral mínimo."""
        ...
```

**Salida:**
```bash
$ agent health
✅ Ollama            OK  — qwen2.5:14b disponible
✅ Chroma            OK  — 127 documentos indexados
✅ SQLite            OK  — 43 sesiones registradas
✅ ShellTool         OK  — bash 5.1.16
⚠️  OpenRouter       WARN — API key no configurada (fallback desactivado)
✅ Disk space        OK  — 48.3 GB libres
```

---

## 19. Eval Harness (A10)

**El problema que resuelve:** sin una suite de evaluación reproducible, no es posible saber si un cambio de modelo, de prompt o de configuración mejora o degrada el sistema.

```python
class EvalHarness:
    BENCHMARK_TASKS: list[EvalTask] = [
        EvalTask(
            id="system_report",
            objective="verifica el estado del sistema y genera un informe en /tmp/report.txt",
            success_fn=lambda state: Path("/tmp/report.txt").exists(),
            max_steps=10,
            tags=["file", "shell", "read_only"],
        ),
        EvalTask(
            id="install_package",
            objective="instala el paquete htop y verifica que funciona",
            success_fn=lambda state: "htop" in subprocess.getoutput("which htop"),
            max_steps=8,
            tags=["shell", "apt", "reversible"],
        ),
        EvalTask(
            id="service_config",
            objective="instala nginx, configura un servidor básico en puerto 8080, verifica que responde",
            success_fn=lambda state: check_http("http://localhost:8080"),
            max_steps=20,
            tags=["shell", "file", "networking", "destructive"],
        ),
        # más tareas de benchmark...
    ]

    async def run(self, tasks: list[str] | None = None) -> EvalReport:
        """Ejecuta el benchmark y reporta métricas comparables entre runs."""
        ...
```

**Métricas por tarea:**
- Tasa de éxito
- Steps hasta completar
- Número de replanificaciones
- Tokens usados
- Tiempo total

---

## 20. Observabilidad

Todos los eventos del sistema se registran en formato estructurado. No hay `print()` en el código de producción.

```json
{
  "ts": "2025-05-22T10:43:17.342Z",
  "level": "INFO",
  "session_id": "a3f2...",
  "goal_id": "goal_03",
  "step_id": "step_04",
  "event": "tool_call",
  "tool": "shell",
  "risk_level": "REVERSIBLE",
  "input": "apt install nginx -y",
  "output": "Setting up nginx (1.24.0-1) ...",
  "exit_code": 0,
  "duration_ms": 4823,
  "tokens_used": 0,
  "status": "success"
}
```

**CLI de observabilidad:**
```bash
agent logs --follow --session <id>           # log en tiempo real
agent replay --session <id>                  # replay paso a paso
agent replay --session <id> --step 4         # desde step específico
agent inspect                                # estado actual
agent inspect --cost                         # resumen de tokens y coste
agent memory search "instalar dependencias"  # buscar en memoria semántica
agent snapshot diff <snapshot_id>            # qué cambió desde el snapshot
```

---

## 21. Configuración completa

```yaml
agent:
  name: agent_autonomous
  version: "2.0.0"
  mode: autonomous
  max_steps_per_session: 50
  max_replanning: 5
  step_timeout_sec: 60

llm:
  primary:
    provider: ollama
    model: qwen2.5:14b
    base_url: http://localhost:11434
    temperature: 0.2
    max_tokens: 4096
  fallback:
    provider: openrouter
    model: deepseek/deepseek-chat
    api_key: ${OPENROUTER_API_KEY}
  embedding:
    provider: ollama
    model: nomic-embed-text
  budget:
    max_usd_per_session: 0.50
    warn_at_usd: 0.30
  routing:
    fallback_on_error: true

memory:
  working:
    max_action_history: 100
    compression_threshold_tokens: 6000
  episodic:
    db_path: ./data/sessions.db
    jsonl_path: ./data/sessions.jsonl
  semantic:
    persist_dir: ./data/chroma
    embedding_dim: 768
    top_k_recall: 5
    min_similarity: 0.72

tools:
  shell:
    default_timeout_sec: 30
    max_timeout_sec: 300
  file:
    max_file_size_mb: 50
  network:
    request_timeout_sec: 15
  safety:
    block_critical: false
    require_confirmation_destructive: true
    log_all_destructive: true
    blocklist:
      - "rm -rf /"
      - "dd if=/dev/zero"

prompts:
  dir: ./prompts
  default_version: latest

observer:
  log_dir: ./logs
  log_level: INFO
  structured: true
  console: true

eval:
  output_dir: ./eval_results
```

---

## 22. Stack y justificaciones

| Componente | Elección | Motivo |
|---|---|---|
| Lenguaje | Python 3.11+ | Ecosistema LLM, asyncio maduro, Pydantic v2 |
| Validación | Pydantic v2 | Schema de Plan, tools, config, AgentState — validación en runtime |
| Async | asyncio nativo | Sin overhead de frameworks, control total del loop |
| Memoria episódica | SQLite + JSONL | Sin servidor, portable, queries SQL, append-only audit log |
| Memoria semántica | Chroma (embebido) | Sin servidor, filtrado por metadatos, persistencia nativa |
| Embeddings | nomic-embed-text | Local, sin coste, 768 dims, buen rendimiento general |
| LLM local | Ollama | API estándar, gestión de modelos, GPU offload automático |
| LLM cloud | OpenRouter | Un endpoint para >200 modelos, fallback limpio |
| Templates | Jinja2 | Prompts versionados con variables tipadas |
| Config | YAML + python-dotenv | Legible, secretos via env vars |
| CLI | Typer | Basado en type hints, autodocumentado |
| Tests | pytest + pytest-asyncio | Estándar, fixtures limpias para async |

---

## 23. Instalación en VM Linux

```bash
# Requisitos: Ubuntu 22.04+, 16GB RAM, Python 3.11+
# GPU recomendada para modelos locales (8GB+ VRAM para qwen2.5:14b)

git clone https://github.com/usuario/agent_autonomous
cd agent_autonomous

python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Ollama + modelos
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen2.5:14b
ollama pull nomic-embed-text

# Configuración
cp config.example.yaml config.yaml
cp .env.example .env          # añadir OPENROUTER_API_KEY si se usa fallback cloud

# Inicializar (crea DB, Chroma, directorios)
python -m agent init

# Verificar que todo está OK
python -m agent health

# Primera ejecución
python -m agent run "verifica el estado del sistema y genera un informe en /tmp/report.txt"
```

---

## 24. Roadmap de implementación

### Nivel 0 — MVP funcional (bloquea todo lo demás)

- [ ] `AgentState` con máquina de estados y serialización (M1)
- [ ] `Executor` con contrato estricto entrada/salida (M2)
- [ ] `LLMOutputValidator` — validación antes de ejecutar (A9)
- [ ] `ToolFeedbackLoop` básico — retry con params refinados (M6)
- [ ] `Reflector` con criterios explícitos y detección de loops (M8)
- [ ] `HealthChecker` — fallo rápido al arrancar (A6)
- [ ] `ShellTool` + `FileTool` + `ToolRegistry`
- [ ] `OllamaProvider` + `OpenRouterProvider`
- [ ] `WorkingMemory` + `Session` básica
- [ ] Observer con logs JSON

### Nivel 1 — Sistema robusto

- [ ] `ToolSafetyModel` con clasificación de riesgo (M3)
- [ ] `ContextCompressor` — compresión automática de working memory (M4)
- [ ] Planner con `estimated_risk` y `alternatives` por step (M5)
- [ ] `SessionPersistence` con checkpoints atómicos (M9)
- [ ] `ExecutionGuarantees` — idempotencia y registro (M10)
- [ ] `PromptManager` con versionado Jinja2 (A1)
- [ ] `SystemSnapshot` antes de acciones destructivas (A3)
- [ ] `AgentInspector` con introspection report (A4)
- [ ] `EpisodicMemory` (SQLite + JSONL + migrations)
- [ ] `SemanticMemory` (Chroma + nomic-embed-text)
- [ ] Pipeline de ingesta post-sesión

### Nivel 2 — Sistema serio y escalable

- [ ] `GoalHierarchyManager` — árbol de objetivos (M7)
- [ ] `CostTracker` — budget y alertas (A2)
- [ ] Schema versioning con migrations (A5)
- [ ] `TaskQueue` — scheduling de sesiones (A7)
- [ ] `ToolComposition` — tools que invocan tools (A8)
- [ ] `EvalHarness` — benchmark reproducible (A10)
- [ ] CLI completa con replay, inspect, memory, snapshot
- [ ] Modo supervisado con confirmación interactiva

---

## 25. Principios de diseño

**Un único objeto de estado.** `AgentState` es la fuente de verdad. Ningún módulo mantiene estado propio que no esté reflejado aquí.

**Contratos explícitos.** Cada módulo define exactamente qué recibe y qué devuelve. No hay duck typing en las interfaces críticas.

**El modelo es intercambiable.** El agente no tiene opinión sobre qué LLM usa. Si el output del LLM no pasa validación, el sistema lo gestiona — no explota.

**Las tools son el núcleo, no el LLM.** El LLM decide qué hacer. Las tools hacen. La distinción es absoluta.

**Fallar está diseñado, no gestionado.** Cada step tiene risk, alternatives, y fallback definidos en el plan. La resiliencia es parte del modelo, no un parche.

**La memoria es aprendizaje real.** Una sesión que no produce conocimiento reutilizable es una oportunidad perdida. La ingesta semántica no es opcional.

**Ejecución real, entorno controlado.** El agente opera sobre el sistema real con acceso completo. El entorno de referencia es una VM Linux aislada. Esto es una decisión de diseño, no un gap de seguridad.
