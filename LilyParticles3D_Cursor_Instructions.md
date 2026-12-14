# LilyParticles3D --- Instrucciones maestras para Cursor

> **Objetivo:** desarrollar un generador interactivo de lirios 3D con
> estética generativa inspirada en TouchDesigner: pétalos representados
> mediante partículas, líneas, puntos luminosos, trazos y superficies
> translúcidas sobre fondo oscuro.
>
> **Stack principal:** Python + NumPy + Flask (backend geométrico) y
> Three.js + WebGL (visualizador interactivo).
>
> **Nombre del proyecto:** `LilyParticles3D`

------------------------------------------------------------------------

## 1. Instrucción principal para Cursor

Actúa como ingeniero senior especializado en gráficos generativos,
geometría procedural, Python, NumPy, Three.js y WebGL.

Desarrolla el proyecto directamente en el repositorio abierto. Antes de
modificar archivos:

1.  Inspecciona la estructura actual del repositorio.
2.  Lee los archivos existentes, dependencias, configuración y README.
3.  Identifica qué partes ya funcionan y qué falta.
4.  No sobrescribas trabajo existente sin justificarlo.
5.  Presenta primero un plan breve con los archivos que crearás o
    modificarás.
6.  Implementa por etapas pequeñas y valida cada etapa ejecutando las
    pruebas o comandos correspondientes.
7.  Informa siempre qué archivos modificaste y qué comandos ejecutaste.

No inventes que un repositorio externo contiene funcionalidades que no
hayas comprobado. Si utilizas código o ideas de terceros, verifica su
licencia y atribuye la fuente en `THIRD_PARTY_NOTICES.md`. Prioriza una
implementación propia y reproducible.

**No construyas una flor 3D convencional y le agregues unos pocos puntos
como decoración.** La identidad visual debe surgir de la representación
híbrida de la superficie floral mediante partículas, trazos, líneas y
capas de puntos, conservando una silueta de lirio reconocible.

No agregues dependencias innecesarias. Mantén el código modular, legible
y configurable.

------------------------------------------------------------------------

## 2. Resultado esperado

Una aplicación web local que permita visualizar e interactuar con un
lirio oriental (*Lilium*) tridimensional.

### Dirección artística

-   Fondo negro o casi negro.
-   Pétalos en rojo, carmesí, fucsia y rosa.
-   Bordes de pétalos definidos por partículas y pequeños trazos.
-   Interior de los pétalos con densidad variable de puntos.
-   Líneas finas que sigan la curvatura y nervaduras de cada pétalo.
-   Superficie translúcida como capa secundaria, no como elemento
    dominante.
-   Estambres visibles, con filamentos finos y anteras amarillas.
-   Tallo y hojas verdes discretos.
-   Resplandor controlado (*glow/bloom*), evitando quemar los detalles.
-   Apariencia orgánica, digital, escaneada y ligeramente holográfica.
-   Variación natural entre pétalos; evitar simetría mecánica excesiva.

### Prioridad visual

1.  Silueta y geometría reconocible del lirio.
2.  Partículas distribuidas sobre la superficie real de los pétalos.
3.  Líneas y trazos que describan la estructura floral.
4.  Profundidad 3D, iluminación y transparencia.
5.  Animación orgánica e interacción.

------------------------------------------------------------------------

## 3. Arquitectura propuesta

Separar la generación geométrica del renderizado.

``` text
LilyParticles3D/
├── app.py
├── requirements.txt
├── README.md
├── LICENSE
├── THIRD_PARTY_NOTICES.md
├── .gitignore
├── lily3d/
│   ├── __init__.py
│   ├── config.py
│   ├── geometry/
│   │   ├── __init__.py
│   │   ├── petal.py
│   │   ├── flower.py
│   │   ├── stem.py
│   │   └── sampling.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── templates/
│   │   └── index.html
│   └── static/
│       ├── css/
│       │   └── style.css
│       └── js/
│           ├── main.js
│           ├── scene.js
│           ├── flower.js
│           ├── particles.js
│           ├── controls.js
│           └── ui.js
├── tests/
│   ├── test_geometry.py
│   └── test_api.py
└── docs/
    ├── DESIGN.md
    └── DEVELOPMENT.md
```

