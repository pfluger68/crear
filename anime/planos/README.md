# Capítulo 1: planos

207 planos: **201 para generar** (20 en Flow y 181 en WanGP) y 6 que se reutilizan o se hacen en el editor. A esto se suman los 18 del [gancho](../03-CAPITULO-01.md), la apertura y el cierre.

| Archivo | Escena | Duración | Planos | En Flow |
|---|---|---|---|---|
| [A1](cap01-A1.md) | El día que se fue | 2:15 | 23 | 2 |
| [A2](cap01-A2.md) | La panadería | 1:45 | 19 | 1 |
| [A3](cap01-A3.md) | La azotea | 2:15 | 24 | 3 |
| [A4](cap01-A4.md) | Mil oficios | 2:15 | 25 | 1 |
| [A5](cap01-A5.md) | La vela en el pan | 1:30 | 14 | 1 |
| [CORTE](cap01-CORTE.md) | Ilustración de la mitad | 0:10 | 1 | 0 |
| [B1](cap01-B1.md) | Diez minutos | 3:30 | 38 | 2 |
| [B2](cap01-B2.md) | La luz | 1:30 | 12 | 1 |
| [B3](cap01-B3.md) | Los hilos | 2:20 | 21 | 4 |
| [B4](cap01-B4.md) | Otra vez | 2:30 | 25 | 5 |
| [AV](cap01-AV.md) | Adelanto | 0:30 | 5 | 0 |

**Diálogos en español, japonés e inglés:** [cap01-DIALOGOS.md](cap01-DIALOGOS.md)

## Cómo usarlos
1. Generar las hojas de [cap01-PERSONAJES.md](cap01-PERSONAJES.md).
2. Abrir una escena, cargar las **referencias** que indica el plano y copiar su texto.
3. Elegir la duración indicada. Si la herramienta no la ofrece, usar la inmediata superior y recortar.
4. Guardar cada clip con su código, por ejemplo `A3-14.mp4`.

- **FLOW** marca los planos que vale la pena hacer ahí. El resto va en WanGP.
- Los planos con **V.I.** (voz interior) o **V.O.** llevan la boca cerrada: la voz se agrega después.
- Hacer primero la imagen fija y animarla solo cuando guste. Gasta mucho menos.
- Para cambiar un plano, editar `cap01.txt` y ejecutar `python3 generar.py`: se rehacen todos los archivos. Si cambia un diálogo, actualizar `cap01-traducciones.txt` y ejecutar `python3 dialogos.py`.
