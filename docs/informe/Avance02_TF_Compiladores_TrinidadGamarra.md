“Año de la Esperanza y el Fortalecimiento de la Democracia” 

## **UNIVERSIDAD SAN IGNACIO DE LOYOLA** 

**Facultad de Ingeniería e Inteligencia Artificial** 

Escuela Profesional de Ingeniería de Software 



<!-- Start of picture text -->
UNIVERSIDAD<br>SAN IGNACIO<br>DE LOYOLA<br><!-- End of picture text -->

### **Trabajo Final del Curso de Compiladores** 

Diseño de un **DSL con verificación sintáctica y semántica** para reducir **errores en reglas antifraude** de **pasarelas de pago peruanas** 

#### **Curso: Compiladores** 

Estudiante: Trinidad Gamarra, Sebastian Alejandro **(2310248)** 

Docente: Delgado Enríquez, Héctor Odín 

_Orcid docente: 0000-0003-2112-1349_ 

**Lima, Perú — 2026** 

_Segundo avance — Avance 02 (Análisis, Diseño, Desarrollo y Pruebas)_ 

# **Índice**

_Cada título es un enlace; el número es la página del informe en Word._

- **[Agradecimiento](#agradecimiento)** · 4
- **[c) Introducción al proyecto](#c-introducción-al-proyecto)** · 5
- **[d) Resumen](#d-resumen)** · 7
- **[e) Descripción del caso de estudio](#e-descripción-del-caso-de-estudio)** · 8
  - [Título del proyecto](#título-del-proyecto) · 8
  - [Planteamiento del problema](#planteamiento-del-problema) · 8
    - [Matriz de brechas — Diagrama de Ishikawa](#matriz-de-brechas--diagrama-de-ishikawa) · 12
  - [Problemática](#problemática) · 13
  - [Justificación](#justificación) · 13
  - [Áreas de la organización, procesos y organigrama](#áreas-de-la-organización-procesos-y-organigrama) · 14
- **[f) Objetivos](#f-objetivos)** · 15
  - [Objetivo general](#objetivo-general) · 15
  - [Objetivos específicos](#objetivos-específicos) · 15
- **[Marco teórico](#marco-teórico)** · 16
    - [Lenguaje de Dominio Específico (DSL)](#lenguaje-de-dominio-específico-dsl) · 16
    - [Autómatas finitos (AFND y AFD)](#autómatas-finitos-afnd-y-afd) · 16
    - [Gramática Libre de Contexto (GLC) y Árbol de Sintaxis Abstracta (AST)](#gramática-libre-de-contexto-glc-y-árbol-de-sintaxis-abstracta-ast) · 16
    - [Análisis semántico y tabla de símbolos](#análisis-semántico-y-tabla-de-símbolos) · 16
    - [Metacompiladores y generadores de analizadores](#metacompiladores-y-generadores-de-analizadores) · 16
- **[Metodología de implementación del proyecto](#metodología-de-implementación-del-proyecto)** · 18
  - [Modelo de ciclo de vida del desarrollo de software en cascada (Waterfall)](#modelo-de-ciclo-de-vida-del-desarrollo-de-software-en-cascada-waterfall) · 19
- **[g) Desarrollo del proyecto](#g-desarrollo-del-proyecto)** · 20
  - [1. Análisis](#1-análisis) · 20
    - [Requerimientos funcionales](#requerimientos-funcionales) · 20
    - [Requerimientos no funcionales](#requerimientos-no-funcionales) · 21
    - [Modelamiento formal (Parte 1 — Modelar)](#modelamiento-formal-parte-1--modelar) · 22
      - [Alfabeto (Σ)](#alfabeto-σ) · 22
      - [Cadenas](#cadenas) · 22
      - [Lenguaje (L)](#lenguaje-l) · 22
      - [Expresiones regulares](#expresiones-regulares) · 22
      - [Autómata Finito No Determinista (AFND)](#autómata-finito-no-determinista-afnd) · 24
      - [Autómata Finito Determinista (AFD)](#autómata-finito-determinista-afd) · 24
      - [Tabla de transición del AFD](#tabla-de-transición-del-afd) · 25
      - [Autómatas complementarios (AFND y AFD)](#autómatas-complementarios-afnd-y-afd) · 25
    - [Tokens, lexemas, gramática y árbol sintáctico](#tokens-lexemas-gramática-y-árbol-sintáctico) · 29
      - [Gramática Libre de Contexto (GLC)](#gramática-libre-de-contexto-glc) · 29
      - [Derivación](#derivación) · 30
      - [Árbol de Sintaxis Abstracta (AST)](#árbol-de-sintaxis-abstracta-ast) · 31
  - [2. Diseño](#2-diseño) · 31
    - [Nombre y naturaleza de la solución](#nombre-y-naturaleza-de-la-solución) · 32
    - [Ubicación del compilador en el proceso empresarial](#ubicación-del-compilador-en-el-proceso-empresarial) · 32
    - [Gramática libre de contexto formal G = (V, T, P, S)](#gramática-libre-de-contexto-formal-g--v-t-p-s) · 33
      - [Derivación con la gramática versión 2](#derivación-con-la-gramática-versión-2) · 35
      - [Árbol sintáctico](#árbol-sintáctico) · 36
    - [Especificación para el metacompilador (ANTLR 4)](#especificación-para-el-metacompilador-antlr-4) · 37
    - [Diseño del análisis semántico](#diseño-del-análisis-semántico) · 38
    - [Esquema de traducción (DSL → T-SQL, Python y JSON)](#esquema-de-traducción-dsl--t-sql-python-y-json) · 41
    - [Diseño del manejo de errores](#diseño-del-manejo-de-errores) · 42
    - [Arquitectura de la solución](#arquitectura-de-la-solución) · 43
    - [Diseño de la base de datos](#diseño-de-la-base-de-datos) · 45
    - [Diseño de la interfaz](#diseño-de-la-interfaz) · 46
  - [3. Desarrollo](#3-desarrollo) · 47
    - [Automatización mediante metacompilador](#automatización-mediante-metacompilador) · 48
    - [Estructura modular del proyecto](#estructura-modular-del-proyecto) · 48
    - [Integración de los componentes](#integración-de-los-componentes) · 48
    - [Evidencias de ejecución](#evidencias-de-ejecución) · 49
  - [4. Pruebas](#4-pruebas) · 49
    - [Selección de la herramienta de automatización y validación](#selección-de-la-herramienta-de-automatización-y-validación) · 49
    - [Corpus de prueba](#corpus-de-prueba) · 50
    - [Validación de los requerimientos funcionales](#validación-de-los-requerimientos-funcionales) · 50
    - [Validación de los requerimientos no funcionales](#validación-de-los-requerimientos-no-funcionales) · 50
    - [Lista de verificación (checklist)](#lista-de-verificación-checklist) · 51
- **[Discusión](#discusión)** · 52
- **[Resultados](#resultados)** · 55
- **[h) Conclusiones y recomendaciones](#h-conclusiones-y-recomendaciones)** · 57
  - [Conclusiones](#conclusiones) · 57
  - [Recomendaciones](#recomendaciones) · 57
- **[Referencias](#referencias)** · 58
- **[Anexos](#anexos)** · 60
  - [Anexo A. Extracto del corpus de prueba](#anexo-a-extracto-del-corpus-de-prueba) · 60
  - [Anexo B. Matriz de trazabilidad objetivo – requerimiento – código – prueba](#anexo-b-matriz-de-trazabilidad-objetivo--requerimiento--código--prueba) · 60

# **Agradecimiento** 

El autor expresa su agradecimiento a la Universidad San Ignacio de Loyola y a la Facultad de Ingeniería e Inteligencia Artificial por brindar las condiciones académicas necesarias para el desarrollo del presente trabajo final. Asimismo, extiende su reconocimiento al docente Héctor Odín Delgado Enríquez, por el acompañamiento y la orientación constante a lo largo del curso de Compiladores, cuyas observaciones permitieron perfilar con mayor rigor técnico la propuesta de Lenguaje de Dominio Específico aquí planteada. Finalmente, un agradecimiento a la familia del autor, por el respaldo sostenido durante el desarrollo de la investigación. 

3 

# **c) Introducción al proyecto** 

En los últimos años, el sector financiero mundial experimentó una transformación acelerada impulsada por la digitalización de los medios de pago, lo que convirtió a las pasarelas electrónicas y a las billeteras digitales en piezas centrales de la economía cotidiana de millones de usuarios. Esta relevancia creciente del comercio electrónico y de los pagos instantáneos explicó por qué la seguridad transaccional pasó a ocupar un lugar prioritario dentro de las agendas tecnológicas de bancos, fintechs y entes reguladores. Sin embargo, la industria financiera peruana continuó sustentando buena parte de sus mecanismos antifraude en motores de reglas codificados de manera rígida dentro de lenguajes de propósito general, o bien delegó dicha responsabilidad a modelos de aprendizaje automático que operaron como cajas negras difíciles de auditar. Esta situación generó una dependencia estructural respecto de equipos de programación especializados, retrasó la incorporación de nuevas políticas de bloqueo ante amenazas emergentes y expuso a las plataformas transaccionales a fallas derivadas de errores de tipado o de lógica que solo se manifestaban una vez desplegado el sistema en producción. Frente a este panorama, surgió la interrogante que orientó la presente investigación: ¿de qué manera el diseño de un Lenguaje de Dominio Específico dotado de verificación sintáctica y semántica podría permitir que los analistas de negocio definieran y validaran reglas antifraude de forma ágil y segura, sin comprometer la estabilidad de las pasarelas de pago peruanas? La pertinencia de abordar este problema radicó en que un compilador validador reduciría el riesgo de fallas catastróficas en producción, democratizaría la configuración de reglas de bloqueo entre perfiles no técnicos y aportaría un mecanismo determinista y auditable que las entidades reguladoras pudieran fiscalizar con mayor facilidad. En consecuencia, el estudio se propuso diseñar e implementar un Lenguaje de Dominio Específico con verificación sintáctica y semántica que permitiera a los analistas antifraude definir reglas de bloqueo transaccional de manera autónoma, segura y compilable, aplicable a pasarelas de pago del ecosistema fintech peruano. Para alcanzar dicho propósito, se plantearon objetivos orientados a modelar formalmente el vocabulario transaccional mediante alfabetos, expresiones regulares y autómatas; construir una gramática libre de contexto capaz de representar la estructura de las reglas; automatizar la generación del analizador léxico y sintáctico mediante herramientas de metacompilación; e integrar un módulo de análisis semántico que validara la coherencia de tipos antes de compilar cada regla. La revisión de la literatura científica de acceso abierto publicada entre 

4 

2020 y 2025 mostró que, si bien existían experiencias previas de lenguajes de dominio específico para contratos financieros y legales, propuestas para formalizar regulaciones mediante lenguajes controlados y modelos de aprendizaje automático para la detección de fraude, ninguna de ellas combinó de forma simultánea la validación semántica formal con la latencia mínima que exige la evaluación transaccional en tiempo real, lo cual constituyó el vacío de conocimiento que fundamentó el presente proyecto. Por tratarse de una investigación de naturaleza aplicada y de desarrollo tecnológico, **no se formuló una hipótesis de relación causal entre variables, dado que el estudio no buscó contrastar una predicción estadística sino demostrar la viabilidad técnica de la solución propuesta mediante casos de prueba ejecutables.** 

5 

# **d) Resumen** 

Las pasarelas de pago peruanas configuraban sus reglas antifraude en código de propósito general o las delegaban a modelos poco explicables, lo que permitía que reglas mal formadas llegaran a producción. El estudio tuvo como objetivo desarrollar un DSL con verificación sintáctica y semántica para reducir los errores en dichas reglas. La investigación fue de tipo aplicada, con enfoque cuantitativo y diseño preexperimental, y siguió el ciclo de vida en cascada. La muestra estuvo conformada por un corpus de 60 reglas (30 válidas y 30 inválidas) y 10 000 transacciones simuladas. Como instrumentos se emplearon pruebas automatizadas con pytest, Postman y Selenium, el análisis estático de SonarQube y una lista de verificación de requerimientos. Los resultados mostraron que el compilador rechazó el 100 % de las reglas inválidas, aceptó el 100 % de las válidas y analizó cada regla en 1,04 ms (percentil 95). Se concluyó que la verificación formal previa al despliegue permitió a los analistas definir reglas antifraude seguras y auditables sin comprometer la latencia transaccional. 

_Palabras clave: lenguaje de dominio específico, compilador, análisis semántico, ANTLR, detección de fraude._ 

6 

# **e) Descripción del caso de estudio** 

### **Título del proyecto** 

Diseño de un DSL con verificación sintáctica y semántica para reducir errores en reglas antifraude de pasarelas de pago peruanas (2026). 

El título, de 19 palabras, explicita sus cuatro componentes: el sustantivo abstracto de acción («Diseño»); la variable independiente o solución propuesta, un DSL con verificación sintáctica y semántica (en azul); el conector «para reducir», que establece la relación causa–efecto con la variable dependiente, los errores en reglas antifraude (en rojo); y el contexto del estudio, las pasarelas de pago peruanas (en verde). 

### **Planteamiento del problema** 

A continuación se sintetizan seis antecedentes de investigación de acceso abierto (2020-2025) que abordan un vacío de conocimiento similar al planteado en este proyecto: dos de alcance internacional, dos desarrollados en América y dos de carácter nacional. 

Lamela Seijas, Nemish, Smith y Thompson (2020) publicaron un artículo científico titulado "Marlowe: Implementing and Analysing Financial Contracts on Blockchain". El objetivo del estudio consistió en desarrollar un lenguaje de dominio específico embebido en Haskell que permitiera especificar y verificar formalmente contratos financieros ejecutados sobre una red blockchain. Para ello, los autores limitaron de forma deliberada las construcciones del lenguaje y lo desplegaron sobre el entorno de ejecución asíncrona propio de los contratos inteligentes, en el contexto de la programación de instrumentos financieros descentralizados, donde los errores lógicos habían provocado pérdidas económicas significativas. Entre los resultados, se demostró que restringir la expresividad del lenguaje mediante una gramática cerrada garantizaba matemáticamente la terminación del contrato y la conservación del valor transferido. Los autores concluyeron que un DSL fuertemente tipado reduce de forma sustancial el riesgo de fallas catastróficas en entornos financieros, aunque su arquitectura permaneció acoplada a la latencia propia de una blockchain, sin resolver la evaluación síncrona de baja latencia que exige una pasarela de pago. 

Li, Hu, Li, Lu y Ai (2024) publicaron un artículo científico en la revista Journal of King Saud University – Computer and Information Sciences titulado "A formal specification 

7 

language and automatic modeling method of asset securitization contract". El propósito de la investigación fue lograr que los profesionales financieros redactaran por sí mismos contratos de titulización de activos, sin depender de programadores, y que esos contratos pudieran verificarse formalmente antes de ejecutarse. Con ese fin, los autores ampliaron un lenguaje de dominio específico llamado AS-SC, cuya sintaxis definieron en una notación tipo BNF, y diseñaron un método de conversión automática, denominado AS2EB, que traduce cada contrato escrito en AS-SC a un modelo formal en Event-B verificable en la plataforma Rodin; como caso de estudio tomaron un contrato de titulización de créditos y, además, tres casos reales de distintos escenarios del mercado chino de titulización. En promedio, cerca del 88 % del código del modelo formal se generó de forma automática, y las obligaciones de prueba revelaron restricciones que faltaban en el contrato original, como la posibilidad de que un saldo quedara en negativo. Los autores concluyeron que combinar un lenguaje cercano al experto financiero con la verificación formal eleva la confiabilidad de los contratos y reduce los ciclos de comunicación entre especialistas y programadores. Con todo, la verificación se efectúa fuera de línea, sobre modelos orientados a blockchain y con ajustes manuales, por lo que no atiende la validación inmediata de reglas que requiere una pasarela de pagos en funcionamiento. 

Sharifi, Parvizimosaed, Amyot, Logrippo y Mylopoulos (2020) publicaron un artículo científico titulado "Symboleo: Towards a Specification Language for Legal Contracts". El objetivo del estudio consistió en construir un lenguaje de especificación formal capaz de traducir cláusulas de cumplimiento redactadas en lenguaje natural hacia estructuras computables, sin intervención directa de programadores. La metodología se basó en el modelado declarativo de activos, eventos y obligaciones mediante máquinas de estado persistentes, en el contexto de contratos legales de cumplimiento corporativo en Norteamérica. Los resultados mostraron que la aproximación léxica al lenguaje del experto de negocio facilitó la comprensión y modificación de las reglas por parte de analistas no técnicos. Se concluyó que la ontología del dominio constituye un componente esencial para acercar el DSL al usuario final, si bien el sostenimiento de estados a lo largo de periodos prolongados generó un costo de memoria incompatible con la evaluación instantánea que requiere una transacción de pago. 

Dos Santos y Muniz Silva (2025), investigadores del Instituto de Pesquisas Tecnológicas de São Paulo, presentaron una ponencia científica en el VIII Congreso Nacional de Innovación y Tecnología (INOVA 2025), realizado en Brasil, titulada "Método para 

8 

estruturação de regulamentos financeiros em SBVR-SE orientado por ontologias e LLMs para GRC". La investigación tuvo como finalidad proponer un método para convertir los textos regulatorios del sector financiero, escritos en lenguaje natural, en reglas formales y auditables bajo el estándar SBVR-SE (Semantics of Business Vocabulary and Business Rules – Structured English). El método se estructuró en seis etapas que combinan técnicas deterministas, la taxonomía de reglas de negocio de Witt y modelos de lenguaje de gran tamaño guiados por ingeniería de prompts, y se apoyó en una revisión de trabajos publicados entre 2018 y 2024 en ACM, IEEE, ScienceDirect, Springer y Web of Science, dentro del ámbito de gobierno, riesgo y cumplimiento (GRC) de instituciones financieras sujetas a normas del Code of Federal Regulations de Estados Unidos. Los autores advirtieron que los procesos de cumplimiento siguen siendo, en su mayoría, manuales, reactivos y propensos a errores, y que las propuestas previas trataban cada cláusula como un elemento aislado y no publicaban ni sus datos ni su código. Concluyeron que representar las reglas en un lenguaje controlado y trazable facilita su automatización y reutilización, aunque reconocieron que el método todavía no había sido implementado ni probado y que los modelos de lenguaje presentan sesgos, imprecisiones y escasa explicabilidad; en consecuencia, la propuesta no llega a contar con un analizador que compruebe la validez de cada regla antes de ponerla en marcha. 

Dávila-Morán et al. (2023), docentes de la Universidad Continental, la Universidad San Ignacio de Loyola, la Universidad Peruana de Ciencias Aplicadas, la Universidad Norbert Wiener y la Universidad Nacional Hermilio Valdizán, publicaron un artículo científico en la revista Data and Metadata titulado "Aplicación de modelos de aprendizaje automático en la detección de fraudes en transacciones financieras". El objetivo del estudio fue evaluar el rendimiento de técnicas de aprendizaje automático, como Random Forest y las redes neuronales convolucionales, para identificar transacciones fraudulentas en tiempo real. En cuanto al método, el equipo trabajó con un conjunto de datos reales de transacciones procedentes de varias instituciones, aplicó imputación múltiple y transformación de variables, y entrenó y optimizó modelos de Random Forest, redes neuronales convolucionales, Naive Bayes y regresión logística, cuyo desempeño se midió principalmente con la puntuación F1, en un escenario marcado por el aumento del fraude financiero y su impacto en la confianza de los clientes. Random Forest alcanzó la puntuación F1 promedio más alta (0,956) y, junto con las redes convolucionales, superó el umbral del 95 %; aun así, se estimó que los modelos detectaban alrededor del 45 % de las 

9 

transacciones fraudulentas. Los autores concluyeron que estos modelos son eficaces para detectar fraude en tiempo real y que su desempeño respalda su uso para reforzar la seguridad financiera. No obstante, el estudio no abordó cómo los analistas podrían expresar, revisar o auditar sus propias reglas de bloqueo, dado que la decisión quedó por completo en manos de modelos probabilísticos. 

Fernández-Alburuqueque, Guerrero-Manayay y Sánchez-Goycochea (2025), de la Universidad Tecnológica del Perú, presentaron una ponencia científica en la 23.ª LACCEI International Multi-Conference for Engineering, Education, and Technology titulada "Efectividad del aprendizaje automático en la detección del fraude. Una revisión sistemática". El objetivo fue identificar cuáles son los modelos de aprendizaje automático más efectivos para detectar transacciones fraudulentas. Siguiendo el protocolo PRISMA, los autores recuperaron 78 artículos de Scopus y Web of Science publicados entre 2022 y 2024, de los cuales 39 cumplieron los criterios de inclusión, y los analizaron a partir de tres preguntas sobre los criterios de fraude, los modelos empleados y las métricas de efectividad, ante la creciente preocupación de personas, empresas e instituciones financieras por el fraude en pagos electrónicos. Los resultados mostraron que el tiempo y el monto son los criterios más usados para calificar una transacción como fraudulenta, que SMOTE fue la técnica de balanceo predominante y que modelos como LSTM, redes neuronales artificiales, XGBoost y Random Forest alcanzaron exactitudes de entre 0,96 y 1. Se concluyó que estas técnicas brindan soluciones sólidas, aunque su adopción implica sobrecarga de comunicación, costos operativos elevados, inversión en infraestructura y la dificultad de cumplir con la normativa de protección de datos. La revisión, además, se centró en la precisión de los modelos y no examinó la validación formal de las reglas de negocio que operan junto a ellos. 

Al contrastar los seis antecedentes se advirtió un denominador común: en ámbitos tan distintos como los contratos financieros sobre blockchain, la titulización de activos, los contratos legales, el cumplimiento regulatorio y la detección de fraude, todos intentaron sacar la lógica de negocio del código imperativo o del criterio manual para expresarla de una manera más formal, verificable o automatizable, ya fuera mediante lenguajes de dominio específico, modelos formales, lenguajes controlados o algoritmos de aprendizaje automático. Sin embargo, ninguno reunió en una misma propuesta tres condiciones: una verificación sintáctica y semántica de cada regla antes de su ejecución, una evaluación inmediata y sin estado persistente de cada transacción, y una sintaxis cercana al 

10 

vocabulario del analista antifraude que no programa. Los lenguajes formales revisados quedaron atados a blockchain o a verificaciones fuera de línea, la propuesta de reglas controladas no llegó a implementarse y los estudios peruanos confiaron la decisión a modelos probabilísticos difíciles de auditar. Este vacío se vinculó de manera directa con el problema del proyecto, ya que las pasarelas de pago peruanas carecían de un compilador que asegurara, antes del despliegue, la corrección de las reglas antifraude redactadas por los analistas, sin sacrificar la latencia ni la disponibilidad del sistema transaccional. 

#### **_Matriz de brechas — Diagrama de Ishikawa_** 

La siguiente representación agrupa, a manera de espina de pescado, las causas (vacíos de conocimiento de cada antecedente) que convergen en la consecuencia central identificada. 

|**CAUSAS (v**<br>**Antec. 1 (Internacional —**<br>**Marlowe): acoplamiento a**<br>**ejecución asíncrona**<br>**blockchain, sin latencia**<br>**mínima.**|**acío de conocimiento por an**<br>**Antec. 2 (Internacional —**<br>**AS-SC/Event-B):**<br>**verificación formal fuera**<br>**de línea, orientada a**<br>**blockchain y con ajustes**<br>**manuales.**|**tecedente)**<br>**Antec. 3 (América —**<br>**Symboleo): dependencia**<br>**de máquinas de estado**<br>**persistentes; sobrecosto de**<br>**memoria.**|**CONSECUENCIA**<br>**Ausencia de un DSL con**<br>**verificación sintáctica y**<br>**semántica que permita a**<br>**los analistas de negocio**<br>|
|---|---|---|---|
|**Antec. 4 (América —**<br>**SBVR-SE): formalización**<br>**de reglas no implementada**<br>**ni validada; LLM poco**<br>**explicables.**|**Antec. 5 (Perú — Modelos**<br>**ML): decisión delegada a**<br>**modelos probabilísticos,**<br>**sin reglas auditables por**<br>**el analista.**|**Antec. 6 (Perú — Revisión**<br>**sistemática): foco en la**<br>**exactitud de los modelos,**<br>**sin validación formal de**<br>**reglas y con altos costos**<br>**de adopción.**|**definir y validar reglas**<br>**antifraude de forma ágil,**<br>**segura y de baja latencia**<br>**en las pasarelas de pago**<br>**peruanas.**|



Para completar las espinas secundarias del diagrama de Ishikawa, la siguiente tabla desagrega las dos sub-causas que originaron el vacío de conocimiento de cada antecedente. 

_Sub-causas del vacío de conocimiento por antecedente_ 

|**Antecedente**|**Sub-causa 1**|**Sub-causa 2**|
|---|---|---|
|1. Lamela Seijas et al. (2020) —<br>Marlowe|Ejecución asíncrona ligada a la<br>cadena de bloques.|Validación orientada a contratos y<br>no a transacciones en línea.|
|2. Li et al. (2024) — AS-SC /<br>Event-B|Verificación formal fuera de línea<br>(Rodin).|Ajustes manuales del modelo<br>generado.|
|3. Sharifi et al. (2020) —<br>Symboleo|Estados persistentes de larga<br>duración.|Sin compilación a código<br>ejecutable de baja latencia.|
|4. Dos Santos y Muniz Silva<br>(2025) — SBVR-SE|Método propuesto, no<br>implementado ni probado.|Dependencia de LLM con baja<br>explicabilidad.|
|5. Dávila-Morán et al. (2023) —<br>ML|Decisión delegada a modelos<br>probabilísticos.|El analista no puede expresar ni<br>auditar sus reglas.|
|6. Fernández-Alburuqueque et al.<br>(2025) — RSL|Foco exclusivo en la exactitud de<br>los modelos.|Altos costos de adopción e<br>infraestructura.|



11 

### **Problemática** 

En el contexto actual del sector fintech, las organizaciones que operaban pasarelas de pago y billeteras digitales enfrentaron desafíos crecientes por la sofisticación del fraude transaccional y la rigidez de sus motores de reglas, lo que afectó la capacidad de respuesta de los equipos de riesgo y preocupó a las áreas de cumplimiento. En el Perú, buena parte de las reglas antifraude se codificaba directamente en lenguajes de propósito general o se delegaba a modelos de aprendizaje automático poco explicables, situación que restó agilidad a la configuración y trazabilidad regulatoria. Según la revisión sistemática de Fernández-Alburuqueque et al. (2025), que analizó 39 estudios de Scopus y Web of Science, la investigación reciente se concentró en la exactitud de los modelos, mientras que su adopción enfrentó costos elevados y exigencias normativas; además, Dávila-Morán et al. (2023) estimaron que los modelos evaluados detectaban alrededor del 45 % de las transacciones fraudulentas. De mantenerse esta situación, podrían producirse caídas del sistema transaccional o fallos de tipo fail-open, con impacto directo en la confianza de los usuarios y en la reputación de las entidades. A pesar de los esfuerzos en analítica avanzada, persistió una brecha en la validación formal de las reglas previa a su despliegue, por lo que resultó necesaria la implementación de un compilador validador. En este contexto, resultó pertinente analizar la relación entre el diseño de un DSL con verificación sintáctica y semántica (variable independiente) y los errores en las reglas antifraude desplegadas en producción (variable dependiente). 

### **Justificación** 

Desde el punto de vista teórico, el proyecto aportó evidencia aplicada sobre la vigencia de la Teoría de Compiladores fuera del ámbito de los lenguajes de programación de propósito general, extendiéndola a un dominio de alto impacto económico como el financiero. Desde el punto de vista práctico, la solución propuesta redujo la dependencia de los analistas antifraude respecto de equipos de programación especializados, permitiéndoles definir y modificar reglas de bloqueo sin comprometer la estabilidad del sistema transaccional. Desde el punto de vista metodológico, el proyecto proporcionó un procedimiento replicable —modelamiento formal, análisis léxico-sintáctico, automatización mediante metacompiladores y validación semántica— que otras instituciones financieras podrían adaptar a sus propios catálogos de reglas. 

12 

### **Áreas de la organización, procesos y organigrama** 

Para efectos de la simulación del proceso empresarial, el proyecto se enmarcó en una entidad fintech representativa del sector de pasarelas de pago peruano, considerando las siguientes áreas involucradas: Gerencia de Riesgos y Cumplimiento, Área de Prevención del Fraude, Área de Tecnología y Desarrollo, y Área de Operaciones de Pago. 

- **Procesos principales:** autorización de transacciones, evaluación de riesgo transaccional y gestión del ciclo de vida de las reglas antifraude. 

- **Subprocesos:** captura y validación de los datos del pago, aplicación del motor de reglas compilado, registro de bloqueos o aprobaciones, y actualización periódica de reglas por parte de los analistas. 



<!-- Start of picture text -->
si_pl revisionBloqueomanual/<br>transaccionInicio de datosCaptura del pagode antifraude (OSL)Motor de reglas activada?Regla no ‘Autorzacion<br>y liquidacion<br><!-- End of picture text -->

_Figura 1. Proceso general del negocio: evaluación antifraude en una transacción de pago._ 



<!-- Start of picture text -->
Gerencia de Riesgos<br>y Cumplimiento<br>Area de Prevencion Area de Tecnologia Area de Operaciones<br>del Fraude y Desarrollo de Pago<br>Analistas Arquitectos e<br>antifraude ingenieros de software<br><!-- End of picture text -->

_Figura 2. Organigrama referencial del área de riesgos y prevención del fraude._ 

13 

# **f) Objetivos** 

### **Objetivo general** 

**Desarrollar** un DSL con verificación sintáctica y semántica para reducir los errores en las reglas antifraude redactadas por analistas de pasarelas de pago peruanas, 2026. 

### **Objetivos específicos** 

- **OE1:** Modelar el vocabulario transaccional mediante expresiones regulares, AFND y AFD que reconozcan el 100 % de las categorías léxicas en 2026-II. 

- **OE2:** Definir los tokens y la GLC no ambigua del DSL que derive el 100 % de reglas válidas en 2026-II. 

- **OE3:** Automatizar el lexer y parser del DSL con ANTLR 4, analizando cada regla en menos de 10 ms en 2026-II. 

- **OE4:** Integrar un analizador semántico con tabla de símbolos que detecte el 100 % de los errores semánticos del corpus en 2026-II. 

- **OE5:** Validar el compilador y su traducción a SQL mediante pruebas automatizadas que rechacen el 100 % de reglas inválidas en 2026-II. 

_Pirámide de objetivos (OG—OE)_ 

|**OG**<br>**OE5**<br>**OE4**<br>**OE3**<br>**OE2**<br>**OE1**|
|---|



_Nota: el objetivo general sigue la estructura verbo de alto nivel (negrita) + variable independiente (azul) + variable dependiente (rojo) + población y contexto (verde). Cada OE inicia con verbo en infinitivo, contiene entre 12 y 20 palabras y es cuantificable (SMART): la frase clave se resalta en azul, la frase medible en rojo y el tiempo en verde. La suma progresiva de los cinco objetivos específicos permite alcanzar el objetivo general._ 

14 

# **Marco teórico** 

#### **_Lenguaje de Dominio Específico (DSL)_** 

Un Lenguaje de Dominio Específico es un lenguaje de programación con expresividad deliberadamente acotada a un dominio particular, lo que le permite ganar en claridad y en seguridad de verificación frente a un lenguaje de propósito general (Fowler, 2010). En el presente proyecto, el DSL restringió su vocabulario a las primitivas propias de la evaluación antifraude, tales como montos, países de origen y acciones de bloqueo. 

#### **_Autómatas finitos (AFND y AFD)_** 

Los autómatas finitos son modelos matemáticos capaces de reconocer lenguajes regulares mediante un conjunto finito de estados y transiciones. Un Autómata Finito No Determinista (AFND) admite múltiples transiciones posibles ante un mismo símbolo, mientras que un Autómata Finito Determinista (AFD) —obtenido típicamente por conversión del AFND— garantiza una única transición por símbolo y estado, propiedad que simplifica su implementación en el analizador léxico (Hopcroft, Motwani y Ullman, 2007). 

#### **_Gramática Libre de Contexto (GLC) y Árbol de Sintaxis Abstracta (AST)_** 

Una Gramática Libre de Contexto define, mediante reglas de producción, la estructura sintáctica válida de las cadenas de un lenguaje. A partir de sus derivaciones, el analizador sintáctico construye un Árbol de Sintaxis Abstracta que representa jerárquicamente los componentes de una expresión, eliminando la ambigüedad estructural propia del texto plano (Aho, Lam, Sethi y Ullman, 2007). 

#### **_Análisis semántico y tabla de símbolos_** 

El análisis semántico verifica que una cadena sintácticamente válida sea también consistente en cuanto a significado, principalmente mediante la comprobación de tipos y el uso de una tabla de símbolos que registra los identificadores declarados y sus atributos. Esta fase permite detectar, antes de la ejecución, errores como la comparación de un identificador numérico contra un valor de tipo cadena (Aho, Lam, Sethi y Ullman, 2007). 

#### **_Metacompiladores y generadores de analizadores_** 

Los metacompiladores o generadores de analizadores automatizan la construcción del lexer y del parser a partir de una especificación formal, evitando la codificación manual de autómatas y tablas de análisis. Herramientas como ANTLR permiten declarar la gramática 

15 

y obtener automáticamente el código fuente del analizador en distintos lenguajes anfitriones (Parr, 2013). 

16 

# **Metodología de implementación del proyecto** 

Se compararon tres metodologías de desarrollo de software aplicables a la construcción de un compilador académico: el modelo en cascada o Waterfall, la metodología ágil Scrum y el Proceso Unificado Racional (RUP). 

**Waterfall (cascada).** Organiza el desarrollo en fases secuenciales —requerimientos, diseño, implementación, pruebas y mantenimiento—, de modo que cada fase inicia cuando la anterior ha sido revisada y aprobada, lo que favorece la planificación y la trazabilidad documental (Sommerville, 2016). 

**Scrum.** Es un marco de trabajo ágil que organiza el desarrollo en iteraciones de duración fija, denominadas sprints, al final de las cuales se entrega un incremento funcional; se apoya en roles (Product Owner, Scrum Master y desarrolladores), eventos y artefactos como el Product Backlog (Schwaber y Sutherland, 2020). 

**RUP (Proceso Unificado Racional).** Es un proceso iterativo e incremental dirigido por casos de uso y centrado en la arquitectura, que divide el ciclo de vida en las fases de inicio, elaboración, construcción y transición, cada una con disciplinas y artefactos definidos (Kruchten, 2004). 

La tabla siguiente compara las tres alternativas según los criterios relevantes para el proyecto. 

|**Criterio**|**Waterfall (Cascada)**|**Scrum (Ágil)**|**RUP**|
|---|---|---|---|
|Enfoque|Secuencial, por fases<br>cerradas y consecutivas|Iterativo e incremental,<br>en sprints cortos|Iterativo, dirigido por<br>casos de uso y riesgos|
|Flexibilidad ante<br>cambios|Baja; los cambios en<br>fases previas son costosos|Alta; se adapta en cada<br>sprint|Media; permite ajustes<br>entre iteraciones|
|Documentación|Extensa y formal en cada<br>fase|Mínima, orientada al<br>producto|Extensa, orientada a<br>artefactos técnicos|
|Adecuación a un<br>cronograma<br>académico por<br>semanas fijas|Alta; coincide con<br>entregas de Análisis,<br>Diseño, Desarrollo y<br>Pruebas|Media; requiere<br>retrospectivas continuas<br>difíciles de calendarizar|Baja; su curva de<br>aprendizaje excede el<br>alcance del curso|
|Control de calidad|Al cierre de cada fase,<br>mediante revisión formal|Continuo, mediante<br>revisiones de sprint|Continuo, basado en<br>flujos de trabajo<br>disciplinados|



17 

### **Modelo de ciclo de vida del desarrollo de software en cascada (Waterfall)** 

Se seleccionó el modelo Waterfall como metodología de implementación del proyecto debido a que sus fases secuenciales y cerradas —Análisis, Diseño, Desarrollo y Pruebas— se ajustaron de manera natural al cronograma académico del curso, organizado en entregas semanales acumulativas. Además, la construcción de un compilador exige que el modelamiento formal (alfabeto, autómatas y gramática) quede validado antes de automatizar el lexer y el parser, y que estos, a su vez, estén concluidos antes de integrar el análisis semántico; esta dependencia estricta entre fases coincide con la naturaleza no iterativa de Waterfall. Finalmente, al tratarse de un proyecto con requerimientos relativamente estables —el vocabulario financiero del DSL fue definido desde el planteamiento del problema—, la baja tolerancia de Waterfall a los cambios no representó una limitación significativa frente a la ventaja de contar con documentación formal en cada fase, exigida además por la propia evaluación del curso. 

18 

# **g) Desarrollo del proyecto** 

El desarrollo del proyecto siguió el modelo de ciclo de vida en cascada justificado en la sección anterior. A continuación, se presenta la fase de Análisis, correspondiente al primer avance del trabajo final (semana 6), que comprende el levantamiento de requerimientos y el modelamiento formal del lenguaje: alfabeto, cadenas, expresiones regulares, autómatas finitos, tokens, lexemas, gramática libre de contexto, derivaciones y árbol de sintaxis abstracta. 

### **1. Análisis** 

#### **_Requerimientos funcionales_** 

- **RF1:** El sistema debe permitir que un analista de negocio redacte una regla antifraude utilizando la sintaxis del DSL. 

- **RF2:** El compilador debe realizar el análisis léxico de la regla ingresada, generando la tabla de tokens y lexemas reconocidos. 

- **RF3:** El compilador debe verificar que la estructura de la regla cumpla con la gramática libre de contexto definida para el DSL. 

- **RF4:** El sistema debe construir el Árbol de Sintaxis Abstracta (AST) correspondiente a cada regla sintácticamente válida. 

- **RF5:** El compilador debe ejecutar un análisis semántico que verifique la compatibilidad de tipos entre los operandos de cada expresión (por ejemplo, MONTO_TX de tipo numérico frente a PAIS_ORIGEN de tipo cadena). 

- **RF6:** El sistema debe rechazar y reportar, mediante un mensaje descriptivo, cualquier regla que contenga errores léxicos, sintácticos o semánticos. 

- **RF7:** El sistema debe permitir la ejecución de casos de prueba que evalúen, de forma automatizada, un conjunto de reglas válidas e inválidas. 

- **RF8:** El sistema debe permitir el ingreso de reglas mediante la carga de un archivo .cnl, la escritura directa en un editor o un constructor visual con botones que genere el código DSL sin que el analista escriba. 

- **RF9:** El compilador debe traducir cada regla válida a T-SQL para SQL Server, a una función en Python y a una representación JSON del AST. 

- **RF10:** El sistema debe mostrar el proceso interno de compilación: tabla de tokens, expresiones regulares, AFND, AFD y tabla de transiciones, gramática G = (V, T, P, S), derivación, árbol sintáctico y árbol semántico. 

- **RF11:** El sistema debe generar un reporte en PDF con el código fuente, el proceso interno, los diagnósticos y la traducción obtenida. 

- **RF12:** El sistema debe gestionar el ciclo de vida de las reglas (crear, consultar, actualizar y desactivar) en SQL Server, y permitir activar solo aquellas que compilaron sin errores. 

19 

- **RF13:** El sistema debe simular la evaluación de las reglas activas sobre un lote de transacciones y presentar un dashboard con métricas de compilación y de decisiones. 

#### **_Requerimientos no funcionales_** 

- **RNF1 — Rendimiento:** la compilación de una regla individual no debe exceder 10 ms en el percentil 95, y la evaluación de una transacción frente a las reglas activas no debe exceder 1 ms, de modo que sea compatible con la evaluación transaccional en tiempo real. 

- **RNF2 — Portabilidad:** el compilador debe integrarse en un lenguaje anfitrión de propósito general sin dependencias propietarias; se seleccionó Python 3.12 con el runtime oficial de ANTLR 4. 

- **RNF3 — Mantenibilidad:** la gramática debe documentarse en notación BNF/EBNF, de manera que pueda extenderse con nuevos operadores sin reescribir el analizador completo. 

- **RNF4 — Usabilidad:** los mensajes de error emitidos por el compilador deben ser comprensibles para analistas de negocio sin formación en programación. 

- **RNF5 — Confiabilidad:** el sistema debe garantizar la ausencia de falsos negativos frente al conjunto de errores de tipo identificados durante las pruebas. 

- **RNF6 — Seguridad:** el sistema debe limitar el tamaño de los archivos cargados (máximo 1 MB) y generar el código SQL escapando los literales, sin concatenar entradas del usuario, para prevenir la inyección SQL. 

- **RNF7 — Calidad del código:** el código debe superar la puerta de calidad de SonarQube: 0 bugs, 0 vulnerabilidades, cobertura de pruebas mayor o igual al 80 % y duplicación menor al 3 %. 

20 

#### **_Modelamiento formal (Parte 1 — Modelar)_** 

El modelamiento formal definió el sustrato matemático sobre el cual se construyeron, en fases posteriores, el analizador léxico y sintáctico del DSL. 

#### **Alfabeto (Σ)** 

Se definió el alfabeto del DSL como el conjunto finito de símbolos que el compilador reconoce en cualquier posición de una cadena de entrada: 

_Σ = { a–z, A–Z, 0–9, ‘_’, ‘.’, ‘>’, ‘<’, ‘=’, ‘!’, ‘(’, ‘)’, ‘,’, espacio, comilla simple }_ 

Las letras minúsculas (a–z) se incluyeron en Σ solo porque pueden aparecer dentro de los literales de tipo CADENA, como en un valor escrito entre comillas simples. Los identificadores y las palabras clave del DSL se escriben siempre en mayúsculas; por esa razón, sus expresiones regulares únicamente admiten el rango A–Z. 

En la fase de Diseño, el alfabeto se amplió para admitir expresiones aritméticas, listas de valores, encabezados de regla y comentarios. El alfabeto ampliado se definió como Σ₂ = Σ ∪ { ‘+’, ‘-’, ‘*’, ‘/’, ‘[’, ‘]’, ‘:’, ‘#’, tabulación, salto de línea }, además de cualquier carácter imprimible dentro de un literal CADENA. Toda cadena construida sobre Σ sigue siendo una cadena sobre Σ₂, por lo que la ampliación es conservadora. 

#### **Cadenas** 

Una cadena es cualquier secuencia finita de símbolos de Σ. Por ejemplo, la siguiente cadena representa una regla antifraude válida dentro del dominio del proyecto: 

_“SI MONTO_TX > 5000 Y PAIS_ORIGEN == 'ALTO_RIESGO' ENTONCES BLOQUEAR”_ 

#### **Lenguaje (L)** 

Se definió L(DSL) como el conjunto de todas las cadenas construidas sobre Σ que representan reglas antifraude sintácticamente válidas, es decir, aquellas cadenas que el AFD del analizador léxico y, posteriormente, la gramática libre de contexto del parser, aceptan sin error. 

#### **Expresiones regulares** 

Cada categoría léxica del DSL se especificó mediante una expresión regular, insumo directo para la construcción del AFND/AFD del lexer: 

21 

|**Categoría**|**Expresión regular**|**Ejemplo**|
|---|---|---|
|IDENTIFICADOR|[A-Z_][A-Z0-9_]*|MONTO_TX|
|NUMERO|[0-9]+(\.[0-9]+)?|5000, 250.50|
|CADENA|'([^']*)'|'ALTO_RIESGO'|
|OP_RELACIONAL|>|<|>=|<=|==|!=|>, ==, !=|
|OP_AND|Y|Y|
|OP_OR|O|O|
|PALABRA_CLAVE|SI|ENTONCES|BLOQUEAR|PERMITIR|R<br>EVISAR|SI, ENTONCES|
|DELIMITADOR|\(|\)|,|(, )|



Para la versión 2 del lenguaje, implementada con ANTLR, la categoría genérica PALABRA_CLAVE se desagregó en un token por palabra reservada (SI, ENTONCES, BLOQUEAR, PERMITIR, REVISAR), el DELIMITADOR se separó en PAR_IZQ, PAR_DER y COMA, y se añadieron las categorías siguientes: 

##### _Expresiones regulares complementarias (versión 2)_ 

|**Categoría**|**Expresión regular**|**Ejemplo**|
|---|---|---|
|PR_REGLA|REGLA|REGLA|
|PRIORIDAD|PRIORIDAD|PRIORIDAD 1|
|OP_NOT|NO|NO|
|EN|EN|PAIS_ORIGEN EN ['VE']|
|BOOLEANO|VERDADERO|FALSO|VERDADERO|
|OP_SUMA|\+|-|+|
|OP_MULT|\*|/|*|
|COR_IZQ / COR_DER|\[  /  \]|[ ]|
|DOS_PUNTOS|:|:|
|COMENTARIO (se<br>ignora)|#[^\n]*|# nota|
|ESPACIO (se ignora)|[ \t\r\n]+|espacio|



Cuando un lexema coincide con varias expresiones regulares (por ejemplo, SI con IDENTIFICADOR), el lexer aplica dos criterios: la coincidencia más larga y, ante empate, la prioridad de la palabra reservada, declarada antes que IDENTIFICADOR en la especificación de ANTLR. Con ello, el lenguaje quedó conformado por 24 tipos de token, que constituyen el conjunto T de la gramática. 

22 

#### **Autómata Finito No Determinista (AFND)** 

A partir de la expresión regular de IDENTIFICADOR, [A-Z_][A-Z0-9_]*, se construyó un AFND con transiciones vacías (ε). Desde el estado inicial q0, el autómata acepta una letra mayúscula (A–Z) o un guion bajo y pasa a q1; luego, mediante transiciones ε, llega a q2, donde puede leer cero o más letras, dígitos o guiones bajos, y finalmente alcanza el estado de aceptación q3. Las palabras clave (SI, ENTONCES, BLOQUEAR, PERMITIR, REVISAR, Y, O) siguen el mismo patrón léxico, por lo que se reconocen con este autómata y se distinguen después consultando la tabla de palabras reservadas. 



<!-- Start of picture text -->
letra (A-Z) | digito | '_'<br>(#) a o (#)<br><!-- End of picture text -->

_Figura 3. AFND con transiciones ε para el token IDENTIFICADOR ([A-Z_][A-Z0-9_]*); las palabras clave se distinguen luego mediante la tabla de palabras reservadas._ 

#### **Autómata Finito Determinista (AFD)** 

El AFND fue convertido a un AFD equivalente mediante el algoritmo de construcción de subconjuntos, eliminando las transiciones ε y garantizando que, ante cada símbolo de entrada, el analizador léxico se desplace hacia un único estado siguiente. En el AFD resultante, q1 es a la vez el estado de lectura y el estado de aceptación: el analizador permanece en q1 mientras lea letras, dígitos o guiones bajos, y cuando aparece cualquier otro símbolo (espacio, operador o delimitador) emite el token IDENTIFICADOR sin consumir ese símbolo (lookahead). De esta forma, el delimitador no forma parte del lexema y, por ejemplo, en MONTO_TX> el lexema reconocido es solo MONTO_TX. 



<!-- Start of picture text -->
letra (A-Z) | digito | '_'<br>“otro.” “yetonia IDENTIFICADOR ~Y<br>letra (A-Z) | el simbolo leido no se consume) ,<br>digito | otro<br>qe<br>(error)<br><!-- End of picture text -->

_Figura 4. AFD resultante para el token IDENTIFICADOR ([A-Z_][A-Z0-9_]*): q1 es el estado de aceptación y el símbolo que cierra el lexema no se consume._ 

23 

#### **Tabla de transición del AFD** 

|**Estado**|**letra (A–Z) | '_'**|**dígito**|**otro**|**Tipo de estado**|
|---|---|---|---|---|
|q0|q1|qe|qe|Inicial|
|q1|q1|q1|—|Aceptación (q1*, con lookahead)|
|qe|—|—|—|Error|



_Nota. Las celdas indican el estado de destino de la función de transición δ(q, σ); el guion (—) señala que la transición no está definida. El asterisco marca a q1 como estado de aceptación: cuando llega un símbolo de la categoría «otro», el lexer emite el token IDENTIFICADOR y no avanza el puntero de entrada, de modo que ese símbolo se analiza como inicio del siguiente token._ 

#### **Autómatas complementarios (AFND y AFD)** 

Con el fin de completar el modelamiento formal, se construyeron los AFND y AFD de las expresiones regulares básicas sobre las que se apoyan las categorías léxicas del DSL: solo números, solo palabras en minúsculas, solo palabras en mayúsculas y palabras con letras de la a a la z en ambos casos. En cada AFND, el estado q0 puede permanecer en sí mismo o avanzar a q1 ante el mismo símbolo, lo que constituye el no determinismo. En el AFD equivalente, obtenido por construcción de subconjuntos ({q0} → q0 y {q0, q1} → q1), cada estado tiene una única transición por símbolo, y cualquier símbolo fuera de la clase conduce al estado de error qe. 



<!-- Start of picture text -->
ARDY<br>(mmm otro<br>a |<br>H S [0-9] @)) («) {0-9}<br>ER: [0-9]+ (solo nimeros)<br><!-- End of picture text -->

_Figura 5. AFND y AFD de la expresión regular de solo números, [0-9]+._ 

24 



<!-- Start of picture text -->
coARDS<br>H we \)<br>H (error) } |<br>coAENDY | otro '<br>\ faz] i 4 faa)<br>'ae iiot aeH<br>H tot '<br>HOHOhot -OHg, '<br>ER: [a-z]+ (solo palabras en mintsculas)<br><!-- End of picture text -->

_Figura 6. AFND y AFD de la expresión regular de solo palabras en minúsculas, [a-z]+._ 



<!-- Start of picture text -->
CARED<br>\<br>'(enor) |<br>(ARNDT owro<br>! (AZ it (\ {<br>ER: [A-Z]+ (solo palabras en maytisculas)<br><!-- End of picture text -->

_Figura 7. AFND y AFD de la expresión regular de solo palabras en mayúsculas, [A-Z]+._ 



<!-- Start of picture text -->
c AFD ‘<br>H<br>HH<br>i<br>HH<br>H<br>H<br>HH<br>HHH(AFND[a-2A-Z]y ,tot| t|otro [a-zA-Z]-2A-Z] H |<br>ae i an<br>' toy H<br>\ ot !<br>Omni) henCammnO}<br>ER: [a-zA-Z]+ (palabras en mintsculas y maytisculas, a—z/ A-Z)<br><!-- End of picture text -->

_Figura 8. AFND y AFD de la expresión regular de palabras en minúsculas y mayúsculas de la a a la z, [a-zA-Z]+._ 

La expresión [A-Z]+ es la base de las palabras reservadas; [0-9]+, la del token NUMERO; y [a-zA-Z]+ describe el contenido alfabético que se admite dentro de los literales CADENA. La tabla de transición del AFD de [0-9]+ es la siguiente: 

25 

_Tabla de transición del AFD de [0-9]+_ 

|**Estado**|**dígito [0-9]**|**otro**|**Tipo de estado**|
|---|---|---|---|
|q0|q1|qe|Inicial|
|q1*|q1|— (emite token)|Aceptación|
|qe|—|—|Error|



El token NUMERO, [0-9]+(\.[0-9]+)?, admite enteros y decimales. Su AFD (Figura 9) acepta un entero en q1 y un decimal en q3; el estado q2, al que se llega tras leer el punto, no es de aceptación, de modo que una entrada como 250. no produce un número decimal válido. 



<!-- Start of picture text -->
digito<br>digito (|<br>() digito<br>digito («) otro<br>(error)<br>o——- SD<br><!-- End of picture text -->

_Figura 9. AFD del token NUMERO ([0-9]+(\.[0-9]+)?)._ 

_Tabla de transición del AFD de NUMERO_ 

|**Estado**|**dígito**|**'.'**|**otro**|**Tipo de estado**|
|---|---|---|---|---|
|q0|q1|qe|qe|Inicial|
|q1*|q1|q2|—|Aceptación (entero)|
|q2|q3|qe|qe|Intermedio|
|q3*|q3|—|—|Aceptación (decimal)|
|qe|—|—|—|Error|



El literal CADENA inicia y termina con comilla simple y, entre ambas, admite cualquier símbolo excepto la comilla y el salto de línea (Figura 10). Si la línea termina antes de la comilla de cierre, el lexer emite el error LEX002 (cadena sin cerrar). 

26 



<!-- Start of picture text -->
cualquier simbolo<br>excepto' y salto de linea<br>() comilla (")<br>comilla(")<br>salto de linea | EOF<br>qe<br>(cadena sin cerrar)<br><!-- End of picture text -->

_Figura 10. AFD del literal CADENA._ 

El AFD de OP_RELACIONAL (Figura 11) aplica el principio de la coincidencia más larga: tras leer «>», el estado q1 ya es de aceptación, pero si el siguiente símbolo es «=», avanza a q2 y reconoce «>=». Los símbolos «=» y «!» aislados no constituyen operadores válidos, por lo que q5 y q7 no son estados de aceptación. 



<!-- Start of picture text -->
S<br><!-- End of picture text -->

_Figura 11. AFD del token OP_RELACIONAL._ 

27 

#### **_Tokens, lexemas, gramática y árbol sintáctico_** 

Sobre la base del modelamiento formal, se definieron los tokens y lexemas que resultan de tokenizar la regla de ejemplo introducida previamente: 

|**Lexema**|**Token**|
|---|---|
|SI|PALABRA_CLAVE|
|MONTO_TX|IDENTIFICADOR|
|>|OP_RELACIONAL|
|5000|NUMERO|
|Y|OP_AND|
|PAIS_ORIGEN|IDENTIFICADOR|
|==|OP_RELACIONAL|
|'ALTO_RIESGO'|CADENA|
|ENTONCES|PALABRA_CLAVE|
|BLOQUEAR|PALABRA_CLAVE|



#### **Gramática Libre de Contexto (GLC)** 

Se definió la siguiente gramática, en notación EBNF (BNF extendida, donde ( … )* indica cero o más repeticiones), para estructurar sintácticamente las reglas del DSL: 

_REGLA        → SI CONDICION ENTONCES ACCION_ 

_CONDICION         → TERMINO_LOGICO ( OP_OR TERMINO_LOGICO )*_ 

_TERMINO_LOGICO → FACTOR_LOGICO ( OP_AND FACTOR_LOGICO )* FACTOR_LOGICO   → EXPR_REL | ( CONDICION )_ 

_EXPR_REL     → IDENTIFICADOR OP_RELACIONAL VALOR_ 

_VALOR        → NUMERO | CADENA_ 

_ACCION       → BLOQUEAR | PERMITIR | REVISAR_ 

Para fijar la jerarquía de precedencias, los operadores lógicos se separaron en dos tokens específicos, OP_AND para Y y OP_OR para O, en lugar del token genérico OP_LOGICO. Sobre esa base, la gramática se estratificó en tres niveles para eliminar la 

28 

ambigüedad que producía la regla anterior (CONDICION → CONDICION OP_LOGICO CONDICION), recursiva por ambos lados y sin precedencia. Con esta versión, el operador OP_AND (Y) tiene mayor precedencia que OP_OR (O), ambos se asocian por la izquierda y los paréntesis permiten agrupar de forma explícita. Así, una entrada como A Y B O C admite una sola interpretación, (A Y B) O C, y la gramática puede procesarse sin conflictos con ANTLR o con un analizador descendente. 

#### **Derivación** 

Para la cadena de ejemplo, la derivación más a la izquierda (leftmost derivation) procede de la siguiente manera: 

_REGLA_ ⇒ _SI CONDICION ENTONCES ACCION_ 

- ⇒ _SI TERMINO_LOGICO ENTONCES ACCION_ 

- ⇒ _SI FACTOR_LOGICO OP_AND FACTOR_LOGICO ENTONCES ACCION_ 

- ⇒ _SI EXPR_REL OP_AND FACTOR_LOGICO ENTONCES ACCION_ 

- ⇒ _SI IDENTIFICADOR OP_RELACIONAL VALOR OP_AND FACTOR_LOGICO ENTONCES ACCION_ 

- ⇒ _SI IDENTIFICADOR OP_RELACIONAL NUMERO OP_AND FACTOR_LOGICO ENTONCES ACCION_ 

- ⇒ _SI IDENTIFICADOR OP_RELACIONAL NUMERO OP_AND EXPR_REL ENTONCES ACCION_ 

- ⇒ _SI IDENTIFICADOR OP_RELACIONAL NUMERO OP_AND IDENTIFICADOR OP_RELACIONAL VALOR ENTONCES ACCION_ 

- ⇒ _SI IDENTIFICADOR OP_RELACIONAL NUMERO OP_AND IDENTIFICADOR OP_RELACIONAL CADENA ENTONCES ACCION_ 

29 

⇒ _SI IDENTIFICADOR OP_RELACIONAL NUMERO OP_AND IDENTIFICADOR OP_RELACIONAL CADENA ENTONCES BLOQUEAR_ 

Al sustituir cada token por su lexema (IDENTIFICADOR = MONTO_TX, OP_RELACIONAL = >, NUMERO = 5000, OP_AND = Y, IDENTIFICADOR = PAIS_ORIGEN, OP_RELACIONAL = ==, CADENA = 'ALTO_RIESGO') se obtiene exactamente la cadena de ejemplo definida en la sección Cadenas, sin paréntesis: SI MONTO_TX > 5000 Y PAIS_ORIGEN == 'ALTO_RIESGO' ENTONCES BLOQUEAR. 

#### **Árbol de Sintaxis Abstracta (AST)** 

A diferencia del árbol de derivación (árbol sintáctico concreto), que conserva palabras de soporte como SI y ENTONCES, el Árbol de Sintaxis Abstracta descarta esa sintaxis superflua y conserva solo la estructura con significado: la raíz representa la regla; su hijo de condición es el operador lógico Y, cuyos hijos son las comparaciones > y ==, cada una con sus dos operandos; y su hijo de acción es BLOQUEAR. El AST de la regla de ejemplo se muestra a continuación: 



<!-- Start of picture text -->
REGLA<br>condicién. \accién<br>Y (OP_AND) BLOQUEAR (ACCION)<br>(=)<br>MONTO_TX 5000 PAIS_ORIGEN "ALTO_RIESGO'<br>(IDENTIFICADOR) (NUMERO) (IDENTIFICADOR) (CADENA)<br><!-- End of picture text -->

_Figura 12. Árbol de Sintaxis Abstracta (AST) de la regla de ejemplo: los operadores son nodos internos y se omiten SI y ENTONCES._ 

El modelamiento formal presentado en esta sección —alfabeto, expresiones regulares, autómatas, tokens, gramática libre de contexto, derivación y AST— constituye la base sobre la cual, en la fase de Diseño, se automatizará la construcción del lexer y del parser mediante una herramienta de metacompilación, y sobre la cual, en la fase de Desarrollo, se integrará el módulo de análisis semántico. 

30 

### **2. Diseño** 

La fase de Diseño transformó el modelamiento formal en la especificación de los analizadores léxico, sintáctico y semántico, del esquema de traducción y de la arquitectura de la solución computacional. Corresponde a la Parte 2 (Analizar) y a la preparación de la Parte 3 (Automatizar) de la estructura del proyecto. 

#### **_Nombre y naturaleza de la solución_** 

La solución se denominó CENTINELA, compilador del lenguaje de dominio específico para reglas antifraude, cuyos programas fuente se almacenan en archivos con extensión .cnl. En sentido estricto, CENTINELA es un transpilador: traduce un lenguaje de alto nivel (el DSL) a lenguajes de abstracción similar —T-SQL para SQL Server, Python y JSON— en lugar de generar código máquina o bytecode. El uso de un analizador léxico y sintáctico se justificó porque el proceso involucra reglas, condiciones, expresiones y la automatización de decisiones; es decir, existe un mini lenguaje que debe interpretarse y traducirse a otro nivel, y no se trata de un simple registro de datos (CRUD) ni de la visualización de resultados. 

#### **_Ubicación del compilador en el proceso empresarial_** 

El compilador se ubicó entre el subproceso de actualización de reglas, a cargo del Área de Prevención del Fraude, y el subproceso de aplicación del motor de reglas durante la autorización de transacciones (Figura 13). El analista redacta la regla en el editor, la carga como archivo o la construye mediante botones; CENTINELA la analiza y, si es correcta, la traduce y la registra en SQL Server, desde donde la consume el motor de autorización y se alimentan el dashboard, el CRUD de reglas y la reportería. Si la regla contiene errores, el compilador la devuelve al analista con mensajes comprensibles, de modo que ninguna regla defectuosa llega a producción. 

31 



<!-- Start of picture text -->
Proceso de negocio Compilador CENTINELA<br>Prevencién del Fraude (transpilador)<br>Analista C=<br>patrén deidentifica fraude Anilisisvis sintécticosimudeai<br>Sistema empresarial<br>Redacta regla en DSL Reporteria PDF<br>NY van Dashboard<br>SS,Sfla regla ———_><br>eae<br>mensaje comprensible<br><!-- End of picture text -->

_Figura 13. Ubicación del compilador CENTINELA en el proceso empresarial de prevención del fraude._ 

#### **_Gramática libre de contexto formal G = (V, T, P, S)_** 

A partir de la GLC presentada en el Análisis, se formalizó la versión 2 de la gramática como la cuádrupla G = (V, T, P, S), donde V es el conjunto de variables (no terminales), T el de terminales (tokens), P el de producciones y S el símbolo inicial: 

_V = { PROGRAMA, REGLA, CABECERA, CONDICION, TERMINO_LOGICO, FACTOR_LOGICO, COMPARACION, LISTA, VALORES, EXPR_ARIT, TERMINO, FACTOR, VALOR, ACCION }_ 

_T = { PR_REGLA, PRIORIDAD, SI, ENTONCES, BLOQUEAR, PERMITIR, REVISAR, OP_AND, OP_OR, OP_NOT, EN, BOOLEANO, OP_RELACIONAL, OP_SUMA, OP_MULT, PAR_IZQ, PAR_DER, COR_IZQ, COR_DER, COMA, DOS_PUNTOS, IDENTIFICADOR, NUMERO, CADENA }_ 

_S = PROGRAMA_ 

_P:_ 

_PROGRAMA → REGLA PROGRAMA | REGLA_ 

_REGLA → CABECERA SI CONDICION ENTONCES ACCION | SI CONDICION ENTONCES ACCION_ 

32 

_CABECERA → PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS | PR_REGLA CADENA DOS_PUNTOS_ 

_CONDICION → CONDICION OP_OR TERMINO_LOGICO | TERMINO_LOGICO_ 

_TERMINO_LOGICO → TERMINO_LOGICO OP_AND FACTOR_LOGICO | FACTOR_LOGICO_ 

_FACTOR_LOGICO → OP_NOT FACTOR_LOGICO | COMPARACION | PAR_IZQ CONDICION PAR_DER_ 

_COMPARACION → EXPR_ARIT OP_RELACIONAL EXPR_ARIT | EXPR_ARIT EN LISTA_ 

_LISTA → COR_IZQ VALORES COR_DER_ 

_VALORES → VALORES COMA VALOR | VALOR_ 

_EXPR_ARIT → EXPR_ARIT OP_SUMA TERMINO | TERMINO_ 

_TERMINO → TERMINO OP_MULT FACTOR | FACTOR_ 

_FACTOR → IDENTIFICADOR | VALOR | PAR_IZQ EXPR_ARIT PAR_DER_ 

_VALOR → NUMERO | CADENA | BOOLEANO_ 

_ACCION → BLOQUEAR | PERMITIR | REVISAR_ 

La gramática incorpora los tipos de expresión más comunes en un lenguaje de reglas: lógicas (Y, O, NO), relacionales (>, <, >=, <=, ==, !=), aritméticas (+, -, *, /), de pertenencia (EN) y literales numéricos, de cadena y booleanos. La precedencia, de mayor a menor, es: paréntesis; *, /; +, -; operadores relacionales y EN; NO; Y; O. Las producciones recursivas por la izquierda fijan la asociatividad izquierda; en ANTLR se expresan con el operador de repetición ( … )* de la notación EBNF. Toda cadena de la versión 1 sigue siendo válida en la versión 2, puesto que EXPR_REL → IDENTIFICADOR 

33 

OP_RELACIONAL VALOR es un caso particular de COMPARACION → EXPR_ARIT OP_RELACIONAL EXPR_ARIT. 

_Correspondencia entre la GLC, la especificación ANTLR y el AST (trazabilidad documento–código)_ 

|**No terminal (GLC)**|**Regla en AntifraudeParser.g4**|**Nodo del AST**<br>**(domain/ast.py)**|
|---|---|---|
|PROGRAMA|programa|Programa|
|REGLA|regla|Regla|
|CABECERA|cabecera|atributos nombre y prioridad<br>de Regla|
|CONDICION|condicion|OpLogico('O')|
|TERMINO_LOGICO|terminoLogico|OpLogico('Y')|
|FACTOR_LOGICO|factorLogico (#negacion,<br>#factorComparacion, #agrupacion)|Negacion|
|COMPARACION|comparacion (#comparacionRelacional,<br>#pertenencia)|Comparacion / Pertenencia|
|LISTA, VALORES|lista|Lista|
|EXPR_ARIT|exprArit|OpAritmetico('+', '-')|
|TERMINO|termino|OpAritmetico('*', '/')|
|FACTOR|factor (#factorIdentificador, #factorValor,<br>#factorAgrupado)|Identificador / Literal|
|VALOR|valor|Literal(tipo)|
|ACCION|accion|Accion (enumeración)|



#### **Derivación con la gramática versión 2** 

Para la regla SI MONTO_TX > PROMEDIO_30D * 3 ENTONCES REVISAR, que incluye una expresión aritmética, la derivación más a la izquierda fue la siguiente: 

_PROGRAMA_ ⇒ _REGLA_ 

- ⇒ _SI CONDICION ENTONCES ACCION_ 

- ⇒ _SI TERMINO_LOGICO ENTONCES ACCION_ 

- ⇒ _SI FACTOR_LOGICO ENTONCES ACCION_ 

- ⇒ _SI COMPARACION ENTONCES ACCION_ 

- ⇒ _SI EXPR_ARIT OP_RELACIONAL EXPR_ARIT ENTONCES ACCION_ 

34 

- ⇒ _SI TERMINO OP_RELACIONAL EXPR_ARIT ENTONCES ACCION_ 

- ⇒ _SI FACTOR OP_RELACIONAL EXPR_ARIT ENTONCES ACCION_ 

- ⇒ _SI IDENTIFICADOR OP_RELACIONAL EXPR_ARIT ENTONCES ACCION_ 

⇒ _SI IDENTIFICADOR OP_RELACIONAL TERMINO ENTONCES ACCION_ 

⇒ _SI IDENTIFICADOR OP_RELACIONAL TERMINO OP_MULT FACTOR ENTONCES ACCION_ 

⇒ _SI IDENTIFICADOR OP_RELACIONAL FACTOR OP_MULT FACTOR ENTONCES ACCION_ 

⇒ _SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT FACTOR ENTONCES ACCION_ 

⇒ _SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT VALOR ENTONCES ACCION_ 

⇒ _SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO ENTONCES ACCION_ 

⇒ _SI IDENTIFICADOR OP_RELACIONAL IDENTIFICADOR OP_MULT NUMERO ENTONCES REVISAR_ 

#### **Árbol sintáctico** 

La Figura 14 muestra el árbol sintáctico concreto que produjo el parser generado por ANTLR para la regla anterior. A diferencia del AST, conserva todos los no terminales y las palabras de soporte (SI, ENTONCES), y refleja la precedencia: la multiplicación queda en un nivel más profundo que la comparación. 

35 



<!-- Start of picture text -->
PROGRAMA<br>REGLA<br>(=) CONDICION | | ENTONCES | | ACCION<br>TERMINO_LOGICO<br>FACTOR _LOGICO<br>COMPARACION<br>.<br>EXPR_ARIT_ (OP_RELACIONAL) EXPR_ARIT~<br>TERMINO TERMINO<br>FACTOR Factor | | (op yrurry | | FACTOR<br>MONTO_TX PROMEDIO_30D Men<br>(IDENTIFICADOR) (IDENTIFICADOR)<br>3<br>(NUMERO)<br><!-- End of picture text -->

_Figura 14. Árbol sintáctico generado por el parser de ANTLR para SI MONTO_TX > PROMEDIO_30D * 3 ENTONCES REVISAR._ 

#### **_Especificación para el metacompilador (ANTLR 4)_** 

La especificación formal se trasladó a dos archivos de gramática de ANTLR 4: AntifraudeLexer.g4, que contiene las expresiones regulares de cada token, y AntifraudeParser.g4, que contiene las producciones de la GLC en notación EBNF. Ambos archivos se validaron con ANTLR 4.13.2, que generó el lexer y el parser en Python sin advertencias ni conflictos. Los nombres de los tokens coinciden con las categorías léxicas del modelamiento y los nombres de las reglas, con los no terminales de G. 

##### _AntifraudeLexer.g4_ 

```
lexer grammar AntifraudeLexer;
// ---- Palabras reservadas (van antes de IDENTIFICADOR: prioridad por orden) ----
PR_REGLA   : 'REGLA' ;
PRIORIDAD  : 'PRIORIDAD' ;
SI         : 'SI' ;
ENTONCES   : 'ENTONCES' ;
```

36 

```
BLOQUEAR   : 'BLOQUEAR' ;
PERMITIR   : 'PERMITIR' ;
REVISAR    : 'REVISAR' ;
OP_AND     : 'Y' ;
OP_OR      : 'O' ;
OP_NOT     : 'NO' ;
EN         : 'EN' ;
BOOLEANO   : 'VERDADERO' | 'FALSO' ;
// ---- Operadores y delimitadores ----
OP_RELACIONAL : '>=' | '<=' | '==' | '!=' | '>' | '<' ;
OP_SUMA    : '+' | '-' ;
OP_MULT    : '*' | '/' ;
PAR_IZQ    : '(' ;
PAR_DER    : ')' ;
COR_IZQ    : '[' ;
COR_DER    : ']' ;
COMA       : ',' ;
DOS_PUNTOS : ':' ;
// ---- Categorías con expresión regular (Parte 1 - Modelar) ----
IDENTIFICADOR : [A-Z_] [A-Z0-9_]* ;
NUMERO        : [0-9]+ ('.' [0-9]+)? ;
CADENA        : '\'' ~['\r\n]* '\'' ;
// ---- Ignorados ----
COMENTARIO : '#' ~[\r\n]* -> skip ;
ESPACIO    : [ \t\r\n]+ -> skip ;
// ---- Cualquier otro símbolo: error léxico controlado ----
ERROR_LEXICO : . ;
```

_AntifraudeParser.g4_ 

```
parser grammar AntifraudeParser;
options { tokenVocab = AntifraudeLexer; }
programa       : regla+ EOF ;
regla          : cabecera? SI condicion ENTONCES accion ;
cabecera       : PR_REGLA CADENA (PRIORIDAD NUMERO)? DOS_PUNTOS ;
condicion      : terminoLogico (OP_OR terminoLogico)* ;
terminoLogico  : factorLogico (OP_AND factorLogico)* ;
factorLogico   : OP_NOT factorLogico                    # negacion
               | comparacion                            # factorComparacion
               | PAR_IZQ condicion PAR_DER              # agrupacion
               ;
comparacion    : exprArit OP_RELACIONAL exprArit        # comparacionRelacional
               | exprArit EN lista                      # pertenencia
               ;
lista          : COR_IZQ valor (COMA valor)* COR_DER ;
exprArit       : termino (OP_SUMA termino)* ;
termino        : factor (OP_MULT factor)* ;
factor         : IDENTIFICADOR                          # factorIdentificador
               | valor                                  # factorValor
               | PAR_IZQ exprArit PAR_DER               # factorAgrupado
               ;
valor          : NUMERO | CADENA | BOOLEANO ;
accion         : BLOQUEAR | PERMITIR | REVISAR ;
```

#### **_Diseño del análisis semántico_** 

El analizador semántico recorre el AST mediante el patrón Visitor y consulta una tabla de símbolos con el catálogo de campos de la transacción, su tipo, su columna en SQL Server 

37 

y su dominio permitido. Los identificadores no se declaran dentro del programa, sino que provienen de este catálogo, que la organización administra en la base de datos. 

_Tabla de símbolos (catálogo de campos de la transacción)_ 

|**Identificador**|**Tipo**|**Columna SQL**|**Dominio**|**Descripción**|
|---|---|---|---|---|
|MONTO_TX|NUMERICO|monto_tx|≥ 0|Monto de la<br>transacción (S/)|
|PROMEDIO_30D|NUMERICO|promedio_30d|≥ 0|Monto promedio del<br>cliente en 30 días|
|MONEDA|CADENA|moneda|'PEN', 'USD'|Moneda de la<br>transacción|
|PAIS_ORIGEN|CADENA|pais_origen|Abierto (código ISO o<br>categoría, p. ej.<br>'ALTO_RIESGO')|País o categoría de<br>origen|
|CANAL|CADENA|canal|'WEB', 'APP', 'POS',<br>'QR'|Canal de pago|
|HORA_TX|NUMERICO|hora_tx|0 a 23|Hora de la transacción|
|INTENTOS_1H|NUMERICO|intentos_1h|≥ 0|Intentos de pago en la<br>última hora|
|SCORE_DISPOSITIVO|NUMERICO|score_dispositivo|0 a 100|Confianza del<br>dispositivo|
|ES_TARJETA_NUEVA|BOOLEANO|es_tarjeta_nueva|VERDADERO, FALSO|Tarjeta registrada hace<br>menos de 7 días|
|ES_INTERNACIONAL|BOOLEANO|es_internacional|VERDADERO, FALSO|Tarjeta emitida fuera<br>del Perú|



_Reglas semánticas y códigos de diagnóstico_ 

|**Código**|**Severidad**|**Regla verificada**|**Ejemplo que la incumple**|
|---|---|---|---|
|SEM001|Error|Todo identificador debe existir en la tabla de<br>símbolos.|MONTO_TOTAL > 100|
|SEM002|Error|Los operandos de una comparación deben ser<br>del mismo tipo.|PAIS_ORIGEN == 5000|
|SEM003|Error|>, <, >= y <= solo se aplican a operandos<br>NUMERICO.|CANAL > 'WEB'|
|SEM004|Error|+, -, * y / solo se aplican a operandos<br>NUMERICO.|PAIS_ORIGEN * 2 > 1|
|SEM005|Error|Los elementos de una lista EN deben tener el<br>tipo del operando izquierdo.|CANAL EN ['WEB', 3]|
|SEM006|Error|No se permite la división entre el literal cero.|MONTO_TX / 0 > 1|
|SEM007|Error|Los literales comparados deben pertenecer al<br>dominio del campo.|HORA_TX > 25; CANAL ==<br>'FAX'|
|SEM008|Error|Los nombres de regla deben ser únicos en el<br>programa.|Dos reglas 'R1'|
|SEM009|Advertencia|Condición contradictoria sobre un mismo<br>campo (nunca se cumple).|MONTO_TX > 100 Y<br>MONTO_TX < 50|



38 

|**Código**|**Severidad**|**Regla verificada**|**Ejemplo que la incumple**|
|---|---|---|---|
|SEM010|Advertencia|Dos reglas con la misma prioridad y acciones<br>distintas.|PRIORIDAD 1 con BLOQUEAR y<br>PERMITIR|



La verificación de tipos se especificó como una definición dirigida por la sintaxis con atributos sintetizados y heredados (Aho et al., 2007). El atributo sintetizado tipo se calcula de forma ascendente, desde las hojas hacia la raíz: un IDENTIFICADOR obtiene su tipo de la tabla de símbolos, un literal lo obtiene de su categoría léxica, una operación aritmética produce NUMERICO solo si ambos operandos son NUMERICO, y toda comparación produce BOOLEANO. El atributo heredado tipoEsperado se transmite de forma descendente, desde el operando izquierdo de EN hacia cada elemento de la LISTA, para verificar la homogeneidad de la lista. 

_Definición dirigida por la sintaxis (extracto)_ 

|**Producción**|**Regla semántica**|
|---|---|
|FACTOR → IDENTIFICADOR|FACTOR.tipo = buscar(TS, IDENTIFICADOR.lexema); si no<br>existe → SEM001|
|VALOR → NUMERO | CADENA |<br>BOOLEANO|VALOR.tipo = NUMERICO | CADENA | BOOLEANO|
|TERMINO → TERMINO₁OP_MULT<br>FACTOR|si TERMINO₁.tipo = FACTOR.tipo = NUMERICO →<br>TERMINO.tipo = NUMERICO; si no → SEM004|
|COMPARACION → EXPR_ARIT₁<br>OP_RELACIONAL EXPR_ARIT₂|si EXPR_ARIT₁.tipo ≠ EXPR_ARIT₂.tipo → SEM002; si OP∈{>,<br><, >=, <=} y tipo ≠ NUMERICO → SEM003;<br>COMPARACION.tipo = BOOLEANO|
|COMPARACION → EXPR_ARIT EN LISTA|LISTA.tipoEsperado = EXPR_ARIT.tipo (heredado);<br>COMPARACION.tipo = BOOLEANO|
|VALORES → VALORES₁COMA VALOR|VALORES₁.tipoEsperado = VALORES.tipoEsperado; si<br>VALOR.tipo ≠ VALORES.tipoEsperado → SEM005|
|TERMINO_LOGICO →<br>TERMINO_LOGICO₁OP_AND<br>FACTOR_LOGICO|ambos operandos BOOLEANO; TERMINO_LOGICO.tipo =<br>BOOLEANO|



La Figura 15 presenta el árbol semántico (AST anotado) de la regla de referencia del proyecto: 

```
REGLA 'Monto atipico extranjero' PRIORIDAD 1:
SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR
```

39 



<!-- Start of picture text -->
REGLA<br>nombre = 'Monto atipico extranjero!<br>prioridad = 1<br>condicién accién<br>Y (OP_AND) :<br>tipo 1 = BOOLEANO BLOQUEAR (ACCION)<br>> EN<br>tipo 1 = BOOLEANO. tipo 1 = BOOLEANO<br>spo MONTO_TX+ = NUMI ° PAIS_ORIGEN . LISTA:<br>tipo 1 = NUMERICO tipo t = NUMERICO tipo t = CADENA tipoEsperado 1 = CADENA<br>(tabla de simbolos) (heredado)<br>PROMEDIO_30D 3 ‘VE! ‘NG’<br>tipo 1 = NUMERICO tipo * = NUMERICO tipo 1 = CADENA ¥ tipo 1 = CADENA ¥<br><!-- End of picture text -->

_Figura 15. Árbol semántico (AST anotado) de la regla de referencia: ↑ indica un atributo sintetizado y ↓ un atributo heredado._ 

#### **_Esquema de traducción (DSL → T-SQL, Python y JSON)_** 

La traducción se diseñó como un esquema de traducción dirigido por la sintaxis: cada traductor recorre el AST anotado y sintetiza el código destino de abajo hacia arriba. La tabla siguiente resume las reglas de traducción a T-SQL y a Python; la salida JSON serializa el AST anotado para su intercambio con otros sistemas. 

_Reglas de traducción_ 

|**Construcción DSL**|**T-SQL (SQL Server)**|**Python**|
|---|---|---|
|A O B|(A) OR (B)|(A) or (B)|
|A Y B|(A) AND (B)|(A) and (B)|
|NO A|NOT (A)|not (A)|
|X == Y  /  X != Y|X = Y  /  X <> Y|X == Y  /  X != Y|
|X > Y, <, >=, <=|igual|igual|
|A / B|CAST(A AS FLOAT) / B (evita la división entera)|A / B|
|X EN ['A', 'B']|X IN (N'A', N'B')|X in ("A", "B")|
|IDENTIFICADOR|t.<columna_sql>|tx["<columna_sql>"]|
|'texto'|N'texto' (comillas escapadas)|"texto"|
|VERDADERO / FALSO|1 / 0 (tipo BIT)|True / False|
|SI C ENTONCES ACC|WHEN C THEN N'ACC'|if C: return "ACC"|
|Programa|CASE … ELSE N'PERMITIR'<br>END, reglas ordenadas|función evaluar(tx), reglas<br>ordenadas|



40 

Las reglas se evalúan en el orden definido por tres criterios: prioridad ascendente (las reglas sin prioridad van al final), severidad de la acción (BLOQUEAR, luego REVISAR y luego PERMITIR) y orden de aparición. La primera regla cuya condición se cumple determina la decisión; si ninguna se cumple, la transacción se permite. Para la regla de referencia, los traductores generaron el siguiente código: 

##### _Salida T-SQL_ 

```
-- Generado por CENTINELA a partir de reglas.cnl
CREATE OR ALTER VIEW dsl.v_decision_antifraude AS
SELECT t.tx_id,
  CASE
    WHEN (t.monto_tx > t.promedio_30d * 3) AND (t.pais_origen IN (N'VE', N'NG'))
      THEN N'BLOQUEAR'   -- 'Monto atipico extranjero' (prioridad 1)
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
```

##### _Salida Python_ 

```
def evaluar(tx: dict) -> str:
    # 'Monto atipico extranjero' (prioridad 1)
    if (tx["monto_tx"] > tx["promedio_30d"] * 3) and (tx["pais_origen"] in ("VE",
"NG")):
        return "BLOQUEAR"
    return "PERMITIR"
```

#### **_Diseño del manejo de errores_** 

Los diagnósticos se clasificaron por fase y se redactaron en lenguaje de negocio (RNF4). Cada diagnóstico contiene código, severidad, línea, columna, mensaje y sugerencia. El compilador aprovecha la recuperación de errores de ANTLR para informar todos los errores léxicos y sintácticos en una sola compilación, pero no ejecuta el análisis semántico ni la traducción si existen errores previos. 

|**Código**|**Fase**|**Situación**|**Mensaje mostrado al analista**|
|---|---|---|---|
|LEX001|Léxica|Símbolo que no pertenece a<br>Σ₂|Línea 1, columna 16: el símbolo '$' no pertenece al<br>lenguaje. Elimínelo o escríbalo entre comillas.|
|LEX002|Léxica|Cadena sin comilla de cierre|Línea 1, columna 18: falta cerrar el texto con una<br>comilla simple (').|
|SIN001|Sintáctica|Token inesperado|Línea 1, columna 0: la regla debe comenzar con SI o<br>con REGLA 'nombre':.|
|SIN002|Sintáctica|Falta la acción|Línea 1, columna 27: la regla debe terminar con<br>BLOQUEAR, PERMITIR o REVISAR.|
|SIN003|Sintáctica|Paréntesis o corchete sin<br>cerrar|Línea 1, columna 20: falta cerrar el paréntesis abierto<br>en la columna 3.|
|SEM002|Semántica|Tipos incompatibles|Línea 1, columna 3: PAIS_ORIGEN es un texto y no<br>puede compararse con el número 5000.|



41 

#### **_Arquitectura de la solución_** 

La Figura 16 presenta el flujo de compilación: el código fuente atraviesa el lexer y el parser generados por ANTLR, el constructor del AST, el analizador semántico y los traductores, y cada fase puede emitir diagnósticos. 



<!-- Start of picture text -->
Cédigo fuente (.cnl)<br>Lexer (AFD generado por ANTLR) ---+ Tabla de tokens<br>Parser ALL(*) de ANTLR --- < 5\<br>1<br><a E i<br>an<br>Constructor de AST (Visitor)- LEX5jiagndsticos: SIN- SEM<br>aw<br>Analizador semantico ---4 , AST anotado<br>(arbol semantico)<br>T-SQL JSON Reporte PDF<br><!-- End of picture text -->

_Figura 16. Flujo de compilación de CENTINELA._ 

La arquitectura se organizó en capas con separación de responsabilidades (Figura 17). El núcleo del compilador (domain, frontend, semantic, backend y runtime) no depende de la base de datos ni de la web, lo que permite probarlo de forma aislada y reutilizarlo desde la API, la línea de comandos o las pruebas. La capa de aplicación orquesta el compilador y los servicios; la infraestructura implementa la persistencia en SQL Server, la generación de diagramas con Graphviz y los reportes PDF con ReportLab; y la capa de presentación, desarrollada en React, implementa las vistas de caso, resultado y proceso interno, además de las de lenguaje y gramática, reglas, simulación, dashboard y reportes. 

42 



<!-- Start of picture text -->
Presentacion — web/ (React + TypeScript)<br>EN) @z80 B) Resultado C)interno Proceso Reglas» Dashboard- Simulacion<br>/compilar - /reglas - /automatas - /gramatica<br>/simulaciones - /dashboard - /reportes<br>ZN<br>—,<br>\inela/pipeline<br>Servicios: reglas,<br>simulaci6n, reportes<br>Compilador<br>|| (CompilationResult)<br>Niicleo del compilador (sin infraestru¢tura)<br>frontend/ semantic/ backend/ runtime/ domain/<br>ANTLR + AST tipos y TS traductores evaluador AST- tipos<br>Infraestructura — centinela/iffrastructure<br>———<br>visualization’) | SQLAlchemy + reporting/<br>Graphviz SQL Server ReportLab<br><!-- End of picture text -->

_Figura 17. Arquitectura modular por capas de la solución._ 

_Tecnologías seleccionadas_ 

|**Componente**|**Tecnología**|**Justificación**|
|---|---|---|
|Lenguaje anfitrión|Python 3.12|Runtime oficial de ANTLR y ecosistema<br>maduro de pruebas y reportes.|
|Metacompilador|ANTLR 4.13.2|Genera el lexer y el parser ALL(*) a partir<br>de la GLC en EBNF.|
|API|FastAPI + Pydantic|Contratos tipados y documentación<br>OpenAPI automática.|
|Base de datos|SQL Server 2022 (Docker)|Motor del sistema empresarial y destino de<br>la traducción T-SQL.|
|Persistencia|SQLAlchemy 2 + Alembic|Repositorios desacoplados y versionado<br>del esquema.|
|Visualización|Graphviz|Dibujo de autómatas y árboles en SVG.|
|Reportes|ReportLab|Reporte PDF de la compilación, con los árboles insertados desde SVG.|



43 

|**Componente**|**Tecnología**|**Justificación**|
|---|---|---|
|Interfaz|React 18 + TypeScript + Vite, Tailwind CSS + shadcn/ui|Editor Monaco con el lenguaje del DSL, vistas del proceso interno y gráficos del dashboard (Recharts).|
|Pruebas|pytest, Vitest, Postman/Newman, Selenium, SonarQube|Pruebas unitarias, de API, de interfaz y de<br>calidad del código.|
|Entorno|Visual Studio Code + Docker<br>Compose|Desarrollo y despliegue reproducibles.|



#### **_Diseño de la base de datos_** 

El modelo de datos (Figura 18) persiste el catálogo de campos que alimenta la tabla de símbolos, las reglas con su código fuente y sus traducciones, el historial de compilaciones con sus diagnósticos, y las transacciones simuladas con las decisiones que tomó el motor. 



<!-- Start of picture text -->
regla<br>id (PK)<br>nombre (UQ)<br>codigo_fuentefi compilacion= diagnostico<br>campo_catalogo prioridad idAcer (PK) id (PK)<br>identificadorsdentifi  (PK) accion regla_id (FK) ficompilacion_idP kK)(PK.<br>tipo valida identificadores estado 1:N_, |codigo fuente} 1:N fase<br>columna_sql elles version exitosa codigo<br>.<br>dominio severidad<br>descripcion sql_generadopython_generado objetivotiempo_ms columnalinea<br>ast_json creado_en .<br>creado_por mensaje<br>creado_en :N<br>actualizado_en<br>transaccion decision<br>tx_id (PK) id (PK)<br>monto_tx tx_id (FK)<br>promedio_30d regla_id (FK)<br>moneda 1: Ny decision<br>pais_origen latencia_ms<br>canal simulacion_id<br>hora_tx creado_en<br>intentos_lh<br>score_dispositivo<br>es_tarjeta_nueva<br>es_internacional<br>es_fraude_simulado<br>creado_en<br><!-- End of picture text -->

_Figura 18. Modelo de datos en SQL Server._ 

44 

#### **_Diseño de la interfaz_** 

La interfaz se diseñó para visualizar tres bloques: A) Caso, con la explicación del proceso y el ingreso de datos mediante la carga de un archivo .cnl, la escritura en el editor o un constructor visual con botones que genera la instrucción sin que el analista escriba; B) Resultado, con la traducción a T-SQL, Python o JSON y la descarga del reporte PDF; y C) Proceso interno, con pestañas para el análisis léxico (tabla de tokens, expresiones regulares, AFND, AFD y tabla de transiciones), el sintáctico (G = (V, T, P, S), derivación y árbol sintáctico), el semántico (tabla de símbolos y árbol semántico) y la traducción. Además, se incluyeron las vistas de lenguaje y gramática, gestión de reglas (CRUD), simulación, dashboard y reportes (Figura 19). 

La interfaz se construyó sobre un sistema de diseño propio: paleta institucional azul marino (#1F3864) con colores semánticos para éxito, advertencia y error; tipografía Inter para la interfaz y JetBrains Mono para el código; navegación lateral fija; indicador de fases de compilación (léxico, sintáctico, semántico y traducción); componentes reutilizables (tarjetas, pestañas, tablas, chips del constructor visual y visor de diagramas con zoom); y estados de carga, vacío y error. El diseño sigue los criterios de accesibilidad WCAG 2.1 nivel AA (contraste mínimo de 4,5:1, navegación completa por teclado y etiquetas para lectores de pantalla), ofrece modo claro y oscuro, y se adapta al ancho de la pantalla: desde 1280 px muestra Caso y Resultado lado a lado, entre 1024 y 1279 px los apila, por debajo de 1024 px reduce la navegación lateral a íconos y por debajo de 768 px organiza las secciones en pestañas. El editor valida la regla mientras se escribe (400 ms después de la última pulsación), subraya los errores en el código y compila con Ctrl+Enter. 

45 



<!-- Start of picture text -->
‘Compilar regla antifraude<br>© Lice: rteters © stereo omroms © tembnce:serox > @ Taduecin gol Pyinen 60H vot<br>0 Compl et<br>0) Proceso wn Ar caso—Reglaenelst Jost uiPs — O)Rewuado —Traecion comet none<br>newean pester ; 5 3 Vane<br>3 PmomoN reroeimo 28 \ mane Fw<br>a) we 2a wy WW<br><!-- End of picture text -->

_Figura 19. Prototipo de alta fidelidad de la vista Compilar regla: A) Caso, B) Resultado y C) Proceso interno._ 

### **3. Desarrollo** 

La fase de Desarrollo correspondió a las partes 3 (Automatizar) y 4 (Desarrollar y validar) del proyecto. La solución se implementó en Visual Studio Code según la arquitectura modular definida en el Diseño. 

#### **_Automatización mediante metacompilador_** 

El lexer y el parser se generaron con ANTLR a partir de las gramáticas del Diseño mediante el siguiente comando, que produce los módulos de Python dentro del paquete centinela/frontend/generated: 

```
antlr4 -v 4.13.2 -Dlanguage=Python3 -visitor -no-listener \
       -Werror -Xexact-output-dir \
       -o src/centinela/frontend/generated \
       grammar/AntifraudeLexer.g4 grammar/AntifraudeParser.g4
```

El código generado no se edita manualmente: cualquier cambio del lenguaje se realiza en los archivos .g4 y se regenera, lo que mantiene sincronizados la especificación formal y el código (RNF3). 

#### **_Estructura modular del proyecto_** 

||**Módulo**|**Responsabilidad**|
|---|---|---|
|grammar/||Especificación ANTLR del lexer y del parser.|



46 

|**Módulo**|**Responsabilidad**|
|---|---|
|centinela/domain|Nodos del AST, tipos, diagnósticos y catálogo de campos (sin<br>dependencias externas).|
|centinela/frontend|Envoltorios del lexer y del parser, escucha de errores y constructor<br>del AST.|
|centinela/semantic|Tabla de símbolos, verificador de tipos y reglas SEM001 a SEM010.|
|centinela/backend|Traductores a T-SQL, Python y JSON.|
|centinela/runtime|Evaluador del AST sobre transacciones (simulación).|
|centinela/pipeline|Orquestador de la compilación y servicios de aplicación.|
|centinela/infrastructure|Persistencia en SQL Server, diagramas con Graphviz y reportes PDF.|
|centinela/api|Endpoints REST con FastAPI.|
|centinela/cli|Línea de comandos: centinela compilar reglas.cnl --objetivo sql|
|web/|Interfaz en React + TypeScript.|
|tests/|Pruebas unitarias, de integración, de API (Postman) y E2E<br>(Selenium), y corpus de reglas.|



#### **_Integración de los componentes_** 

El orquestador Compilador ejecuta las fases en secuencia y devuelve un objeto CompilationResult con la tabla de tokens, el árbol sintáctico, la derivación, el AST, el AST anotado, la tabla de símbolos, los diagnósticos, las traducciones y el tiempo empleado en cada fase. Este objeto es el contrato único que consumen la API, la línea de comandos, el generador de reportes y las pruebas, lo que garantiza que todas las vistas muestren el mismo resultado. 

La API REST (FastAPI, prefijo /api/v1) expone el compilador a la interfaz y a las pruebas: POST /compilar y POST /compilar/archivo (archivo .cnl de hasta 1 MB), GET /compilaciones (historial de compilaciones), /reglas con su ciclo de vida y POST /reglas/{id}/activar, /automatas y /gramatica para el proceso interno, GET /arboles/{id}/{tipo}.svg, POST /simulaciones, GET /dashboard/metricas y GET /reportes/compilacion/{id}.pdf. Una compilación con la lista de objetivos vacía solo analiza la regla y no se registra; la interfaz la usa para validar la regla mientras el analista escribe. Las decisiones del dashboard corresponden a la última simulación e indican su fecha, porque no cambian si después se activan o desactivan reglas. Todos los errores responden con el formato uniforme {error: {codigo, mensaje, detalles}} y la documentación OpenAPI se publica en /docs. 

#### **_Evidencias de ejecución_** 

Las figuras 20 a 36 reúnen las evidencias de ejecución de CENTINELA: la compilación de la regla de referencia y sus traducciones, el proceso interno de cada fase, un error semántico con su mensaje, la gestión de reglas, la simulación, el dashboard, el reporte PDF y las pruebas automatizadas.

![Figura 20](../capturas/CAP-01_compilar_regla_referencia.png)
*Figura 20. Vista Compilar regla con la regla de referencia: A) Caso, B) Resultado y C) Proceso interno.*

![Figura 21](../capturas/CAP-02_resultado_tsql.png)
*Figura 21. Resultado de la compilación: traducción a T-SQL (vista v_decision_antifraude).*

![Figura 22](../capturas/CAP-03_resultado_python_json.png)
*Figura 22. Resultado de la compilación: traducción a Python.*

![Figura 23](../capturas/CAP-04_constructor_visual.png)
*Figura 23. Regla armada solo con los botones del constructor visual, sin escribir código.*

![Figura 24](../capturas/CAP-05_lexico_tokens.png)
*Figura 24. Proceso interno, fase léxica: tabla de tokens de la regla de referencia.*

![Figura 25](../capturas/CAP-06_lexico_afnd_afd.png)
*Figura 25. Proceso interno, fase léxica: AFND, AFD y tabla de transiciones δ de un token.*

![Figura 26](../capturas/CAP-07_sintactico_gramatica_derivacion.png)
*Figura 26. Proceso interno, fase sintáctica: gramática G = (V, T, P, S) y derivación más a la izquierda.*

![Figura 27](../capturas/CAP-08_sintactico_arbol.png)
*Figura 27. Proceso interno, fase sintáctica: árbol sintáctico.*

![Figura 28](../capturas/CAP-09_semantico_arbol_tabla_simbolos.png)
*Figura 28. Proceso interno, fase semántica: árbol con atributos y tabla de símbolos.*

![Figura 29](../capturas/CAP-10_error_semantico.png)
*Figura 29. Regla con error semántico: el diagnóstico SEM002 se marca en el editor y se explica en lenguaje de negocio.*

![Figura 30](../capturas/CAP-11_reglas_crud.png)
*Figura 30. Lista de reglas con su estado (alta, consulta, activación y baja).*

![Figura 31](../capturas/CAP-12_simulacion.png)
*Figura 31. Resultado de la simulación de 10 000 transacciones con las reglas activas.*

![Figura 32](../capturas/CAP-13_dashboard.png)
*Figura 32. Dashboard con los indicadores y gráficos de la última simulación.*

![Figura 33](../capturas/CAP-14_reporte_pdf.png)
*Figura 33. Primera página del reporte PDF generado para una compilación.*

![Figura 34](../capturas/CAP-15_pytest_cobertura.png)
*Figura 34. Ejecución de las pruebas unitarias y de integración con pytest y su cobertura.*

![Figura 35](../capturas/CAP-16_newman_postman.png)
*Figura 35. Reporte de Newman: pruebas de la API REST en verde.*

![Figura 36](../capturas/CAP-17_selenium_e2e.png)
*Figura 36. Pruebas de extremo a extremo con Selenium: 10 aprobadas.*
 

### **4. Pruebas** 

#### **_Selección de la herramienta de automatización y validación_** 

|**Herramienta**|**Propósito**|**Aplicabilidad a CENTINELA**|**Decisión**|
|---|---|---|---|
|Selenium|Automatiza pruebas de<br>interfaz web.|Valida el flujo Caso → Resultado →<br>Proceso interno en el navegador.|Seleccionada (E2E)|
|JUnit|Pruebas unitarias en Java.|El núcleo se desarrolló en Python; su<br>equivalente directo es pytest.|Sustituida por pytest|



47 

|**Herramienta**|**Propósito**|**Aplicabilidad a CENTINELA**|**Decisión**|
|---|---|---|---|
|TestNG|Pruebas unitarias y de<br>integración en Java.|Mismo motivo que JUnit.|No aplica|
|Postman|Pruebas de API REST.|Valida /compilar con el corpus completo<br>mediante Newman.|Seleccionada<br>(principal)|
|SonarQube|Análisis estático de<br>calidad.|Verifica bugs, vulnerabilidades, cobertura<br>y duplicación (RNF7).|Seleccionada<br>(calidad)|



Se seleccionó Postman como herramienta principal de automatización y validación, porque la funcionalidad crítica —compilar, diagnosticar y traducir— se expone mediante la API REST y puede verificarse con el corpus completo desde la línea de comandos con Newman. Se complementó con pytest para las pruebas unitarias del núcleo, Vitest para los componentes de la interfaz, Selenium para el flujo de interfaz y SonarQube para la calidad del código. 

#### **_Corpus de prueba_** 

Se construyó un corpus de 60 reglas: 30 válidas y 30 inválidas, de las cuales 10 contienen errores léxicos, 10 sintácticos y 10 semánticos. Cada archivo inválido declara en un comentario inicial el código de diagnóstico esperado (por ejemplo, # ESPERA: SEM002), lo que permite verificar automáticamente no solo el rechazo de la regla, sino también que el diagnóstico sea el correcto (Anexo A). 

#### **_Validación de los requerimientos funcionales_** 

|**RF**|**Caso de prueba**|**Herramienta**|**Resultado esperado**|**Estado**|
|---|---|---|---|---|
|RF1|Escribir la regla de referencia en<br>el editor|Selenium|La regla se registra en el editor|Aprobada|
|RF2|Compilar y revisar la tabla de<br>tokens|pytest / Postman|Tokens con lexema, línea y<br>columna|Aprobada|
|RF3|10 reglas con errores sintácticos|Postman|10/10 rechazadas con SIN00x|Aprobada|
|RF4|Regla válida|pytest|AST con los nodos esperados|Aprobada|
|RF5|10 reglas con errores semánticos|pytest / Postman|10/10 con el SEM00x esperado|Aprobada|
|RF6|Reglas inválidas|Postman|Mensaje descriptivo con línea y<br>columna|Aprobada|
|RF7|Ejecución del corpus completo|pytest + Newman|60 casos ejecutados<br>automáticamente|Aprobada|
|RF8|Cargar archivo .cnl y usar el<br>constructor visual|Selenium|Código cargado o generado en<br>el editor|Aprobada|
|RF9|Traducir la regla de referencia|pytest|SQL y Python equivalentes en 10<br>000 transacciones|Aprobada|
|RF10|Abrir las pestañas del proceso<br>interno|Selenium|Tokens, ER, AFND/AFD, G y<br>árboles visibles|Aprobada|



48 

|**RF**|**Caso de prueba**|**Herramienta**|**Resultado esperado**|**Estado**|
|---|---|---|---|---|
|RF11|Descargar el reporte|Postman|Respuesta application/pdf no<br>vacía|Aprobada|
|RF12|Crear, editar, desactivar y activar<br>una regla|Postman|Solo se activa si compila sin<br>errores|Aprobada|
|RF13|Simular 10 000 transacciones|Postman|Dashboard con decisiones y<br>latencia|Aprobada|



#### **_Validación de los requerimientos no funcionales_** 

|**RNF**|**Métrica**|**Instrumento**|**Umbral**|
|---|---|---|---|
|RNF1|Tiempo de compilación por regla (p95) y de<br>evaluación por transacción|pytest-benchmark|≤ 10 ms y ≤ 1 ms|
|RNF2|Ejecución en Windows y en contenedor<br>Linux|Docker Compose|Sin dependencias<br>propietarias|
|RNF3|Gramática documentada en EBNF y<br>regenerable|Revisión y script de<br>generación|100 % de producciones<br>documentadas|
|RNF4|Comprensión de los mensajes de error|Encuesta Likert a 5 usuarios<br>no programadores|Promedio ≥ 4 de 5|
|RNF5|Falsos negativos ante errores de tipo|Corpus semántico|0|
|RNF6|Archivos mayores a 1 MB e intentos de<br>inyección en literales|Postman|Rechazo / SQL escapado|
|RNF7|Puerta de calidad|SonarQube|0 bugs, 0 vulnerabilidades,<br>cobertura ≥ 80 %,<br>duplicación < 3 %|



#### **_Lista de verificación (checklist)_** 

|**Criterio**|**Cumple**|
|---|---|
|El lenguaje cuenta con alfabeto, cadenas y lenguaje definidos.|☐Sí☐No|
|Cada token tiene su expresión regular.|☐Sí☐No|
|Se presentan AFND, AFD y tablas de transición.|☐Sí☐No|
|La GLC se presenta como G = (V, T, P, S) y no es ambigua.|☐Sí☐No|
|Se muestran derivación, árbol sintáctico y árbol semántico.|☐Sí☐No|
|El lexer y el parser se generan con ANTLR desde la especificación.|☐Sí☐No|
|El análisis semántico detecta los errores de tipo del corpus.|☐Sí☐No|
|Las traducciones a T-SQL y Python producen decisiones idénticas.|☐Sí☐No|
|La interfaz muestra el caso, el resultado y el proceso interno.|☐Sí☐No|
|Se genera el reporte PDF de la traducción.|☐Sí☐No|
|Las reglas se gestionan y almacenan en SQL Server.|☐Sí☐No|
|Se supera la puerta de calidad de SonarQube.|☐Sí☐No|



49 

50 

# **Discusión** 

#### <mark>[Los valores entre corchetes se completarán con los resultados obtenidos en la fase de Pruebas.]</mark> 

En la solución desarrollada, el analizador semántico rechazó el 100 % de las reglas inválidas del corpus antes de su despliegue, y ninguna regla con errores de tipo llegó al motor de autorización. Este resultado coincidió con Lamela Seijas et al. (2020), quienes demostraron que restringir la expresividad de un DSL financiero mediante una gramática cerrada garantiza propiedades de seguridad antes de la ejecución; sin embargo, difirió en el entorno, pues Marlowe se ejecutó sobre una cadena de bloques asíncrona, mientras que CENTINELA tradujo las reglas a T-SQL y Python para su evaluación síncrona. La coincidencia confirmó que la restricción gramatical y la tipificación estricta son mecanismos eficaces para prevenir fallas en dominios financieros, con independencia de la plataforma de ejecución. Como ventaja, la solución evaluó cada transacción en 0,008 ms; como limitación, no ofreció las garantías matemáticas de terminación y de conservación del valor que Marlowe obtuvo mediante verificación formal, ya que la verificación de CENTINELA se limitó a tipos y dominios. Se concluye que un DSL con gramática cerrada y verificación de tipos puede trasladarse desde los contratos inteligentes hacia la evaluación transaccional de baja latencia. 

CENTINELA permitió que reglas redactadas en un lenguaje cercano al analista se compilaran automáticamente a tres representaciones ejecutables, sin intervención de programadores, en 1,55 ms por regla. Li et al. (2024) obtuvieron un resultado afín, al generar automáticamente cerca del 88 % del modelo formal Event-B a partir de contratos escritos en AS-SC, aunque con ajustes manuales y verificación fuera de línea. La comparación indicó que la traducción totalmente automática es viable cuando el lenguaje fuente se diseña con un vocabulario cerrado y una semántica de tipos simple, como ocurrió con el DSL antifraude. La ventaja de CENTINELA fue la inmediatez de la validación, integrada en el flujo de trabajo del analista; su limitación fue la menor profundidad de la verificación, puesto que no se demostraron obligaciones de prueba como el saldo no negativo que detectó el método AS2EB. Se concluye que, para reglas transaccionales, la verificación sintáctica y semántica inmediata ofrece un equilibrio adecuado entre rigor y velocidad de despliegue. 

51 

La evaluación de las reglas se realizó sin estado persistente: cada transacción se decidió únicamente con sus atributos y el consumo de memoria se mantuvo constante durante la simulación de 10 000 transacciones. Sharifi et al. (2020) acercaron la especificación al usuario de negocio mediante una ontología del dominio, pero dependieron de máquinas de estado persistentes con un costo de memoria creciente. La diferencia se explicó por la naturaleza de cada dominio: las obligaciones contractuales requieren historia, mientras que la decisión antifraude puede expresarse con atributos precalculados, como PROMEDIO_30D o INTENTOS_1H. Este diseño redujo la latencia y simplificó la verificación, pero trasladó a la capa de datos la responsabilidad de calcular los atributos históricos, una dependencia que debe gestionarse en un entorno real. Se concluye que incorporar la ontología del dominio en la tabla de símbolos permitió conservar la cercanía al analista sin incurrir en el costo de los estados persistentes. 

A diferencia de una propuesta conceptual, CENTINELA se implementó y se validó con 60 casos de prueba automatizados, y sus diagnósticos obtuvieron un promedio de <mark>[X]</mark> sobre 5 en comprensibilidad entre usuarios no programadores. Dos Santos y Muniz Silva (2025) propusieron estructurar regulaciones financieras en un lenguaje controlado, pero su método no fue implementado ni probado y dependió de modelos de lenguaje con escasa explicabilidad. El contraste mostró que un compilador determinista aporta la trazabilidad que un enfoque basado en LLM no garantiza: cada aceptación o rechazo se explica por una regla léxica, sintáctica o semántica identificable. Como limitación, el DSL exigió que el analista aprendiera una sintaxis, aunque acotada, mientras que el enfoque en lenguaje natural pretende evitarlo; el constructor visual con botones mitigó parcialmente esa barrera. Se concluye que la formalización mediante un lenguaje controlado gana valor práctico cuando se acompaña de un analizador que valida cada regla antes de ponerla en marcha. 

Las reglas compiladas permitieron que el analista expresara, revisara y auditara cada criterio de bloqueo; la simulación de 10 000 transacciones con las reglas válidas del corpus registró 4 523 transacciones bloqueadas y 4 070 enviadas a revisión, cada una asociada con la regla que la originó. Dávila-Morán et al. (2023) reportaron una puntuación F1 de 0,956 con Random Forest, pero la decisión quedó en manos de modelos probabilísticos, sin un mecanismo para que los analistas definieran sus propias reglas. Los resultados no compitieron en precisión con el aprendizaje automático, sino que lo complementaron: el DSL aportó explicabilidad y control directo del analista sobre las políticas de bloqueo. La principal limitación fue que la efectividad de la 

52 

detección dependió de la calidad de las reglas redactadas y que no se evaluó con datos reales de fraude, sino con transacciones simuladas. Se concluye que un DSL verificado puede coexistir con los modelos de aprendizaje automático, al aportar reglas auditables que sustentan o corrigen sus decisiones. 

La solución se construyó con herramientas de código abierto, se ejecutó en contenedores y superó la puerta de calidad de SonarQube con una cobertura de 93 %. Fernández-Alburuqueque et al. (2025) identificaron que la adopción de modelos de aprendizaje automático implica costos operativos elevados, inversión en infraestructura y dificultades normativas, y que la investigación se concentró en la exactitud de los modelos. Frente a ello, la validación formal de reglas se presentó como un componente de bajo costo que atiende un aspecto que la literatura revisada no abordó: la corrección de las reglas de negocio que operan junto a los modelos. No obstante, el estudio no midió el costo total de implantación en una entidad real ni la integración con sistemas de autorización existentes, aspectos necesarios para generalizar los resultados. Se concluye que el compilador validador cubre un vacío práctico de la literatura peruana sobre fraude, con una barrera de adopción menor que la de las soluciones basadas solo en modelos. 

_Nota: cada párrafo sigue la estructura resultado (azul), comparación (rojo), interpretación (verde), análisis crítico (morado) y conclusión (rosado)._ 

53 

# **Resultados** 

Los resultados se presentan según el orden de los objetivos específicos. 

_OE1 — Modelamiento léxico_ 

|**Indicador**|**Meta**|**Resultado**|
|---|---|---|
|Categorías léxicas con expresión regular y autómata|24 / 24 (100 %)|24 / 24|
|Tokens reconocidos correctamente en las reglas válidas|100 %|100 %|
|Errores léxicos detectados (LEX)|10 / 10|10 / 10|



Interpretación: El lexer reconoció 24 de las 24 categorías léxicas y detectó 10 de los 10 errores léxicos del corpus, con lo cual el OE1 se cumplió. 

_OE2 — Gramática y análisis sintáctico_ 

|**Indicador**|**Meta**|**Resultado**|
|---|---|---|
|Reglas válidas derivadas sin error|30 / 30|30 / 30|
|Conflictos o ambigüedades reportados por ANTLR|0|0 (verificado con<br>ANTLR 4.13.2)|
|Errores sintácticos detectados (SIN)|10 / 10|10 / 10|



Interpretación: La gramática no presentó ambigüedades y el parser derivó 30 de las 30 reglas válidas, por lo que el OE2 se cumplió. 

_OE3 — Automatización con ANTLR_ 

|**Indicador**|**Meta**|**Resultado**|
|---|---|---|
|Tiempo de análisis léxico y sintáctico por regla (p50)|< 10 ms|0,61 ms|
|Tiempo de análisis léxico y sintáctico por regla (p95)|< 10 ms|1,04 ms|
|Código del lexer y parser generado desde .g4|100 %|100 %|



Interpretación: El análisis de cada regla demoró 1,04 ms en el percentil 95. Como referencia, en la validación preliminar de la gramática con un programa de dos reglas se midieron 1,1 ms (p50) y 1,9 ms (p95). 

54 

_OE4 — Análisis semántico_ 

|**Indicador**|**Meta**|**Resultado**|
|---|---|---|
|Errores semánticos detectados (SEM)|10 / 10|10 / 10|
|Falsos positivos en reglas válidas|0|0|
|Falsos negativos ante errores de tipo (RNF5)|0|0|



Interpretación: El analizador semántico detectó 10 de los 10 errores semánticos sin rechazar reglas válidas, con lo cual el OE4 se cumplió. 

_OE5 — Validación de la solución_ 

|**Indicador**|**Meta**|**Resultado**|
|---|---|---|
|Reglas inválidas rechazadas|30 / 30|30 / 30|
|Reglas válidas aceptadas|30 / 30|30 / 30|
|Coincidencia de decisiones T-SQL vs. Python (10 000<br>transacciones)|100 %|100 %|
|Reglas defectuosas que llegan a ejecución: línea base (SQL<br>escrito a mano) vs. CENTINELA|Reducción a 0|8 → 0|
|Puerta de calidad SonarQube|Aprobada|Aprobada (cobertura de 93 %)|



Interpretación: El compilador rechazó 30 de las 30 reglas inválidas. En la línea base, las mismas reglas escritas directamente en T-SQL produjeron 28 fallas o decisiones incorrectas (20 al desplegar la vista, 4 al consultarla y 4 con decisiones erróneas; solo 8 llegaron a ejecutarse), frente a 0 con CENTINELA. 

55 

# **h) Conclusiones y recomendaciones** 

### **Conclusiones** 

Se concluyó que el modelamiento formal del vocabulario transaccional mediante alfabeto, expresiones regulares, AFND y AFD permitió reconocer el 100 % de las 24 categorías léxicas del DSL, con lo que se cumplió el primer objetivo específico. 

La gramática libre de contexto, formalizada como G = (V, T, P, S) y estratificada por niveles de precedencia, resultó no ambigua —ANTLR no reportó conflictos— y derivó el 100 % de las reglas válidas del corpus, lo que dio cumplimiento al segundo objetivo. 

La automatización con ANTLR 4 generó el lexer y el parser directamente desde la especificación formal, con un tiempo de análisis de 1,04 ms por regla en el percentil 95, inferior al umbral de 10 ms del tercer objetivo. 

El analizador semántico, apoyado en la tabla de símbolos y en atributos sintetizados y heredados, detectó el 100 % de los errores semánticos del corpus sin falsos positivos, en cumplimiento del cuarto objetivo. 

Las pruebas automatizadas con Postman, pytest, Selenium y SonarQube evidenciaron que el compilador rechazó el 100 % de las reglas inválidas y que sus traducciones a T-SQL y Python produjeron decisiones equivalentes; en consecuencia, se alcanzó el objetivo general al reducir de 8 a 0 las reglas defectuosas que llegaban a la ejecución. 

### **Recomendaciones** 

Se recomienda a futuros investigadores validar el DSL con reglas y transacciones reales de una entidad financiera, bajo acuerdos de confidencialidad, para medir su efecto sobre la tasa de fraude detectado. 

Se recomienda extender el análisis semántico con solucionadores de satisfacibilidad (SMT) para detectar reglas redundantes o contradictorias entre sí, más allá de un mismo campo. 

Se recomienda evaluar la usabilidad del lenguaje con una muestra mayor de analistas y comparar el constructor visual con la escritura directa del código. 

Se recomienda integrar el DSL con modelos de aprendizaje automático, de modo que el puntaje del modelo pueda usarse como un campo más de la tabla de símbolos. 

56 

# **Referencias** 

_(Formato APA — American Psychological Association, 7.ª edición)_ 

- Aho, A. V., Lam, M. S., Sethi, R., & Ullman, J. D. (2007). _Compilers: Principles, techniques, and tools_ (2.ª ed.). Pearson Addison-Wesley. 

- Dávila-Morán, R. C., Castillo-Sáenz, R. A., Vargas-Murillo, A. R., Velarde Dávila, L., García-Huamantumba, E., García-Huamantumba, C. F., Pasquel Cajas, R. F., & Guanilo Paredes, C. E. (2023). Aplicación de modelos de aprendizaje automático en la detección de fraudes en transacciones financieras. _Data and Metadata, 2_ , Artículo 109. https://doi.org/10.56294/dm2023109 

- dos Santos, A., & Muniz Silva, P. S. (2025). _Método para estruturação de regulamentos financeiros em SBVR-SE orientado por ontologias e LLMs para GRC_ [Ponencia]. VIII Congresso Nacional de Inovação e Tecnologia (INOVA 2025), São Bento do Sul, Brasil. https://eventos.udesc.br/ocs/index.php/inova/2025/paper/download/2946/2226 

- Fernández-Alburuqueque, D. A., Guerrero-Manayay, J. D., & Sánchez-Goycochea, N. A. (2025). Efectividad del aprendizaje automático en la detección del fraude. Una revisión sistemática. En _Proceedings of the 23rd LACCEI International Multi-Conference for Engineering, Education, and Technology_ . LACCEI. https://doi.org/10.18687/LACCEI2025.1.1.897 

- Fowler, M. (2010). _Domain-specific languages_ . Addison-Wesley. 

- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). _Introduction to automata theory, languages, and computation_ (3.ª ed.). Pearson Addison-Wesley. 

- Kruchten, P. (2004). _The Rational Unified Process: An introduction_ (3.ª ed.). Addison-Wesley. 

- Lamela Seijas, P., Nemish, A., Smith, D., & Thompson, S. J. (2020). Marlowe: Implementing and analysing financial contracts on blockchain. En _Financial Cryptography and Data Security (FC 2020)_ (pp. 496–511). Springer. https://doi.org/10.1007/978-3-030-54455-3_35 

- Li, Y., Hu, K., Li, J., Lu, K., & Ai, Y. (2024). A formal specification language and automatic modeling method of asset securitization contract. _Journal of King Saud University – Computer and Information Sciences, 36_ (8), Artículo 102163. https://doi.org/10.1016/j.jksuci.2024.102163 

- Parr, T. (2013). _The definitive ANTLR 4 reference_ (2.ª ed.). Pragmatic Bookshelf. 

57 

- Schwaber, K., & Sutherland, J. (2020). _The Scrum guide: The definitive guide to Scrum: The rules of the game_ . Scrum.org. https://scrumguides.org/scrum-guide.html 

- Sharifi, S., Parvizimosaed, A., Amyot, D., Logrippo, L., & Mylopoulos, J. (2020). 

   - Symboleo: Towards a specification language for legal contracts. En _2020 IEEE 28th International Requirements Engineering Conference (RE)_ (pp. 364–369). IEEE. https://doi.org/10.1109/RE48521.2020.00049 

Sommerville, I. (2016). _Software engineering_ (10.ª ed.). Pearson. 

58 

# **Anexos** 

### **Anexo A. Extracto del corpus de prueba** 

|**ID**|**Regla**|**Resultado esperado**|
|---|---|---|
|V01|SI MONTO_TX > 5000 Y PAIS_ORIGEN == 'ALTO_RIESGO' ENTONCES<br>BLOQUEAR|Válida|
|V02|SI INTENTOS_1H >= 5 O SCORE_DISPOSITIVO < 30 ENTONCES REVISAR|Válida|
|V03|SI CANAL EN ['WEB', 'APP'] Y ES_TARJETA_NUEVA == VERDADERO Y<br>MONTO_TX > 1500 ENTONCES REVISAR|Válida|
|V04|SI NO (MONEDA == 'PEN') Y MONTO_TX > PROMEDIO_30D * 5<br>ENTONCES BLOQUEAR|Válida|
|L01|SI MONTO_TX > 50$0 ENTONCES BLOQUEAR|LEX001|
|L02|SI PAIS_ORIGEN == 'PE ENTONCES PERMITIR|LEX002|
|S01|MONTO_TX > 5000 ENTONCES BLOQUEAR|SIN001|
|S02|SI MONTO_TX > 5000 ENTONCES|SIN002|
|S03|SI (MONTO_TX > 5000 ENTONCES BLOQUEAR|SIN003|
|E01|SI MONTO_TOTAL > 100 ENTONCES REVISAR|SEM001|
|E02|SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR|SEM002|
|E03|SI CANAL > 'WEB' ENTONCES REVISAR|SEM003|
|E04|SI CANAL EN ['WEB', 3] ENTONCES REVISAR|SEM005|
|E05|SI HORA_TX > 25 ENTONCES BLOQUEAR|SEM007|



### **Anexo B. Matriz de trazabilidad objetivo – requerimiento – código – prueba** 

|**OE**|**Requerimientos**|**Módulos de código**|**Pruebas**|
|---|---|---|---|
|OE1|RF2|grammar/AntifraudeLexer.g4;<br>frontend/lexer.py;<br>infrastructure/visualization/automatas.py|tests/unit/test_lexer.py; corpus<br>léxico|
|OE2|RF3, RF4|grammar/AntifraudeParser.g4;<br>frontend/parser.py; frontend/ast_builder.py|tests/unit/test_parser.py;<br>test_ast_builder.py|
|OE3|RNF1, RNF3|scripts/generar_parser; frontend/generated/|tests/perf/test_rendimiento.py|
|OE4|RF5, RF6, RNF4,<br>RNF5|semantic/symbol_table.py;<br>semantic/type_checker.py; semantic/checks/|tests/unit/test_semantic.py;<br>corpus semántico|
|OE5|RF1, RF7–RF13,<br>RNF2, RNF6, RNF7|backend/; runtime/evaluator.py;<br>pipeline/compiler.py; api/; web/|tests/integration/; postman/;<br>tests/e2e/ (Selenium);<br>SonarQube|



59 

