# Despliegue: front en Vercel + API aparte

Vercel sirve solo archivos estáticos, así que **el front va en Vercel y la API (con su base de
datos) va en otro lado**. El navegador del usuario habla con las dos:

```
Navegador ──► Vercel (web/dist, estático)
    └───────► API de CENTINELA (contenedor, HTTPS) ──► base de datos
```

Para que se vea funcional hacen falta tres cosas:

1. El front compilado con `VITE_API_URL` apuntando a la API.
2. La API publicada en **HTTPS** (el navegador bloquea una API `http://` desde una página `https://`).
3. La API con **CORS** que permita el dominio de Vercel.

## 1. Lo que ya está listo en el repositorio

- `web/vercel.json`: build de Vite y reescritura a `index.html` (las rutas como `/reglas` o
  `/dashboard` funcionan al recargar).
- El front no tiene rutas fijas: toda llamada sale de `VITE_API_URL` (`web/src/api/client.ts`).
  Monaco, fuentes y gráficos van empaquetados, sin CDN.
- `Dockerfile` de la API: al arrancar ejecuta `centinela migrar` (crea la base y las tablas si
  faltan) y escucha en `$PORT` (lo que definen Render, Railway o Fly) o en 8000.
- CORS configurable con dos variables:
  - `API_CORS_ORIGINS`: lista JSON de orígenes exactos.
  - `API_CORS_ORIGIN_REGEX`: expresión regular, útil para las vistas previas de Vercel.

## 2. Ensayo que se hizo

Se compiló el front con `VITE_API_URL=http://127.0.0.1:8001/api/v1`, se sirvió como estático
(`vite preview`, puerto 4173) y se levantó una API distinta (puerto 8001) con SQLite vacía y CORS
solo para `http://localhost:4173`. Las **10 pruebas E2E de Selenium pasaron** contra ese entorno:

```powershell
cd web; $env:VITE_API_URL = "http://127.0.0.1:8001/api/v1"; npm run build; npx vite preview --port 4173
# otra terminal
$env:DATABASE_URL = "sqlite:///./demo.db"; $env:API_CORS_ORIGINS = '["http://localhost:4173"]'
.\.venv\Scripts\centinela.exe migrar
.\.venv\Scripts\python.exe -m uvicorn centinela.api.main:app --port 8001
# tercera terminal
$env:CENTINELA_WEB_URL = "http://localhost:4173"; $env:CENTINELA_API_URL = "http://127.0.0.1:8001/api/v1"
.\.venv\Scripts\python.exe -m pytest -m e2e tests/e2e
```

No se probó contra proveedores reales (Vercel, Render, etc.): requieren una cuenta.

## 3. Publicar el front en Vercel

1. En Vercel: **Add New → Project** e importa el repositorio de GitHub (puede ser privado).
2. **Root Directory:** `web`. El resto lo toma de `vercel.json` (Vite, `npm ci`, `npm run build`).
3. **Environment Variables:** `VITE_API_URL` = `https://<tu-api>/api/v1` (en *Production* y *Preview*).
   Es una variable de **compilación**: si la cambias, hay que volver a desplegar.
4. **Deploy.** Anota el dominio (por ejemplo `https://centinela.vercel.app`) para el CORS de la API.

## 4. Dónde poner la API

| Opción | Cuándo conviene | Costo / límites |
|---|---|---|
| **A. Tu computador + túnel HTTPS** | Sustentación o demo en vivo | Gratis; el equipo debe estar encendido; la URL del túnel rápido cambia en cada arranque |
| **B. Contenedor en la nube con SQLite** | Enlace que quede disponible para el jurado | Plan gratuito suele dormir la API (primer acceso lento); en SQLite los datos se pierden al reiniciar |
| **C. Contenedor en la nube + SQL Server (Azure SQL o contenedor)** | Entorno completo y persistente | Mayor costo y configuración |

La app funciona con SQLite porque la simulación usa el evaluador del AST y no la vista T-SQL; esa
vista solo se despliega en SQL Server para las pruebas de equivalencia.

### A. Túnel desde tu computador