Puedes adaptar esta estructura si el repositorio ya tiene una
arquitectura válida. Evita crear módulos vacíos o fragmentar código sin
necesidad.

### Responsabilidades

**Python / NumPy** - Generar superficies paramétricas de pétalos. -
Calcular normales, coordenadas y colores. - Muestrear puntos sobre las
superficies. - Generar nervaduras, bordes y curvas. - Crear tallo, hojas
y estambres. - Entregar geometría serializable en JSON. - Permitir
controlar densidad, semilla aleatoria y parámetros de forma.

**Flask** - Servir la aplicación web. - Exponer un endpoint de
geometría. - Validar parámetros de entrada y limitar valores. - Devolver
errores JSON claros. - No almacenar estado global de una sesión de
usuario.

**Three.js / WebGL** - Crear la escena 3D y cámara. - Renderizar
partículas, líneas y superficies. - Gestionar iluminación, transparencia
y efectos. - Permitir órbita, zoom y desplazamiento de cámara. - Animar
la flor sin bloquear la interfaz. - Actualizar parámetros visuales en
tiempo real.

------------------------------------------------------------------------

## 4. Geometría procedural del lirio

Crear una función paramétrica para cada pétalo.

Cada pétalo debe tener: - Base estrecha conectada al centro floral. -
Zona media ancha. - Punta progresivamente estrecha. - Curvatura
longitudinal. - Curvatura transversal. - Bordes ondulados leves. -
Variación de orientación, inclinación y longitud. - Espesor visual
mediante superficie de doble cara o capas de puntos, sin geometría
innecesariamente pesada.

Usar parámetros normalizados `u` y `v`:

-   `u ∈ [0, 1]`: desde la base hasta la punta.
-   `v ∈ [-1, 1]`: desde un borde lateral hasta el otro.

La función debe producir coordenadas `(x, y, z)` y permitir modificar
sus parámetros sin reescribir el algoritmo.

### Composición floral

Implementar inicialmente: - 6 pétalos principales, distribuidos
alrededor del eje central. - Pétalos con pequeñas diferencias de tamaño
y orientación. - 6 estambres con filamentos y anteras. - 1 pistilo
central. - 1 tallo curvo. - 2--4 hojas lanceoladas.

No fijar todos los pétalos en un mismo plano. El lirio debe tener
volumen y profundidad.

### Muestreo de partículas

Las partículas deben muestrearse sobre la superficie del pétalo, no en
una nube volumétrica independiente.

Implementar al menos: - Muestreo uniforme o ponderado sobre la
superficie. - Mayor densidad opcional en bordes y nervaduras. -
Variación de tamaño. - Pequeña variación cromática. - Semilla aleatoria
configurable para reproducir exactamente una generación. - Distribución
estable al cambiar la densidad.

Evitar que los puntos formen una cuadrícula evidente. Si se usa una
malla regular para la superficie, utilizar muestreo aleatorio o de baja
discrepancia para las partículas.

------------------------------------------------------------------------

## 5. Sistema visual híbrido

Crear capas independientes, con controles para activarlas y
desactivarlas.

  Capa                  Representación                    Importancia
  --------------------- --------------------------------- -------------
  Particle field        Puntos sobre los pétalos          Muy alta
  Edge particles        Puntos que delimitan los bordes   Muy alta
  Vein traces           Líneas que recorren los pétalos   Alta
  Wireframe             Segmentos estructurales sutiles   Alta
  Translucent surface   Malla con transparencia           Media
  Glow                  Resplandor de puntos y trazos     Media
  Stem and leaves       Curvas y superficies verdes       Media
  Stamens               Filamentos y anteras              Alta

### Apariencia de partículas

