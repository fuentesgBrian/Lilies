# LilyParticles3D

Generador interactivo de ramos 3D con estética generativa: lirios, rosas, lavanda,
tulipanes y surtido, descritos por partículas, trazos, nervaduras y una superficie
translúcida sobre fondo oscuro.

La geometría se calcula en Python/NumPy. Flask sirve la aplicación y el endpoint
`/api/lily`. El navegador renderiza la flor con Three.js y WebGL.

## Requisitos

- Windows con PowerShell
- Python 3.11 o superior
- Navegador moderno con WebGL
- Acceso a internet para cargar Three.js desde CDN

La aplicación **no es completamente offline**: Three.js `0.160.1` se obtiene de
jsDelivr.

## Instalación y ejecución

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Si PowerShell bloquea la activación del entorno virtual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

Abrir:

```text
http://127.0.0.1:5000
```

## Uso

- Arrastra para orbitar, usa la rueda para zoom y el botón derecho para desplazar.
- Activa o desactiva capas: partículas, bordes, nervaduras, wireframe, superficie, tallo y estambres.
- Elige el tipo de flor en la barra inferior: lirios, rosas, lavanda, tulipanes o surtido.
- Cada selección genera un ramo de al menos 10 flores.
- Arrastra para orbitar y usa la rueda para acercar.

## API

### `GET /api/health`

Devuelve estado y versión.

### `GET /api/lily`

Parámetros opcionales:

| Parámetro | Predeterminado | Límites | Política |
| --- | --- | --- | --- |
| `density` | 12000 | 1000–20000 | se limita al rango |
| `seed` | 42 | 0–2147483647 | se limita al rango |
| `petals` | 6 | 3–8 | se limita al rango |
| `count` | según especie, mínimo 10 | 10–16 | se limita al rango |
| `species` | `lily` | `lily`, `rose`, `lavender`, `tulip`, `mixed` | valor desconocido: HTTP 400 |
| `palette` | `rose` | `rose`, `neon`, `ember` | valor desconocido: HTTP 400 |
| `bloom` | 1 | 0–1 | se limita al rango |

Los valores no numéricos devuelven HTTP 400 con un mensaje JSON.

## Pruebas

```powershell
python -m pytest -q
```

## Estructura

- `lily3d/geometry/`: pétalos paramétricos, tallo, muestreo y composición floral
- `lily3d/api/`: endpoints Flask
- `lily3d/static/` y `lily3d/templates/`: visualizador Three.js
- `tests/`: pruebas de geometría y API

## Página estática

GitHub Pages no ejecuta Flask. Para publicarla, genera los ramos y sube esos archivos:

```powershell
python export_static.py
```

En GitHub, abre **Settings → Pages**, elige la rama `main` y la carpeta raíz. La página queda en:

```text
https://fuentesgbrian.github.io/Lilies/
```

## Licencia

El código original se distribuye bajo MIT. Three.js conserva su propia licencia MIT;
ver `THIRD_PARTY_NOTICES.md`.
