# EWILL.OS 2.0: guía de instalación

Perfil de [eW1L7](https://github.com/eW1L7). El repositorio especial es
[eW1L7/eW1L7](https://github.com/eW1L7/eW1L7): lo que haya en su `README.md`
se muestra en tu perfil.

## 1. Subirlo a GitHub

Tu repositorio ya tiene la versión anterior. Hay que **reemplazarla**, no solo
añadir archivos encima, para que no queden restos.

### Opción A: con Git (recomendada)

```bash
git clone https://github.com/eW1L7/eW1L7.git
cd eW1L7
git rm -r -q .
```

Descomprime el ZIP **dentro de esa carpeta** (`README.md` debe quedar en la
raíz) y termina:

```bash
git add -A
git commit -m "feat: EWILL.OS 2.0"
git push
```

Si Git rechaza el archivo del workflow, tu token necesita el permiso
`workflow`.

### Opción B: desde el navegador

1. En el repositorio, entra en `assets` → menú `···` → **Delete directory**.
   Haz lo mismo con `scripts`.
2. **Add file → Upload files** y arrastra `README.md`, `README_SETUP.md`,
   `requirements.txt` y las carpetas `assets` y `scripts`.
3. La carpeta `.github` está oculta y la subida por navegador suele omitirla.
   Créala aparte: **Add file → Create new file**, escribe como nombre
   `.github/workflows/update-stats.yml` y pega el contenido de ese archivo.

El paso 3 es obligatorio: sin ese archivo las estadísticas nunca se generan.

## 2. Activar las estadísticas

1. Pestaña **Actions** → **Update stats** → **Run workflow** (el primer push
   puede haberlo lanzado ya).
2. En uno o dos minutos aparecerá un commit con las tarjetas.
3. Después se actualizan una vez al día. No necesitas crear ningún token.

Antes de la primera ejecución las tarjetas dicen `NO DATA TO DISPLAY YET`.

### Qué muestran

| Situación | Lo que verás |
| --- | --- |
| Sin contribuciones | `BUILDING MY FIRST STEPS` |
| Menos de 20 en el último año | Mapa real y `JUST GETTING STARTED`, sin rachas |
| 20 o más | Mapa real y rachas |
| Sin código público fuera del perfil | `NO DATA TO DISPLAY YET` en lenguajes |

- Todo sale de la API oficial de GitHub y solo de la cuenta `eW1L7`.
- Repositorios: públicos, propios y sin forks.
- Los lenguajes excluyen este repositorio de perfil, para que sus scripts no
  aparezcan como experiencia tuya.
- La actividad privada puede no estar incluida.

Los commits automáticos se firman como `EWILL.OS`, sin cuenta asociada: no
añaden colaboradores al repositorio ni inflan tus contribuciones.

Para quitar las estadísticas borra en `README.md` el bloque entre
`STATS:START` y `STATS:END`, y después `assets/stats/`,
`scripts/generate_stats.py` y el workflow.

## 3. Modificar el diseño

Los recursos ya vienen generados. Solo necesitas esto para cambiarlos.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts/generate_animations.py
python scripts/verify_assets.py
```

| Opción | Efecto |
| --- | --- |
| `--only header footer` | Solo esas partes: `header`, `footer`, `status`, `bookshelf`, `inventory`, `bot`, `sheet`, `icon`, `svg` |
| `--speed 1.5` | Más rápido (`0.5` = más lento) |
| `--from-sheet` | Usa tu sprite sheet editado |
| `--out carpeta` | Escribe en otra carpeta |

| Quiero cambiar | Archivo |
| --- | --- |
| Los seis tonos y las tipografías | `scripts/pixel_theme.py` |
| El robot y su W | `scripts/ewill_bot.py` |
| Los libros y sus portadas | `scripts/bookshelf.py` |
| Intereses y artistas | `scripts/inventory.py` |
| Banner, terminal, footer, duración | `scripts/generate_animations.py` |

Si cambias un texto dentro de una imagen, actualiza también su `alt` en
`README.md` (y la lista de libros, si corresponde).

### Editar el robot en un editor de píxeles

`assets/ewill-bot-sprite.png` tiene celdas de 40×40 y una fila por estado:
idle, walk, scan, think, sleep, wave, error, boot. Edítalo y ejecuta
`python scripts/generate_animations.py --from-sheet`.

Ejecutar sin `--from-sheet` vuelve a crear el sprite sheet y **sobrescribe tu
edición**. El icono sale siempre del mapa de píxeles.

## Estructura

```text
README.md              README_SETUP.md        requirements.txt
.gitignore             .gitattributes
.github/workflows/update-stats.yml
scripts/
  generate_animations.py   banner, footer, terminal, robot y encabezados
  ewill_bot.py             la mascota
  bookshelf.py             libros y portadas originales
  inventory.py             inventario de intereses
  gifkit.py                dibujo y exportación GIF
  pixel_theme.py           paleta, tipografías y SVG
  generate_stats.py        estadísticas reales
  verify_assets.py         comprobaciones
assets/
  header-pixels(-mobile).gif    footer-pixels(-mobile).gif
  inventory(-mobile).gif        bookshelf(-mobile).gif
  system-status.gif             ewill-bot-<estado>.gif (8)
  ewill-bot-sprite.png/.json    pixel-icon.png
  section-*.svg                 stats/*.svg
```

## Problemas frecuentes

- **El workflow falla al hacer push:** Settings → Actions → General →
  Workflow permissions → *Read and write permissions*.
- **Dejó de actualizarse:** GitHub desactiva los workflows programados en
  repositorios públicos tras 60 días sin actividad. Reactívalo en Actions.
- **Ves imágenes antiguas:** recarga forzando; GitHub y el navegador usan caché.
- **Los GIF no se mueven:** revisa el ajuste de accesibilidad de tu cuenta
  sobre imágenes animadas.