-   Usar `THREE.Points` y `BufferGeometry` para grandes conjuntos de
    puntos.
-   Evitar crear un objeto Three.js independiente por partícula.
-   Usar atributos de color por vértice.
-   Permitir tamaños diferentes cuando el rendimiento lo permita.
-   Utilizar blending aditivo de manera moderada.
-   Evitar `depthWrite` incorrecto en materiales transparentes.
-   Añadir pequeñas estelas solo si no afectan significativamente al
    rendimiento.

### Paletas

Implementar al menos tres perfiles:

1.  **Rose:** rosa, rojo y magenta.
2.  **Neon:** fucsia, violeta y rosa eléctrico.
3.  **Ember:** carmesí, rojo y naranja cálido.

Los colores deben ser configurables desde un único archivo o estructura
de configuración. No duplicar paletas en múltiples módulos.

### Efectos

Implementar primero los efectos básicos con materiales y blending de
Three.js. Después evaluar un postprocesado Bloom mediante
`EffectComposer` y `UnrealBloomPass`.

El Bloom debe poder desactivarse y tener controles de
intensidad/radio/umbral si se incorpora.

------------------------------------------------------------------------

## 6. Interacción y animación

### Cámara

-   OrbitControls.
-   Rotación con mouse.
-   Zoom con rueda.
-   Desplazamiento de cámara.
-   Botón para restablecer vista.
-   Límites de zoom para evitar perder la flor.

### Controles visuales

La interfaz debe permitir: - Activar/desactivar partículas. -
Activar/desactivar líneas. - Activar/desactivar superficie. -
Activar/desactivar tallo y hojas. - Activar/desactivar estambres. -
Cambiar paleta. - Cambiar densidad de partículas. - Cambiar tamaño de
partículas. - Cambiar intensidad del brillo. - Cambiar velocidad de
animación. - Pausar/reanudar. - Restablecer cámara. - Exportar una
captura PNG.

### Animación orgánica

No rotar solamente la flor completa. Incorporar movimiento sutil y
configurable: - Oscilación ligera de pétalos. - Vibración muy pequeña de
partículas. - Movimiento lento del tallo. - Variaciones de fase entre
pétalos. - Movimiento continuo sin saltos al reiniciar.

La animación debe ser determinista cuando se configure una semilla y un
tiempo de simulación fijo.

Usar `requestAnimationFrame` y `deltaTime`; no depender de FPS fijo.

### Apertura de la flor

Preparar una animación de apertura gradual: - Estado inicial: pétalos
parcialmente cerrados. - Estado intermedio: pétalos desplegándose. -
Estado final: flor abierta.

Exponer un parámetro normalizado `bloomProgress` entre `0` y `1`. La
geometría debe actualizarse eficientemente, preferiblemente mediante
atributos de buffer o transformaciones precomputadas.

------------------------------------------------------------------------

## 7. Interfaz

Diseñar una interfaz oscura, técnica y minimalista, inspirada en
herramientas de visualización generativa.

### Distribución

-   Barra superior: nombre, versión y estado del renderizador.
-   Panel izquierdo: capas y controles de animación.
-   Centro: viewport 3D grande.
-   Panel derecho: paletas, métricas y exportación.
-   Pie: información técnica y estado.

Debe ser responsive para escritorio y móvil.

### Métricas visibles

-   Número de pétalos.
-   Cantidad de partículas.
-   Cantidad de vértices.
-   Cantidad de segmentos.
-   FPS aproximados, si se pueden medir sin impacto relevante.
-   Estado de conexión con el backend.

No mostrar métricas inventadas: calcularlas a partir de los buffers
reales.

------------------------------------------------------------------------

## 8. API propuesta

Crear como mínimo:

### `GET /api/health`

Devuelve estado del servicio y versión.

### `GET /api/lily`

Parámetros opcionales: - `density`: densidad de partículas, con límites
documentados. - `seed`: semilla reproducible. - `petals`: número de
pétalos, inicialmente 6. - `palette`: perfil cromático, si la paleta se
genera en backend.

