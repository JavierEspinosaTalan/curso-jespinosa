# Curso Agentic Software Development · Proyecto de prácticas (Python)

API REST de gestión de solicitudes con Python, FastAPI y pytest. Sobre este proyecto se practica el flujo:

**Historia → Planner → Especificación aprobada → Developer → Tester → Reviewer → Correcciones → PR**

## Requisitos
Python 3.12 o superior, Git, VS Code con GitHub Copilot y GitHub CLI.

## Puesta en marcha (Windows, PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.\scripts\check.ps1                                          # ruff + formato + mypy + pytest
.venv\Scripts\python -m uvicorn app.main:app --reload        # http://localhost:8000  ·  docs: /docs
```
Si PowerShell no deja ejecutar `scripts\check.ps1`, usa: `powershell -ExecutionPolicy Bypass -File .\scripts\check.ps1`.

En Linux o macOS, cambia `.venv\Scripts\python` por `.venv/bin/python`.

## Uso

### `POST /requests`
Crea una solicitud y la guarda en memoria (se pierde al reiniciar la API).

Cuerpo (JSON):
| Campo | Tipo | Reglas |
|---|---|---|
| `title` | cadena | Obligatorio. Se recortan los espacios iniciales y finales; no puede quedar vacío ni superar 100 caracteres. |
| `description` | cadena | Opcional; por defecto `""`. Se guarda sin cambios. |

```powershell
curl -X POST http://localhost:8000/requests -H "Content-Type: application/json" -d '{"title": "Laptop", "description": "Need a laptop"}'
```

Respuesta `201`:
```json
{
  "id": "0b0f3c0e-6d0e-4b3a-9a53-6f2f4c1f6c11",
  "title": "Laptop",
  "description": "Need a laptop",
  "status": "open",
  "created_at": "2026-12-02T15:07:33.987000+00:00"
}
```

Errores: `400` con `{ "error": "mensaje" }` si falta `title`, está vacío, tiene solo espacios o supera 100 caracteres, si el JSON está mal formado, si el cuerpo no es un objeto o si `title` o `description` no son cadenas.

Más ejemplos de peticiones en `docs/api.http`.

## Contenido
| Ruta | Para qué sirve |
|---|---|
| `.github/copilot-instructions.md` | Reglas generales del proyecto para Copilot |
| `AGENTS.md` | Entorno, comandos, flujo de trabajo y reglas operativas para los agentes |
| `docs/arquitectura.md` | Estructura y capas del código |
| `docs/specs/_plantilla.md` | Plantilla de especificación de una historia |
| `docs/backlog/` | Historias H1–H6 (se crean como issues con `scripts/crear-issues.ps1`) |
| `docs/api.http` | Peticiones de prueba manual (extensión REST Client) |
| `.github/ISSUE_TEMPLATE/historia.md` | Plantilla para nuevas historias |
| `.github/pull_request_template.md` | Plantilla de PR con la Definition of Done |
| `.github/workflows/ci.yml` | CI: ruff, formato, mypy, tests y auditoría de dependencias |

Los agentes (`.github/agents/`) no vienen incluidos: se construyen durante el curso.