```powershell
docker compose up -d sqlserver
.\.venv\Scripts\python.exe -m uvicorn centinela.api.main:app --port 8000
winget install Cloudflare.cloudflared      # una sola vez
cloudflared tunnel --url http://localhost:8000
```

El túnel imprime una URL `https://….trycloudflare.com`: esa es la base de `VITE_API_URL`
(termina en `/api/v1`). En tu `.env` agrega el dominio de Vercel y reinicia la API:

```
API_CORS_ORIGINS=["https://centinela.vercel.app"]
```

### B. Contenedor en la nube con SQLite (Render, Railway o Fly.io)

Crea un servicio web desde el `Dockerfile` de la raíz y define estas variables en el panel de la
plataforma (no en el repositorio):

```
DATABASE_URL=sqlite:///./centinela.db
API_CORS_ORIGINS=["https://centinela.vercel.app"]
API_CORS_ORIGIN_REGEX=https://centinela-.*\.vercel\.app
```

La plataforma define `PORT`. La primera vez, el contenedor crea las tablas y el catálogo de campos
solo. Las reglas y simulaciones guardadas se pierden si la plataforma recrea el contenedor.

### C. Con SQL Server

Usa las mismas variables del `.env.example` (`MSSQL_HOST`, `MSSQL_PORT`, `MSSQL_DB`, `MSSQL_USER`,
`MSSQL_SA_PASSWORD`) o una `DATABASE_URL` completa. La imagen ya trae el driver ODBC 18. La contraseña
solo va en el panel de la plataforma.

## 5. Comprobar el despliegue

```powershell
curl https://<tu-api>/api/v1/salud                       # {"estado":"ok", ...}
curl -i -X OPTIONS https://<tu-api>/api/v1/compilar `
  -H "Origin: https://centinela.vercel.app" -H "Access-Control-Request-Method: POST"
                                                          # debe incluir access-control-allow-origin
```

Luego abre el dominio de Vercel, compila `ejemplos/referencia.cnl` y descarga el PDF. Para repetir
las 10 pruebas E2E contra lo publicado, define `CENTINELA_WEB_URL` y `CENTINELA_API_URL`.

Si la pantalla carga pero las acciones fallan, casi siempre es una de estas:

- `VITE_API_URL` mal escrita o sin `/api/v1` (hay que volver a desplegar el front);
- API en `http://` desde una página `https://`;
- el dominio de Vercel no está en `API_CORS_ORIGINS` ni coincide con `API_CORS_ORIGIN_REGEX`.

## 6. Despliegue realizado

- Front (Vercel, Root Directory `web`): https://centinela-dsl-antifraude.vercel.app
- API (Render, Docker, SQLite): https://centinela-dsl-antifraude.onrender.com/api/v1
- Las **10 pruebas E2E de Selenium pasaron** contra estas dos direcciones
  (`CENTINELA_WEB_URL` y `CENTINELA_API_URL`).
- El plan gratuito de Render duerme la API tras 15 minutos sin uso (el primer acceso tarda cerca de
  un minuto) y la base SQLite se pierde si recrea el contenedor.

## 7. Que el entorno se mantenga listo (demo)

El plan gratuito de Render tiene dos limitaciones: duerme la API tras 15 minutos sin uso y recrea
el contenedor de vez en cuando (con SQLite, la base se pierde). Se cubren así:

**Datos de demostración automáticos.** Al arrancar, el contenedor ejecuta `centinela sembrar`
después de `centinela migrar`. Si la base no tiene reglas ni compilaciones, carga las 5 reglas de
`pipeline/servicios/demo.py`, las activa y simula 10 000 transacciones (semilla 42: 624 bloqueadas,
3 753 a revisión, 5 623 permitidas). Si ya hay datos, no hace nada, así que no duplica ni pisa lo
que se haya creado. Lo que alguien cree a mano sigue perdiéndose si Render recrea el contenedor.
Para desactivarlo, cambia el `CMD` del `Dockerfile`.

```powershell
.\.venv\Scripts\centinela.exe sembrar      # a mano, en cualquier entorno
```

**Que la API no se duerma.** Crea un monitor gratuito (por ejemplo, UptimeRobot) de tipo HTTP(s)
con la dirección `https://<tu-api>.onrender.com/api/v1/salud` y un intervalo de 5 minutos.