Respuesta JSON: - `vertices` - `normals` - `colors` - `indices` -
`particles` - `particle_colors` - `edge_particles` - `vein_lines` -
`wire_lines` - `stem` - `leaves` - `stamens` - `stats` - `config`

Validar los parámetros y devolver códigos HTTP adecuados. No permitir
valores arbitrarios que puedan causar uso excesivo de memoria.

**Optimización:** si el JSON se vuelve demasiado grande, evaluar buffers
tipados binarios o compresión HTTP. No introducir esa complejidad hasta
medir que sea necesaria.

------------------------------------------------------------------------

## 9. Rendimiento y calidad

Objetivo inicial: - 5.000--20.000 partículas en escritorio moderno. -
Interacción fluida con cámara. - No crear miles de objetos Three.js
individuales. - Reutilizar geometrías y materiales. - Liberar recursos
con `dispose()` al regenerar. - Evitar recalcular geometría completa en
cada frame. - Mantener el backend independiente del renderizador. -
Controlar la resolución del renderer y el pixel ratio.

No afirmar que se alcanza una tasa de FPS específica sin medirla. Añadir
una prueba de rendimiento que registre: - cantidad de partículas, -
tiempo de generación Python, - tamaño aproximado de respuesta, - tiempo
de carga en navegador, - FPS durante una prueba controlada.

------------------------------------------------------------------------

## 10. Pruebas obligatorias

Crear pruebas automatizadas para:

### Geometría

-   La función genera datos finitos, sin `NaN` ni infinitos.
-   Los índices de la malla están dentro de rango.
-   Las dimensiones de posiciones, colores y normales coinciden.
-   La geometría contiene pétalos y tallo.
-   La densidad respeta los límites.
-   La misma semilla produce el mismo resultado.
-   La geometría no colapsa en un único punto o plano.

### API

-   `/api/health` devuelve estado correcto.
-   `/api/lily` responde JSON válido.
-   Parámetros fuera de rango se limitan o rechazan según la política
    documentada.
-   Parámetros inválidos producen errores comprensibles.
-   La respuesta contiene estadísticas coherentes.

### Navegador

-   La escena carga sin errores de consola.
-   La cámara funciona.
-   Los controles activan/desactivan capas.
-   La regeneración no acumula geometrías ni memoria.
-   La captura PNG se descarga correctamente.

------------------------------------------------------------------------

## 11. Ejecución local

Documentar y comprobar estos pasos para Windows PowerShell:

``` powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Abrir:

``` text
http://127.0.0.1:5000
```

Si PowerShell bloquea la activación del entorno virtual:

``` powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

El proyecto debe indicar que Three.js se carga desde CDN o,
alternativamente, documentar cómo instalarlo localmente. No presentar la
aplicación como completamente offline si depende de recursos CDN.

------------------------------------------------------------------------

## 12. GitHub

Preparar: - `README.md` con descripción, capturas, instalación y uso. -
`LICENSE` MIT, solo para código original y componentes cuya licencia
permita esa distribución. - `.gitignore`. - `THIRD_PARTY_NOTICES.md`. -
`requirements.txt`. - Instrucciones de ejecución. - Capturas del
visualizador.

Comandos para publicar, una vez revisado el contenido:

``` powershell
git init
git add .
git commit -m "Initial LilyParticles3D implementation"
git branch -M main
git remote add origin https://github.com/USUARIO/LilyParticles3D.git
git push -u origin main
```

Sustituir `USUARIO` por el nombre real de la cuenta y crear previamente
el repositorio vacío en GitHub. No inventar el nombre de usuario ni
afirmar que se publicó si no se ejecutó el push.

------------------------------------------------------------------------

## 13. Fases de desarrollo

Trabajar en este orden. No saltar a efectos avanzados antes de validar
la geometría.

### Fase 1 --- Geometría

-   Crear pétalo paramétrico.
-   Construir seis pétalos.
-   Crear tallo, hojas y estambres.
-   Muestrear partículas sobre superficies.
-   Validar con pruebas Python.

