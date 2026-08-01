# Guía de prueba y despliegue en Vercel

Este proyecto tiene dos núcleos expuestos por Flask:

- `GET /` sirve la interfaz web del simulador EEA.
- `POST /api/eea` ejecuta el Algoritmo de Euclides Extendido.
- `POST /api/aes` ejecuta el núcleo AES-128 agregado al proyecto.

La configuración de Vercel está en [vercel.json](vercel.json) y redirige toda la app hacia `api/index.py`.

## 1. Requisitos

Antes de empezar necesitas:

- Python 3 instalado.
- `pip` disponible.
- Una cuenta de GitHub.
- Una cuenta de Vercel.
- Git instalado en tu equipo.

## 2. Instalar dependencias en local

Desde la raíz del proyecto:

```bash
pip install -r requirements.txt
```

Si usas un entorno virtual, actívalo antes de instalar.

## 3. Probar la app en local

Arranca el servidor Flask:

```bash
python api/index.py
```

Luego abre en el navegador:

```text
http://127.0.0.1:5000
```

### Probar EEA en local

Desde la interfaz web:

- `r0`: por ejemplo `26`
- `r1`: por ejemplo `11`
- Pulsa `Calcular EEA`

También puedes probar el endpoint con `curl` o con Postman:

```bash
curl -X POST http://127.0.0.1:5000/api/eea ^
  -H "Content-Type: application/json" ^
  -d "{\"r0\":26,\"r1\":11}"
```

### Probar AES en local

Prueba el endpoint AES con un texto y una clave de 16 caracteres:

```bash
curl -X POST http://127.0.0.1:5000/api/aes ^
  -H "Content-Type: application/json" ^
  -d "{\"plaintext\":\"Hello AES\",\"key\":\"0123456789abcdef\"}"
```

La respuesta debe incluir:

- `ciphertext_hex`
- `steps`
- `round_keys`
- `conclusion`

## 4. Probar la interfaz web

Abre la página principal y verifica:

- que cargue el formulario del EEA,
- que los pasos se puedan recorrer uno por uno,
- que la tabla de traza y los resultados aparezcan al calcular.

En esta versión la interfaz principal está orientada al EEA. El AES está disponible por API en `POST /api/aes`.

## 5. Subir el proyecto a GitHub

1. Crea un repositorio en GitHub.
2. Sube este proyecto con `git push`.
3. Verifica que en la raíz del repo estén estos archivos:
   - [vercel.json](vercel.json)
   - [requirements.txt](requirements.txt)
   - [api/index.py](api/index.py)

## 6. Desplegar en Vercel

1. Entra a Vercel.
2. Pulsa `Add New` y luego `Project`.
3. Importa el repositorio de GitHub.
4. Vercel detectará el proyecto como Python/Flask.
5. No hace falta definir variables de entorno para esta versión.
6. Haz clic en `Deploy`.

La regla de rewrites de [vercel.json](vercel.json) hace que Vercel envíe las rutas a `api/index.py`.

## 7. Verificar el despliegue

Cuando termine el deploy, prueba estas URLs:

- `https://tu-proyecto.vercel.app/`
- `https://tu-proyecto.vercel.app/api/eea`
- `https://tu-proyecto.vercel.app/api/aes`

### Verificación rápida del EEA

```bash
curl -X POST https://tu-proyecto.vercel.app/api/eea ^
  -H "Content-Type: application/json" ^
  -d "{\"r0\":26,\"r1\":11}"
```

### Verificación rápida del AES

```bash
curl -X POST https://tu-proyecto.vercel.app/api/aes ^
  -H "Content-Type: application/json" ^
  -d "{\"plaintext\":\"Hello AES\",\"key\":\"0123456789abcdef\"}"
```

## 8. Qué deberías ver

En EEA:

- traza paso a paso,
- MCD,
- identidad de Bézout,
- inverso modular si existe.

En AES:

- traza narrada de las rondas,
- round keys,
- texto cifrado en hexadecimal,
- conclusión final.

## 9. Errores comunes

- Si Vercel devuelve 404, revisa [vercel.json](vercel.json).
- Si Flask no arranca, revisa que `pip install -r requirements.txt` se haya ejecutado bien.
- Si el endpoint AES devuelve 400, la clave debe tener exactamente 16 caracteres/bytes.
- Si el texto cifrado no cambia, prueba con otra clave o con más datos de entrada.

## 10. Resumen corto

Para verlo rápido:

1. Instala dependencias con `pip install -r requirements.txt`.
2. Ejecuta `python api/index.py`.
3. Abre `http://127.0.0.1:5000`.
4. Sube el repo a GitHub.
5. Importa el repo en Vercel.
6. Verifica `/`, `/api/eea` y `/api/aes`.
