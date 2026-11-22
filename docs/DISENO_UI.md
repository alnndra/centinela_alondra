# CENTINELA — Especificación de diseño de la interfaz

> Referencia visual obligatoria: `docs/referencia/prototipo_ui.png` (y su HTML `prototipo_ui.html`).
> Es la Figura 19 del Trabajo Final: la pantalla real debe verse igual o mejor, nunca más simple.

## 1. Principios

1. **Claridad para no programadores.** El analista antifraude debe entender qué pasó sin leer código: estados con color y texto, mensajes en español de negocio.
2. **El proceso del compilador es visible.** Siempre se ve en qué fase está la regla (Léxico → Sintáctico → Semántico → Traducción).
3. **Consistencia.** Un solo sistema de componentes; nada de estilos sueltos por pantalla.
4. **Accesible por defecto.** WCAG 2.1 AA: contraste ≥ 4,5:1, todo operable con teclado, `aria-*` en componentes interactivos.
5. **Rápido.** Respuesta visual < 100 ms; validación en vivo con debounce de 400 ms.

## 2. Stack de front

React 18 + TypeScript + Vite · **Tailwind CSS** + **shadcn/ui** (Radix UI) · **lucide-react** (íconos) · **TanStack Query** (datos del servidor) · **Zustand** (estado del editor) · **Monaco Editor** (`@monaco-editor/react`) · **Recharts** (gráficos) · **react-zoom-pan-pinch** (visor de SVG) · **sonner** (toasts) · React Router · Vitest + Testing Library · ESLint + Prettier.

## 3. Tokens de diseño (definir en `tailwind.config.ts` y como variables CSS)

### Color

| Token | Claro | Oscuro | Uso |
|---|---|---|---|
| `--primary` | `#1F3864` | `#8FB3FF` | Botón principal, nav, enlaces, pestaña activa |
| `--primary-hover` | `#2B4C86` | `#A9C4FF` | |
| `--bg` | `#F5F7FB` | `#0E1422` | Fondo de la app |
| `--card` | `#FFFFFF` | `#151D2E` | Tarjetas |
| `--line` | `#E3E8F0` | `#26314A` | Bordes y divisores |
| `--text` | `#172033` | `#E6EBF5` | Texto principal |
| `--muted` | `#5B6578` | `#9AA6BD` | Texto secundario |
| `--success` / `--success-bg` | `#1E7B34` / `#E6F4EA` | `#4ADE80` / `#12301E` | Fase OK, PERMITIR |
| `--warning` / `--warning-bg` | `#B45309` / `#FEF3C7` | `#FBBF24` / `#3A2A0A` | Advertencias SEM009/010, REVISAR |
| `--danger` / `--danger-bg` | `#C00000` / `#FDECEC` | `#F87171` / `#3A1414` | Errores, BLOQUEAR |
| `--chip` | `#EEF2FA` | `#1E2840` | Chips de token y del constructor |
| Editor | fondo `#0F1726`, keyword `#C792EA`, identificador `#82AAFF`, cadena `#ECC48D`, número `#F78C6C`, operador `#89DDFF`, comentario `#637777` itálica | igual | Tema Monaco "centinela-dark" |

Los colores de los diagramas son los del TF: `#1F3864` (borde), `#D9E2F3` (no terminal), `#FCE4D6` (operación), `#E2EFDA` (salida/lista).

### Tipografía

- UI: **Inter** (400/500/600/700). Código: **JetBrains Mono** (400/500).
- Escala: 12 (meta) · 13 (cuerpo) · 14 (cuerpo destacado) · 16 (subtítulo) · 20 (título de página) · 24 (KPI).
- Altura de línea: 1,5 en texto y 1,7 en código.

### Espaciado, radios y sombras

- Escala de 4 px: 4, 8, 12, 14, 16, 20, 24, 32.
- Radios: 6 (chips pequeños), 8 (botones e inputs), 12 (tarjetas) y 999 (chips de píldora).
- Sombras: tarjetas sin sombra y con borde de 1 px; menús y modales con `0 8px 24px rgba(16,24,40,.12)`.

## 4. Layout (App Shell)

- **Sidebar fija** de 220 px, fondo `--primary` y texto claro. Contiene el logo "C" + CENTINELA y dos grupos:
  - **Compilador:** Compilar regla · Proceso interno · Lenguaje y gramática.
  - **Operación:** Reglas · Simulación · Dashboard · Reportes.
  - Al pie, el usuario y su área. En pantallas menores a 1024 px se colapsa a íconos.
