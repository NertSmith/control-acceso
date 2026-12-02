# Scraping de partidos del día (Flashscore ES)

Script: `flashscore_scraper_hoy.py`

## 1) Instalar dependencias

```bash
pip install playwright
playwright install chromium
```

## 2) Ejecutar (listo para usar)

```bash
python flashscore_scraper_hoy.py
```

## 3) ¿Dónde veo el resultado extraído?

Por defecto se guarda aquí:

- `resultados/partidos_hoy_YYYYMMDD.json`

Ejemplo real de ruta:

- `resultados/partidos_hoy_20260326.json`

## 4) Opciones útiles

### Elegir deporte

```bash
python flashscore_scraper_hoy.py --sport futbol
python flashscore_scraper_hoy.py --sport baloncesto
```

### Guardar en CSV

```bash
python flashscore_scraper_hoy.py --format csv
```

### Definir ruta manual

```bash
python flashscore_scraper_hoy.py --output resultados/mis_partidos.json
```

## 5) Campos que extrae

- deporte
- torneo
- hora
- local
- visitante
- marcador_local
- marcador_visitante
- estado

## Nota

Flashscore usa contenido dinámico y puede cambiar selectores de la web. Si deja de funcionar, hay que ajustar selectores del script.
