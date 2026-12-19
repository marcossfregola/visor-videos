# STATUS — Visor de Videos

## Punto de retomada — Visor Galería y Detalle (2026-12-19)

**Versiones.** `main` conserva la línea histórica de Beta 7. Para retomar este trabajo partir de [Beta 9 · B9.9](https://github.com/marcossfregola/visor-videos/tree/6181a305c31601f3aae0fb40d2d0fecb5b159ae5), confirmada en `beta9` y `v9.0-beta`. La **Prueba R2** es una variante experimental de esa base: en la PC de desarrollo, el acceso **Visor de Videos - Prueba** muestra **Prueba R2** al pie. El acceso habitual y la Beta 9 original siguen intactos.

### Diseño y cambios que están disponibles

- **Galería** prioriza el video, los fotogramas y los fragmentos por encima de los controles. **Filas anchas** es el modo inicial, un video por fila y a todo el ancho; **Cuadrícula** es la alternativa compacta. Rueda para recorrer, puntero para previsualizar sin abrir, conservación de carpeta, búsqueda y ubicación al alternar o al volver de Detalle. El visor recuerda el modo elegido.
- **Detalle** es una vista separada y amplia para reproducir el seleccionado y marcar el inicio y fin de un segmento. Las funciones existentes de renombrado, movimiento y exportación no se rediseñaron.
- **R2** corrige dos problemas observados: al expandir, las miniaturas se comprimían en la misma altura; en Cuadrícula sólo se veía parte de las imágenes. Ahora la expansión deja intacta la tira y agrega el desarrollo debajo, desplazando la fila siguiente. Las miniaturas en Cuadrícula se ven completas aun colapsadas, con controles sin superposición; la tarjeta expandida ocupa todo el ancho.
- La clasificación existente por colores personalizables se aplica a **marcadores y segmentos**, no al video entero. **Favoritos, categorías por video, Recientes y Para revisar** no se implementaron. Reordenar botones y mejorar la gestión de miniaturas son propuestas, no cambios de este corte.

### Evidencia y cómo continuar

La prueba inicial se verificó con 16 clips sintéticos. Se probó la rueda, vista previa con el puntero, reproducción en Detalle, marcado de un tramo y retorno a la galería. Con R2 se verificaron geometría en ambos modos, expandir/colapsar, relación de aspecto y controles sin superposición. No se probó R2 sobre un catálogo personal grande ni se publicó un instalador nuevo.

En el cotejo del 19/12, los 27 módulos Python base presentes en la copia de prueba coincidieron con B9.9, ignorando sólo diferencias de fin de línea. Se preservó la [fuente exacta de R2](https://github.com/marcossfregola/visor-videos/blob/f94aa25c495eb49ca4afea069a7c7709220b0be2/prototipos/galeria_r2/visor_prueba.py) en `review/visor-galeria-r2-20261219`, rama nacida de B9.9. Es código de prototipo, no una nueva versión estable. Para reproducir, usar una copia independiente de B9.9 y colocar el archivo R2 junto a `visor_videos.py`; usar Python 3.13, PySide6, FFmpeg/FFprobe y una base, configuración, cache y medios de prueba separados. No sustituir el acceso habitual ni ejecutar contra el catálogo real. No se publicaron bases, cache, miniaturas, videos, configuraciones personales, lanzadores locales ni respaldos.

Siguiente paso: probar ambas vistas con una carpeta grande, midiendo fluidez de rueda/puntero, expansión, retorno desde Detalle y miniaturas pendientes o en blanco a densidades altas. Después decidir la integración de R2 y prioridades; no dar por aprobadas funciones nuevas.

## Antecedente de `main` — línea Beta 7

## Fase actual

**Beta 7 — B7.13 cerrada y publicada.**

- Commit oficial de cierre funcional `f9976d3b3b68a197bf8e9d29a4ecc670f48a9709` (`B7 Cerrar Beta 7 B7.13`).
- Tag anotado `v7.0-beta` publicado y resolviendo permanentemente a `f9976d3` (cierre funcional inmutable).
- Rama `beta7` conserva su historia y reconciliación documental posterior `97e6fcf1489c3999fbf1c82222ce584862970f5b` (`B7 Reconciliar documentación post-publicación`).
- `main` — rama vigente/canónica del estado actual del proyecto; este merge establece `main` como autoridad al incorporar la evolución completa hasta Beta 7 y la arquitectura documental V1.3 (merge `918cf67` ← `97e6fcf`, preservando ambas historias; producto funcional equivalente a Beta 7 salvo limpiezas whitespace).
- GitHub Release `v7.0-beta` prerelease publicada sin instalador público Beta 7.
- Repositorio **PUBLIC**, default branch `main`.
- Validación del instalador Beta 7: **contrato estático 8/8 APROBADO** (`python prueba_instalador.py` verifica `instalador.iss`/`rutas.py`); **build y artefacto Beta 7 APROBADOS** — portable `dist\VisorVideos\VisorVideos.exe` (inicia, no crash, cierre normal), DB seed `dist\VisorVideos\biblioteca.db` 61440 bytes `PRAGMA integrity_check=ok` vacía (`videos/marcadores/segmentos/derivados=0`, SHA256 `890CB0218DEE8CEBAE7A6DE88EC8E0F507CB4DD067009C926722D06E3B5EE9B3`), Setup `Distribucion/Beta7/VisorVideos_Beta7_Setup.exe` 33755374 bytes SHA256 `14A0D4D062AE44E3B4A9CD244869D866F1C9238952CF293D0A26CC25F084A471` (Inno Setup 6.7.3); **ciclo instalación/desinstalación/reinstalación NO EJECUTADO** por seguridad — preflight encontró instalación existente en `%LOCALAPPDATA%\Programs\VisorVideos` con `VisorVideos.exe`/`biblioteca.db`/`configuracion.json`/`unins000.exe` — detenido para no tocar datos del usuario. No es deuda bloqueante ni trabajo pendiente prioritario.
- Planificación post-Beta 7 **completada**: consolidación de mejoras del propietario, inventario técnico interno, auditorías externas Grok y Claude, diseño técnico B8.0 aprobado; **Beta 8 definida y priorizada** (ver `ROADMAP.md`).
- **Beta 8 definida pero todavía no implementada**; `T09` aún no resuelto. Próximo paso exacto: **B8.1 — Preparación de identidad**.

Para el historial completo ver `HISTORIAL_PROYECTO.md` (121).

## Último baseline aprobado

- Tag `v7.0-beta` sobre `f9976d3` (cierre funcional Beta 7).
- Rama `beta7` `97e6fcf` incluye B7.0–B7.13 completas y la reconciliación post-publicación que separa commit/tag inmutable de HEAD de rama.
- `main` reconciliada mediante este merge: integra `main` previo `918cf67` (estructura V1.3) y `beta7` `97e6fcf` preservando ambas historias; matriz documental definitiva `PROJECT/STATUS/ARCHITECTURE/ENVIRONMENT/RULES/ROADMAP/BACKLOG/HISTORIAL/EMPACADO/METODOLOGIA`.

## Estado funcional (Beta 7)

- Aplicación abre sin crash; catálogo SQLite con metadatos FFprobe, miniaturas/previews FFmpeg, exploración temporal densa, marcadores/segmentos persistentes y clasificación por color.
- Centro de Navegación: árbol Este equipo, expansión diferida, selección, persistencia, escaneo automático y multicarpeta.
- Operaciones de organización: renombrado individual/masivo, mover/copiar/eliminar por lote, crear carpetas, modo Organización/Explorer con doble panel y drag & drop interno prevalidado.
- Exportación: un segmento, lote y unión con trazabilidad de derivados (`videos_derivados`).
- Suites: `prueba_integracion_b612` 14/14, `prueba_reescaneo_preserva_metadatos_b612` 3/3, `prueba_derivados_b611` 15/15, `prueba_version_build` 3/3 (Beta 7 - B7.13) y amplia suite previa en verde. Estado técnico verificado prevalece.

## Trabajo pendiente real

- **B8.1 — Preparación de identidad** — próximo paso inmediato (agregar `ruta_normalizada`, helper central, `UNIQUE(ruta_normalizada)`, `guardar_videos` devuelve `video_id`, reordenar pipeline).
- **Beta 8 definida y priorizada** (B8.1–B8.4), pendiente de implementación; `T09` núcleo técnico de Beta 8 aún no resuelto.
- **Consolidación de mejoras pendientes** y **auditorías externas** ya realizadas como insumo para Beta 8–11 (Grok/Claude).
- Instalador: contrato estático 8/8 y build/artefacto Beta 7 aprobados; ciclo real no ejecutado por seguridad y no bloquea — solo por pedido explícito del propietario.

## Deuda técnica conocida

- Crecimiento y duplicación de infraestructura entre suites de prueba (heredado).
- Estado de "escaneada" por sesión vive en memoria y se pierde al reiniciar.
- Crecimiento acumulativo de miniaturas (nuevas ranuras sin limpieza; requiere autorización).
- Criterio de reutilización por `mtime` sin hash de integridad.
- Coincidencia de miniaturas por prefijo (`startswith`).

## Problemas conocidos

- Tests históricos con datos reales: aislar de `biblioteca.db`/`configuracion.json` (`RULES.md` 7).
- Fallo transitorio no reproducido de `prueba_copiar_rutas_seleccionados` (ya documentado).
- Coexistencia FFmpeg 8.1.1 (efectivo por PATH) / 9.0 en ProjectStorage — ambas funcionan.

## Entorno pendiente relacionado

- No requiere instalar dependencias para consolidación/auditorías/definición Beta 8.
- Instalador Beta 7: build/artefacto aprobado; validación real no ejecutada por seguridad y no bloquea (ver Fase actual).

## Próximos focos

1. **B8.1 — Preparación de identidad** — próximo paso inmediato.
2. **B8.2 — Cache por video_id**.
3. **B8.3 — Cutover de identidad** (habilita homónimos).
4. Posterior: B8.4 regresión/cierre, luego Beta 9–11 según `ROADMAP.md`.
