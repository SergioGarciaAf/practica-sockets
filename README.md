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

---

## Fase 1. Crear el socket servidor TCP

### Qué hacemos

Creamos un servidor que se queda "escuchando" en la dirección `127.0.0.1` y el puerto `5000`, esperando a que alguien se conecte. Todavía no acepta a nadie, solo escucha. Cuando pulsamos ENTER, se cierra.

Pasos del código:

| Elemento | Qué hace (fácil) |
|---|---|
| `AF_INET` | Usamos direcciones IPv4 (tipo `127.0.0.1`) |
| `SOCK_STREAM` | Usamos TCP (conexión fiable) |
| `bind()` | Le decimos al servidor en qué IP y puerto se tiene que poner |
| `listen()` | El servidor se pone a escuchar, esperando clientes |
| `close()` | Cerramos el servidor y liberamos el puerto |

### Comprobación

Con el servidor en marcha, desde otra terminal:

`ss -ltn | grep 5000` muestra:

    LISTEN 0  128  127.0.0.1:5000  0.0.0.0:*

Significa que hay algo escuchando (`LISTEN`) en `127.0.0.1:5000`.

`lsof -i :5000` muestra:

    COMMAND  PID  USER     ...  NAME
    python3  838  usuario  ...  TCP localhost:5000 (LISTEN)

Significa que el programa que usa el puerto 5000 es `python3`, con el número de proceso (PID) 838.

### Pregunta: ¿Qué aporta `ss` que no aporta el `print` del programa?

El `print` solo es un texto que pone el programa: lo escribe aunque algo haya ido mal. `ss` le pregunta directamente al sistema operativo, así que comprobamos **de verdad** que el puerto 5000 está abierto y escuchando. Además nos dice el estado (`LISTEN`), la IP y el puerto reales, y con `lsof` vemos también qué programa y qué PID lo está usando.