- **Header de página:** breadcrumb, título de 20 px y acciones a la derecha (botón primario al final).
- **Contenido:** padding de 18–22 px, grid de 12 columnas y gap de 14 px.
- **Responsive:**
  - ≥ 1280 px: 2 columnas arriba (A | B) y C a ancho completo.
  - 1024–1279 px: A y B apiladas.
  - < 768 px: pestañas A/B/C.

## 5. Componentes (en `web/src/components/`)

| Componente | Descripción | Estados |
|---|---|---|
| `Button` | primary, secondary, ghost, danger; tamaños sm y md; puede llevar ícono | hover, focus-ring 2 px `--primary`, disabled, loading (spinner) |
| `Card` | encabezado (título + meta a la derecha) y cuerpo | — |
| `Tabs` | subrayado de 2 px en la activa | teclado ← → |
| `PhaseStepper` | 4 pasos con check, cuenta y tiempo total | pendiente (gris), en curso (spinner), ok (verde), error (rojo, clic → diagnósticos) |
| `CodeEditor` | Monaco con lenguaje `centinela` (tokens = gramática), autocompletado de campos del catálogo y palabras reservadas, marcadores de diagnóstico (subrayado rojo/ámbar + hover con mensaje y sugerencia) | readOnly en vistas de solo lectura |
| `RuleBuilder` | chips: + Campo (popover con el catálogo y su tipo), + Comparación (operadores válidos según el tipo), + Lista EN, + Y, + O, + NO y acciones BLOQUEAR/REVISAR/PERMITIR | solo ofrece combinaciones válidas por tipo |
| `FileDropzone` | .cnl ≤ 1 MB | arrastrando, inválido (mensaje), cargado |
| `CodeBlock` | resaltado de T-SQL, Python y JSON; botones copiar y descargar | copiado (toast) |
| `KpiTile` | etiqueta y valor de 24 px; color semántico opcional | skeleton |
| `TokenTable` | #, lexema, token (chip), línea:col; filtro por token; clic en una fila → resalta el rango en el editor | vacío |
| `DiagramViewer` | SVG del backend con zoom, pan, ajustar y descargar SVG/PNG | cargando, error |
| `AutomataPanel` | segmentado ER · AFND · AFD · Tabla δ · Simular cadena; el simulador anima el estado actual paso a paso | acepta / rechaza |
| `GrammarView` | G = (V, T, P, S) con no terminales y terminales en colores distintos | — |
| `DerivationView` | lista numerada de pasos; el no terminal expandido va resaltado | — |
| `DiagnosticList` | ícono por severidad, código (chip), "Línea X, columna Y", mensaje y sugerencia; clic → ir al editor | vacío = "Sin errores" en verde |
| `DataTable` | orden, búsqueda, paginación y acciones por fila | vacío, cargando y error |
| `StatusBadge` | BORRADOR, COMPILADA, ACTIVA, INACTIVA | — |
| `EmptyState` | ilustración simple, texto y acción | — |
| `ConfirmDialog` | para desactivar o activar reglas | — |

## 6. Pantallas

1. **Compilar regla** (`/`) — como el prototipo.
   - Stepper de fases arriba.
   - **A) Caso:** editor, constructor visual y dropzone, con una explicación plegable de "¿Qué hace el compilador?".
   - **B) Resultado:** pestañas T-SQL/Python/JSON, KPIs (reglas, errores, advertencias, tiempo) y los botones Descargar PDF, Copiar, Guardar regla y Activar.
   - **C) Proceso interno:** las pestañas 3.1/3.2/3.3/Traducción.
   - Atajo `Ctrl+Enter` para compilar. Si hay errores, B muestra la `DiagnosticList` en vez del código.
2. **Proceso interno** (`/proceso/:compilacionId`) — la sección C a pantalla completa, para exponer:
   - **Léxico:** tabla de tokens + `AutomataPanel` para los 8 autómatas del contexto §3.3.
   - **Sintáctico:** `GrammarView`, `DerivationView` y árbol sintáctico.
   - **Semántico:** tabla de símbolos, árbol semántico con ↑/↓ y diagnósticos.
   - **Traducción:** tabla de reglas de traducción y salida.
3. **Lenguaje y gramática** (`/lenguaje`) — referencia del DSL:
   - alfabeto, tokens con su ER, G completa, precedencias;
   - ejemplos que se pueden copiar al editor;
   - y la diferencia entre compilador y transpilador.
4. **Reglas** (`/reglas`):
   - `DataTable` con nombre, prioridad, acción (chip de color), estado, versión y fecha.
   - Detalle con historial de compilaciones.
   - Botones Nueva regla (abre Compilar), Activar y Desactivar.
