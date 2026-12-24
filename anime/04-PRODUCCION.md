# Plan de producción

Datos de Flow y WanGP consultados el 21/12/2026. Cambian seguido.

## El tamaño real del proyecto
- 12 × 25 min = **300 minutos**.
- Apertura y cierre se hacen una vez y se reutilizan. Quedan unos **21:30 de imagen nueva por capítulo**.
- **Medido en el capítulo 1:** 219 planos para generar (18 del gancho y 201 del resto). Están en [planos/](planos/README.md).
- Con ese promedio, la serie son unos **2.600 planos**. Con 2 o 3 intentos por plano, entre 5.000 y 8.000 generaciones.

Es posible, pero se hace **por etapas**. No conviene empezar los 12 a la vez.

## Quién hace qué
| Tarea | Herramienta |
|---|---|
| Diseño de personajes y fondos | **Flow** con Nano Banana 3 (hasta 14 imágenes de referencia) |
| Planos estrella | **Flow** con Omni Flash |
| La gran mayoría de los planos | **WanGP** con MiniMax H3 *Ref2VA* (usa tus imágenes como referencia y genera sonido) |
| Voces | **WanGP**, un modelo de voz a elegir en la prueba |
| Canciones | **WanGP** con ACE Music V1 Flash |
| Armado | **Showrunner**, dentro de WanGP, y un editor (DaVinci Resolve) para el capítulo final |
| Guion, planos, textos y traducciones | **Claude** |

### Por qué no todo en Flow
Un clip de 8 s con Omni Flash cuesta 25 créditos y el plan Pro suma 1.000 por mes: **40 clips, unos 5 minutos sin repetir ninguno**. Por eso Flow queda para el diseño y los momentos clave. El costo vigente aparece en la configuración, junto al cuadro de texto.

### Tu placa: RTX 3050
**PC:** de escritorio, Ryzen 5 5500, 32 GB de RAM, RTX 3050 (memoria de video sin confirmar: 6 u 8 GB).

Alcanza para generar, pero es una placa lenta. Con 32 GB de RAM conviene cerrar todo lo demás mientras genera, y dejar que Windows administre el archivo de paginación en un SSD con espacio libre.

| Opción en WanGP | Valor para empezar |
|---|---|
| Modelo de video | **H3 HyperFlow Flash Ref2VA (14B)**: acepta referencias, genera sonido y necesita menos RAM que el H3 completo |
| Pasos | 6 |
| Tamaño del borrador | 480p, 5 segundos |
| *Smart Inputs Chunker* | **Auto**. Con el modo *Extreme*, WanGP informa 5,9 GB para 15 s a 1080p, un 10 a 30% más lento |
| Perfil de memoria | Probar el **Profile 0** (experimental, pensado para PC con poca RAM) |

- Final a 720p o menos y agrandar después con las herramientas de WanGP. No generar directo a 1080p.
- Cerrar el navegador y los juegos libera memoria de video.
- Dejar la cola trabajando de noche.
- El agente de Showrunner (Deepy) puede ser pesado para esta placa. Los planos también se pueden cargar y generar a mano, sin él.
- Si el piloto da demasiadas horas por capítulo, alquilar una GPU en la nube **solo para las versiones finales**, y hacer los borradores en casa.
- Instalar solo desde https://github.com/deepbeepmeep/WanGP o https://wangp.ai (hay sitios que copian el nombre).

**Cálculo:** unos 200 planos en WanGP × 2 intentos = 400 generaciones por capítulo. Cada minuto que tarde un clip suma unas **7 horas** por capítulo. A 10 minutos por clip serían unas 67 horas de placa.

## Prueba piloto: los primeros 90 segundos
1. **En Flow**, generar la hoja de Leo: frente, perfil, espalda y 4 expresiones, con los bloques ESTILO + LEO. Elegir **una** y guardarla como `leo_ref`.
2. Usando `leo_ref` como referencia, generar el fondo del sótano, el pasillo y Leo niño a los 5 y a los 8.
3. **En WanGP → Showrunner**, crear un *Short film*. Cargar las imágenes en *Cast* y *References*, dejar *Voices* en **Recorded first** y duración 90 s.
4. Pegar en el *Brief* los 18 planos y los diálogos en japonés de `03-CAPITULO-01.md`.
5. *Plan with the showrunner* → revisar → *Shoot* en Draft → aprobar → Final.
6. Anotar **minutos por plano, intentos por plano y qué salió mal**. Con eso calculamos el tiempo real de un capítulo.

**Pasa la prueba si:** Leo se reconoce en todos los planos, el estilo no cambia y la escena emociona sin explicarla.

Showrunner admite hasta 10 minutos por producción: cada capítulo se hace en bloques (gancho, partes A y B) y se une en el editor.

Algunos servicios bloquean imágenes con niños. Si Flow rechaza al Leo niño o a Ren, esos planos se hacen en WanGP.

## Los tres idiomas
**El video se genera una sola vez**; cambian las voces y los textos.
1. Voces en japonés, con el movimiento de boca hecho sobre esa pista.
2. Doblaje al inglés y al español latino, ajustando cada frase a la duración original.
3. Música y efectos en pistas separadas de las voces, así se cambia solo el diálogo.
4. Un archivo con tres audios y tres subtítulos, o tres versiones según la plataforma.

- Elegir **una voz por personaje** y usar siempre la misma muestra. Solo voces propias, creadas o con permiso; nunca clonar a un actor de doblaje.
- Probar las mismas tres frases en cada idioma antes de elegir el modelo: el acento latino es lo que más suele fallar.
- La versión final en japonés e inglés debe revisarla un hablante nativo.

## Para que parezca anime y rinda más
- Planos fijos con pocos elementos en movimiento: pelo, lluvia, ojos.
- Reutilizar fondos y la transformación de cada Obra Maestra.
- Guardar la animación compleja para 3 o 4 momentos por capítulo.
- Conversaciones resueltas con primeros planos, manos, paisajes y silencios.

## Lo aprendido en las pruebas
- **A1-15 en Flow, primer intento:** 2,8 segundos muy buenos y después un fundido a otra composición, con los personajes cambiados de lado y otra ropa. Pedía demasiado: acercar la cámara a las caras y que Leo, de espaldas, girara a mirar el bolso.
- **Regla:** una sola acción pequeña por clip. Si hace falta otra, es otro plano.
- Usar la misma imagen como **fotograma inicial y final** cuando nada debe cambiar.
- El acercamiento de cámara se hace en la edición sobre la imagen fija: no gasta créditos y nunca deforma a nadie.
- Revisar la resolución antes de generar o descargar: ese clip llegó en 640 × 360.

## Etapas
| Etapa | Resultado |
|---|---|
| 1. Historia | Biblia y 12 capítulos aprobados |
| 2. Piloto | 90 segundos terminados en 3 idiomas |
| 3. Música | Apertura y cierre |
| 4. Capítulo 1 | 25 minutos |
| 5. Serie | Capítulos 2 a 12, con tiempos ya medidos |

## Antes de publicar
- Revisar la licencia de **cada modelo** si va a generar dinero. Que WanGP sea gratis no significa que todos sus modelos permitan uso comercial.
- Revisar si la plataforma exige avisar que el contenido fue hecho con IA.
- No pedir "al estilo de" un estudio, autor o serie: el diseño tiene que ser propio.

## Fuentes
- [Flow: créditos](https://support.google.com/flow/answer/16526234?hl=en)
- [Flow: modelos y funciones](https://support.google.com/flow/answer/16352836?hl=en)
- [WanGP](https://github.com/deepbeepmeep/WanGP) y su guía `docs/SHOWRUNNER.md`