**Criterio de aceptación:** la API devuelve una flor completa y
coherente, con geometría reproducible.

### Fase 2 --- Visualizador 3D

-   Crear escena Three.js.
-   Renderizar superficies, puntos y líneas.
-   Añadir cámara y controles.
-   Integrar la API Flask.

**Criterio de aceptación:** la flor se ve en el navegador y puede
inspeccionarse desde cualquier ángulo.

### Fase 3 --- Estética hybrid

-   Ajustar densidad y distribución de partículas.
-   Definir trazos de borde y nervaduras.
-   Añadir transparencia y glow.
-   Ajustar paletas.

**Criterio de aceptación:** la lectura visual está dominada por
partículas y trazos, no por una malla sólida.

### Fase 4 --- Animación

-   Oscilación orgánica.
-   Apertura gradual de pétalos.
-   Controles de velocidad y pausa.

**Criterio de aceptación:** movimiento fluido y configurable, sin
reconstruir toda la escena innecesariamente por frame.

### Fase 5 --- Interfaz y exportación

-   Paneles de controles.
-   Métricas reales.
-   Captura PNG.
-   Responsive.

**Criterio de aceptación:** todas las opciones de la interfaz funcionan
y no hay controles decorativos sin acción.

### Fase 6 --- Estabilización y GitHub

-   Pruebas automatizadas.
-   Corrección de errores.
-   Documentación.
-   Capturas.
-   Revisión de licencias.
-   Publicación.

**Criterio de aceptación:** otra persona puede clonar el repositorio,
instalar dependencias y ejecutar la aplicación siguiendo el README.

------------------------------------------------------------------------

## 14. Fuera del alcance inicial

No implementar todavía: - Webcam o seguimiento de manos. - Entrenamiento
de modelos de IA. - Simulación física compleja. - Múltiples especies de
flores. - Editor nodal. - Exportación de video de alta resolución. -
Integración con TouchDesigner.

Dejar la arquitectura preparada para extensiones futuras, pero priorizar
un MVP funcional y visualmente convincente.

------------------------------------------------------------------------

## 15. Referencias visuales del proyecto

La referencia principal es una visualización de lirios rojos/rosados en
3D, sobre fondo negro, con apariencia de puntos, líneas y superficies
escaneadas, mostrada en una captura de TouchDesigner.

También se proporcionó este Reel de Instagram como referencia adicional:

https://www.instagram.com/reel/DgK1F-hs8Ui/?dmpr=cG42NXRudGg4bDl6

Si el entorno de desarrollo no puede acceder al Reel, no asumir detalles
de su animación. Solicitar al usuario que agregue un MP4 o capturas al
directorio `docs/references/` y documentar qué aspectos visuales se
pudieron observar.

La captura de referencia disponible debe tratarse como guía estética, no
como una especificación exacta de geometría o movimiento.

------------------------------------------------------------------------

## 16. Primera tarea que debes ejecutar ahora

Comienza por **Fase 1 y Fase 2**, con un MVP funcional de extremo a
extremo.

Antes de programar: 1. Inspecciona el repositorio actual. 2. Informa la
estructura y el estado encontrado. 3. Propón los cambios concretos. 4.
Espera confirmación si los cambios implican eliminar o reemplazar
archivos existentes.

Después: 1. Implementa la geometría paramétrica y el muestreo de
partículas. 2. Añade la API Flask. 3. Crea el visualizador Three.js. 4.
Ejecuta las pruebas. 5. Corrige los errores detectados. 6. Entrega
comandos exactos para ejecutar localmente.

**Definición de terminado del MVP:** al abrir `http://127.0.0.1:5000`,
debe aparecer un lirio 3D reconocible, compuesto visualmente por
partículas, líneas y una superficie translúcida opcional. El usuario
debe poder rotarlo, acercarse, alejarse, activar capas y cambiar
densidad sin recargar manualmente la página.