5. **Simulación** (`/simulacion`):
   - formulario con n de transacciones y semilla;
   - botón Ejecutar con progreso;
   - resultados en KPIs (bloqueadas, en revisión, permitidas y latencia p50/p95);
   - tabla de muestra con la regla aplicada en cada transacción.
6. **Dashboard** (`/dashboard`):
   - KPIs: reglas activas, compilaciones de hoy, % exitosas y p95 de compilación.
   - Gráficos: compilaciones ok/error en el tiempo (línea), errores por fase y código (barras), decisiones (dona) y latencia (histograma).
7. **Reportes** (`/reportes`) — lista de compilaciones con descarga del PDF y vista previa.

## 7. Estados y feedback

- **Carga:** skeletons del tamaño final (sin saltos de layout) y spinner en el botón Compilar.
- **Éxito:** toast "Regla compilada en 1,4 ms" y stepper en verde.
- **Error de red:** banner rojo en la tarjeta con el botón Reintentar.
- **Vacío:** `EmptyState` con acción ("Escribe tu primera regla o carga un archivo .cnl").
- **Validación en vivo:** con 400 ms de debounce se llama a `/compilar` sin traducción y se actualizan los marcadores del editor.

## 8. Accesibilidad y calidad

- Foco visible siempre. Orden de tabulación lógico. `aria-live="polite"` en el stepper y en los toasts.
- Los colores nunca son la única señal: cada estado lleva ícono y texto.
- Lighthouse ≥ 90 en Accesibilidad y Buenas prácticas.
- `data-testid` en: `btn-compilar`, `editor`, `stepper`, `tab-sql`, `codigo-sql`, `tab-lexico`, `tabla-tokens`, `tab-sintactico`, `arbol-sintactico`, `tab-semantico`, `arbol-semantico`, `diagnosticos`, `btn-pdf`, `tabla-reglas`, `btn-simular`, `kpi-*` (para Selenium).

## 9. Estructura de `web/`

```
web/src/
├─ app/            router.tsx, providers.tsx, layout/ (AppShell, Sidebar, PageHeader)
├─ components/     ui/ (shadcn) + componentes de la sección 5
├─ features/
│  ├─ compilar/    CompilarPage, useCompilar, editor/ (lenguaje Monaco, tema), builder/
│  ├─ proceso/     LexicoTab, SintacticoTab, SemanticoTab, TraduccionTab
│  ├─ lenguaje/    LenguajePage
│  ├─ reglas/      ReglasPage, ReglaDetalle
│  ├─ simulacion/  SimulacionPage
│  ├─ dashboard/   DashboardPage, charts/
│  └─ reportes/    ReportesPage
├─ api/            client.ts (fetch tipado), types.ts (generados desde OpenAPI con openapi-typescript)
├─ styles/         globals.css (tokens), monaco-theme.ts
└─ test/           Vitest + Testing Library
```

## 10. Criterios de aceptación visual (se revisan en las pausas del plan)

- [ ] La pantalla Compilar coincide con el prototipo (layout, colores, tipografía y jerarquía).
- [ ] Stepper, diagnósticos y resaltado del editor funcionan con L01, S02 y E02 del corpus.
- [ ] Los autómatas y árboles se ven nítidos, con zoom y descarga.
- [ ] Modo oscuro sin problemas de contraste.
- [ ] A 1280 px, 1024 px y 768 px no hay scroll horizontal ni cortes.
- [ ] Lighthouse Accesibilidad ≥ 90.

## 11. Ajustes visuales de la Fase 7

Capa visual sobre los tokens de la sección 3 (no cambia la paleta ni los componentes de la sección 5):

- **Tipografía:** Space Grotesk (500/700) para el logo, títulos de página, de tarjeta y cifras de KPI; Inter y JetBrains Mono siguen para el cuerpo y el código.
- **Gradient mesh:** tres manchas difusas fijas detrás de la app (`--malla-a/b/c`, con variante oscura).
- **Glassmorphism:** clase `.vidrio` en tarjetas, KPI, stepper, popovers y sidebar. Las tablas, el editor y los bloques de código no la usan, para conservar el contraste AA.
- **Blueprint:** clase `.plano` en Proceso interno y en el visor de diagramas.
- **Liquid morph:** el indicador de la pantalla activa de la sidebar y la fase en curso del stepper.
- **Acceso de demostración (`/login`):** un solo usuario, solo visual (`sessionStorage`; no protege la API). Incluye partículas, ASCII art, kinetic type y una ilustración isométrica de las cuatro fases. Todo respeta `prefers-reduced-motion`.
