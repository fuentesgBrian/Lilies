# Desarrollo

## Fases

El MVP actual cubre Fase 1 (geometría y API) y Fase 2 (visualizador 3D), con
controles mínimos de capas y densidad.

Pendiente para fases posteriores:

- Bloom con `EffectComposer`
- Animación orgánica completa y `bloomProgress` en la interfaz
- Captura PNG
- Pruebas de navegador automatizadas
- Capturas y publicación en GitHub

## Semilla y densidad

Cada pétalo genera un banco máximo de partículas con la misma semilla. Al bajar
o subir la densidad se toma un prefijo estable de ese banco, de modo que la
distribución no se rebaraja por completo.

## Límites

Los enteros fuera de rango se recortan. Los tipos inválidos y las paletas
desconocidas se rechazan con HTTP 400.
