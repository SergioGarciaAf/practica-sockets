# Práctica guiada UT03 · Primeros pasos con sockets

**Alumno:** Sergio García Afonso
**Curso:** 2º DAM · Programación de Servicios y Procesos

---

## Fase 0. Antes de empezar

### Qué hacemos

Preparamos todo lo necesario antes de programar:

- Creamos el repositorio `practica-sockets` con GitHub Desktop en `C:\practicas`.
- Creamos los archivos vacíos que iremos rellenando en cada fase.
- Comprobamos desde Ubuntu (WSL) que tenemos las herramientas que vamos a usar.

Estructura del proyecto:

    practica-sockets/
    ├── servidor_tcp.py
    ├── cliente_tcp.py
    ├── servidor_udp.py
    ├── cliente_udp.py
    └── README.md

### Herramientas

| Herramienta | Para qué sirve |
|---|---|
| `ss` | Ver qué puertos están abiertos y escuchando |
| `lsof` | Ver qué programa está usando un puerto |
| `nc` | Conectarse a un servidor desde la terminal, como si fuera un cliente |
| `git` | Guardar el historial de cambios del proyecto |

Trabajamos siempre con la IP `127.0.0.1`, que significa "mi propio ordenador". Usamos dos terminales: una para el servidor y otra para el cliente.

### Comprobación

Desde Ubuntu entramos en la carpeta del proyecto, vemos los 5 archivos con `ls` y con `which ss lsof nc git` sale la ruta de las 4 herramientas, así que están todas instaladas.