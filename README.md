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

---

## Fase 2. accept() y primera conexión

### Qué hacemos

Ahora el servidor no solo escucha: con `accept()` se queda esperando a que llegue un cliente. Cuando alguien se conecta, el servidor lo acepta y muestra desde dónde se ha conectado.

El orden completo del servidor es:

    socket() → bind() → listen() → accept()

| Paso | Qué hace (fácil) |
|---|---|
| `socket()` | Crea el "enchufe" para comunicarse |
| `bind()` | Lo pone en una IP y un puerto |
| `listen()` | Se pone a escuchar |
| `accept()` | Espera a un cliente y lo acepta |

`accept()` es **bloqueante**: el programa se queda parado en esa línea hasta que llega un cliente. No está colgado, está esperando lo que le hemos pedido.

### Los tres objetos

| Objeto | Qué es (fácil) |
|---|---|
| `servidor` | El socket que escucha. Sirve para recibir clientes nuevos |
| `conexion` | Un socket nuevo solo para hablar con el cliente que hemos aceptado |
| `direccion` | La IP y el puerto del cliente |

### Comprobación

Terminal 1: arrancamos el servidor y se queda en `Esperando a un cliente...`.

Terminal 2: nos conectamos como cliente con:

    nc 127.0.0.1 5000

En la terminal 1 aparece:

    Cliente conectado: ('127.0.0.1', 43530)

- `127.0.0.1` es la IP del cliente (nuestro propio ordenador).
- `43530` es el **puerto efímero** del cliente: un puerto que el sistema le da al cliente de forma automática y temporal. Cada vez que conectemos saldrá uno distinto.

Después pulsamos ENTER para cerrar el servidor y Ctrl+C para cerrar `nc`.

---

## Fase 3. Cerrar correctamente

### Qué hacemos

Hacemos que el servidor haga todo su recorrido completo y se cierre bien, sin tener que pulsar ENTER:

    crear → escuchar → aceptar cliente → cerrar conexión → cerrar servidor

Hay que cerrar **dos sockets**:

| Socket | Cómo se cierra |
|---|---|
| `conexion` (el del cliente) | Con `conexion.close()` |
| `servidor` (el que escucha) | Solo, al salir del bloque `with` |

### ¿Por qué usar `with`?

`with` cierra el socket automáticamente cuando termina el bloque, aunque haya un error por el camino. Así no se nos olvida cerrarlo y el puerto no se queda ocupado.

### Comprobación

Terminal 1: arrancamos el servidor. Al conectar el cliente sale:

    Cliente conectado: ('127.0.0.1', 36502)
    Conexión con el cliente cerrada
    Servidor cerrado

El programa termina solo.

Terminal 2: nos conectamos con `nc 127.0.0.1 5000` y, cuando el servidor ha terminado, ejecutamos:

    ss -ltn | grep 5000

No sale nada. Eso significa que el puerto 5000 ya **no está en LISTEN**: el servidor lo ha liberado correctamente.

---

## Fase 4. Puerto ocupado y SO_REUSEADDR

### Qué hacemos

Provocamos el error `Address already in use` ("la dirección ya está en uso"), vemos por qué pasa y lo arreglamos con `SO_REUSEADDR`.

Línea que añadimos antes del `bind()`:

    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

Significa: "déjame volver a usar este puerto aunque se acabe de cerrar".

### Prueba 1: sin SO_REUSEADDR

Arrancamos el servidor, conectamos con `nc` y el servidor se cierra. Si lo volvemos a lanzar **enseguida**, sale:

    OSError: [Errno 98] Address already in use

Miramos el puerto con `ss -tan | grep 5000`:

    TIME-WAIT  0  0  127.0.0.1:5000  127.0.0.1:35114

**Por qué pasa:** cuando se cierra una conexión TCP, el sistema operativo deja el puerto un rato (más o menos un minuto) en estado `TIME-WAIT`, por si llegan paquetes atrasados. Mientras está así, no nos deja volver a usar el puerto.

### Prueba 2: con SO_REUSEADDR

Añadimos la línea `setsockopt` y repetimos lo mismo. Ahora el servidor vuelve a arrancar enseguida sin error:

    Servidor escuchando en 127.0.0.1:5000
    Esperando a un cliente...

### Prueba 3: dos servidores a la vez

Con SO_REUSEADDR puesto, dejamos un servidor esperando en la terminal 1 y lanzamos otro en la terminal 2. El segundo **sigue dando error**:

    OSError: [Errno 98] Address already in use

Con `ss -ltnp | grep 5000` y `lsof -i :5000` vemos quién tiene el puerto:

    LISTEN 0 128 127.0.0.1:5000 0.0.0.0:* users:(("python3",pid=1084,fd=3))
    python3 1084 usuario 3u IPv4 ... TCP localhost:5000 (LISTEN)

El puerto lo tiene el primer servidor (`python3` con PID 1084), que está escuchando.

### Conclusión (fácil)

- `SO_REUSEADDR` sirve para poder **reiniciar rápido** el servidor después de cerrarlo (puerto en `TIME-WAIT`).
- `SO_REUSEADDR` **no** sirve para usar un puerto que otro servidor está usando ahora mismo. Dos programas no pueden escuchar en el mismo puerto a la vez.
- Si sale `Address already in use`, con `ss -ltnp` o `lsof -i :5000` vemos qué programa (y qué PID) tiene el puerto ocupado.

---

## Fase 5. Crear nuestro cliente TCP

### Qué hacemos

Hasta ahora usábamos `nc` como cliente. Ahora hacemos nuestro propio cliente en Python (`cliente_tcp.py`), que se conecta al servidor con `connect()`.

| Paso | Qué hace (fácil) |
|---|---|
| `socket()` | Crea el socket del cliente |
| `connect((HOST, PUERTO))` | Llama al servidor que está en `127.0.0.1:5000` |
| `close()` | Cierra el socket del cliente |

El cliente **no** usa `bind()`, `listen()` ni `accept()`: eso es cosa del servidor. El cliente solo llama.

### Prueba 1: servidor encendido

Cliente:

    Conectado

Servidor:

    Cliente conectado: ('127.0.0.1', 38074)

El cliente ha llegado al servidor y el servidor lo ha aceptado.

### Prueba 2: servidor apagado (sin control de errores)

El programa se rompe y sale:

    ConnectionRefusedError: [Errno 111] Connection refused

### Prueba 3: servidor apagado (con try/except)

Metemos el `connect()` dentro de un `try` y, si salta `ConnectionRefusedError`, mostramos un mensaje claro. Ahora sale:

    No hay servidor escuchando

El programa ya no se rompe: controla el error.

### ¿Qué significa ConnectionRefusedError?

Significa "conexión rechazada". El cliente ha llegado a la máquina (`127.0.0.1`), pero en el puerto `5000` **no había nadie escuchando**, así que el sistema operativo rechaza la conexión. Es como llamar a un número que existe pero nadie lo coge porque no hay nadie en casa.

---

## Fase 6. Bytes, encode() y decode()

### Qué hacemos

Por primera vez el cliente **envía un mensaje** y el servidor lo **recibe**.

Los sockets no envían texto, envían **bytes** (números). Por eso:

| Función | Dónde | Qué hace (fácil) |
|---|---|---|
| `encode("utf-8")` | Cliente | Convierte el texto en bytes para poder enviarlo |
| `sendall()` | Cliente | Envía todos los bytes al servidor |
| `recv(1024)` | Servidor | Recibe bytes (hasta 1024 de golpe) |
| `decode("utf-8")` | Servidor | Convierte los bytes otra vez en texto |

UTF-8 es la "tabla" que dice qué bytes corresponden a cada letra. Los dos lados tienen que usar la misma.

### Comprobación

El cliente envía un texto con tildes y ñ:

    Mensaje enviado: Hola servidor, soy Sergio García desde España

El servidor recibe los bytes:

    Bytes recibidos: b'Hola servidor, soy Sergio Garc\xc3\xada desde Espa\xc3\xb1a'

Y después de decodificarlos:

    Texto decodificado: Hola servidor, soy Sergio García desde España

### Qué observamos

- La `b'...'` del principio indica que son **bytes**, no texto.
- Las letras normales se ven igual, pero la `í` sale como `\xc3\xad` y la `ñ` como `\xc3\xb1`. En UTF-8 estas letras especiales ocupan **2 bytes** cada una, y Python las muestra así porque no son letras básicas.
- Al hacer `decode("utf-8")` vuelven a salir bien la `í` y la `ñ`.

---

## Fase 7. Servidor ECO

### Qué hacemos

Ahora la comunicación va **en los dos sentidos**. El cliente envía un mensaje, el servidor lo recibe y se lo devuelve con `ECO: ` delante, como un eco.

El recorrido del mensaje es:

    Cliente sendall() → Servidor recv() → Servidor sendall() → Cliente recv()

| Paso | Quién | Qué hace (fácil) |
|---|---|---|
| 1. `sendall()` | Cliente | Envía el mensaje |
| 2. `recv()` | Servidor | Recibe el mensaje |
| 3. `sendall()` | Servidor | Devuelve el mensaje con `ECO: ` delante |
| 4. `recv()` | Cliente | Recibe la respuesta |

`b"ECO: " + datos` junta dos trozos de bytes: el texto `ECO: ` (ya en bytes por la `b`) y los bytes que llegaron del cliente. No hace falta decodificar para devolverlo.

### Comprobación

Servidor:

    Recibido: Hola servidor, soy Sergio García desde España
    Respuesta enviada

Cliente:

    Mensaje enviado: Hola servidor, soy Sergio García desde España
    Respuesta del servidor: ECO: Hola servidor, soy Sergio García desde España

El cliente recibe lo mismo que envió, con `ECO: ` delante. La comunicación funciona en los dos sentidos.

---

## Fase 8. Varios mensajes y cierre con SALIR

### Qué hacemos

Antes el cliente enviaba un solo mensaje y todo se cerraba. Ahora, con un bucle `while True`, el cliente puede enviar **muchos mensajes sin volver a conectarse**. La conversación termina cuando el cliente escribe `SALIR`.

**Cliente:** pide un mensaje por teclado, lo envía, recibe el eco y lo muestra. Si el mensaje era `SALIR`, sale del bucle y se cierra.

**Servidor:** recibe un mensaje, lo devuelve con `ECO: ` delante y vuelve a esperar. Se para en dos casos:
- Si el mensaje es `SALIR`.
- Si `recv()` devuelve `b""` (vacío).

Si el usuario pulsa ENTER sin escribir nada, el cliente no envía nada y vuelve a pedir otro mensaje.

### Prueba 1: varios mensajes y SALIR

Cliente:

    > Hola
    ECO: Hola
    > que tal
    ECO: que tal
    > SALIR
    ECO: SALIR
    Cliente cerrado

Servidor:

    Recibido: Hola
    Recibido: que tal
    Recibido: SALIR
    El cliente ha pedido SALIR

Se envían varios mensajes en la misma conexión y `SALIR` cierra los dos programas de forma controlada.

### Prueba 2: cerrar el cliente de golpe

Enviamos un mensaje y después cerramos el cliente con Ctrl+C (sale `KeyboardInterrupt`, es normal). En el servidor aparece:

    Recibido: hola
    Cliente desconectado

### ¿Qué significa recv() == b""?

Cuando el otro lado **cierra la conexión**, `recv()` deja de esperar y devuelve `b""` (bytes vacíos). Es la forma que tiene el servidor de saber que el cliente se ha ido. Por eso, si recibe `b""`, el servidor sale del bucle; si no lo comprobáramos, se quedaría en un bucle infinito recibiendo vacío.

---

## Fase 9. Operaciones bloqueantes y timeouts

### Qué hacemos

Algunas funciones de los sockets son **bloqueantes**: el programa se queda parado en esa línea hasta que pasa algo.

| Operación | Qué espera |
|---|---|
| `accept()` | A que se conecte un cliente |
| `recv()` | A que lleguen datos o a que el otro lado cierre |
| `connect()` | A conectarse o a que salga un error |

El problema es que, si un cliente se conecta y no envía nada, el servidor se queda esperando en `recv()` **para siempre**.

Para arreglarlo ponemos un **timeout** (tiempo máximo de espera):

    conexion.settimeout(10)

Si en 10 segundos no llega nada, `recv()` deja de esperar y lanza el error `socket.timeout`. Lo capturamos con `try/except`, mostramos un mensaje y cerramos la conexión.

### Prueba 1: antes del timeout

Conectamos con `nc 127.0.0.1 5000` y no escribimos nada. El servidor se queda en `Cliente conectado` sin hacer nada, esperando sin límite. Solo termina cuando cerramos el `nc` con Ctrl+C:

    Cliente conectado: ('127.0.0.1', 54942)
    Cliente desconectado

### Prueba 2: después del timeout

Hacemos lo mismo, pero con `settimeout(10)`. A los 10 segundos, sin hacer nada nosotros, el servidor muestra:

    Cliente conectado: ('127.0.0.1', 51808)
    Tiempo agotado: el cliente no ha enviado nada en 10 segundos
    Conexión con el cliente cerrada
    Servidor cerrado

### Comparación

| | Sin timeout | Con timeout |
|---|---|---|
| Cliente que no envía nada | El servidor espera para siempre | El servidor espera 10 segundos y lo echa |
| Quién decide cuándo acaba | El cliente | El servidor |

Con el timeout, un cliente que no hace nada ya no puede dejar al servidor bloqueado.

---

## Fase 10. TCP es un flujo de bytes

### Qué hacemos

Comprobamos que en TCP **un `sendall()` no es igual a un `recv()`**.

TCP no envía "mensajes sueltos": envía un **chorro continuo de bytes**, como el agua por una tubería. Si el cliente envía 3 mensajes seguidos, el servidor puede recibirlos todos juntos en un solo `recv()`. Además, `recv(1024)` no recibe "un mensaje": recibe **los bytes que haya disponibles, hasta 1024**.

Para la prueba, el cliente envía 3 mensajes con 3 `sendall()` seguidos, y el servidor espera 2 segundos antes de hacer un único `recv()`.

### Prueba 1: sin delimitador

El cliente envía `HOLA|Sergio`, `MSG|Buenos días` y `SALIR`. El servidor recibe:

    Recibido en un solo recv(): b'HOLA|SergioMSG|Buenos d\xc3\xadasSALIR'
    Mensaje separado: HOLA|SergioMSG|Buenos díasSALIR

Los 3 mensajes llegan **pegados**. El servidor no puede saber dónde termina uno y empieza el siguiente.

### Prueba 2: con `\n` al final de cada mensaje

Ahora el cliente envía `HOLA|Sergio\n`, `MSG|Buenos días\n` y `SALIR\n`. Siguen llegando juntos en un solo `recv()`:

    Recibido en un solo recv(): b'HOLA|Sergio\nMSG|Buenos d\xc3\xadas\nSALIR\n'

Pero ahora el servidor corta el texto por cada `\n` (con `split("\n")`) y los separa bien:

    Mensaje separado: HOLA|Sergio
    Mensaje separado: MSG|Buenos días
    Mensaje separado: SALIR

### Conclusión (fácil)

- TCP garantiza que los bytes llegan **todos y en orden**, pero **no** dice dónde acaba cada mensaje.
- Por eso tenemos que poner nosotros una marca al final de cada mensaje. Aquí usamos `\n` (salto de línea) como **delimitador**: cada vez que el servidor ve un `\n`, sabe que ahí termina un mensaje.

---

## Fase 11. Diseñar un protocolo básico

### Qué hacemos

Inventamos nuestro propio **protocolo**: unas reglas que dicen qué mensajes puede enviar el cliente y qué responde el servidor. Es como acordar un idioma entre los dos.

Reglas del protocolo:

- Cada mensaje termina en `\n` (fase 10).
- Las partes de un mensaje se separan con `|`.
- La primera parte es el **comando**. Da igual si va en mayúsculas o minúsculas.
- El servidor contesta con `OK|...` si todo va bien, o con `ERROR|...` si algo está mal.

| Petición | Respuesta |
|---|---|
| `HOLA|nombre` | `OK|Hola nombre` |
| `HOLA` (sin nombre) | `ERROR|Falta el nombre` |
| `HORA` | `OK|` + la hora actual |
| `SALIR` | `BYE` y se cierra la conexión |
| Cualquier otra cosa | `ERROR|Comando desconocido` |

### Cómo lo hace el servidor

1. Recibe los bytes y los pasa a texto, quitando el `\n` con `.strip()`.
2. Corta el mensaje por `|` con `split("|")`. Por ejemplo, `HOLA|Sergio` queda en `["HOLA", "Sergio"]`.
3. Mira el comando (la primera parte) con `if / elif` y prepara la respuesta.
4. Envía la respuesta con `\n` al final.

El cliente se cierra cuando recibe `BYE`.

### Comprobación

Cliente:

    > HOLA
    ERROR|Falta el nombre
    > HOLA|Sergio
    OK|Hola Sergio
    > HORA
    OK|20:38:50
    > PEPE
    ERROR|Comando desconocido
    > SALIR
    BYE
    Cliente cerrado

En el servidor se ve cada `Petición` con su `Respuesta`, y al final `Servidor cerrado`.

### Idea clave

El socket solo transporta bytes: no sabe qué es un "HOLA" ni una "HORA". Es **nuestro protocolo** el que decide qué significa cada mensaje y qué hay que responder.

---

## Fase 12. Provocar errores y diagnosticarlos

### Qué hacemos

Provocamos errores a propósito con el servidor y el cliente de la fase 11, para aprender a reconocerlos y saber cómo se arreglan. No cambiamos el código.

### Error 1: cliente sin servidor

**Cómo lo provocamos:** ejecutamos el cliente sin tener el servidor encendido.

**Mensaje:**

    No hay servidor escuchando

(Es nuestro mensaje para `ConnectionRefusedError`, que capturamos en la fase 5.)

**Diagnóstico:** `ss -ltn | grep 5000` no muestra nada, así que nadie está escuchando en el puerto 5000.

**Causa:** el cliente llama a un puerto donde no hay ningún servidor.

**Solución:** arrancar primero el servidor y comprobar que la IP y el puerto del cliente son los mismos que los del servidor.

### Error 2: segundo servidor en el mismo puerto

**Cómo lo provocamos:** con un servidor ya encendido, lanzamos otro en la otra terminal.

**Mensaje:**

    OSError: [Errno 98] Address already in use

**Diagnóstico:** `ss -ltnp | grep 5000` muestra quién tiene el puerto:

    LISTEN 0 128 127.0.0.1:5000 0.0.0.0:* users:(("python3",pid=1010,fd=3))

**Causa:** el puerto 5000 ya lo está usando el primer servidor (PID 1010). Dos programas no pueden escuchar en el mismo puerto, ni siquiera con `SO_REUSEADDR`.

**Solución:** cerrar el primer servidor (o usar otro puerto). Con el PID que nos da `ss` o `lsof` sabemos qué programa hay que cerrar.

### Error 3: el servidor se cierra de golpe

**Cómo lo provocamos:** cliente y servidor

---

## Fase 13. Primera toma de contacto con UDP

### Qué hacemos

Hacemos un servidor y un cliente con **UDP** (`servidor_udp.py` y `cliente_udp.py`) en el puerto `5001`, para compararlos con TCP.

En UDP **no hay conexión**. El cliente no "llama" al servidor: simplemente le manda un paquete suelto (un **datagrama**), como quien mete una carta en el buzón.

- No hay `listen()`, `accept()` ni `connect()`.
- El servidor solo hace `bind()` y espera datagramas con `recvfrom()`.
- `recvfrom()` devuelve los datos **y la dirección de quién los envió**, para poder contestarle con `sendto()`.
- El cliente envía con `sendto()` diciendo cada vez a qué IP y puerto va.

En el cliente ponemos un timeout de 3 segundos para que no se quede esperando para siempre si no llega respuesta.

### Prueba 1: cliente y servidor UDP

Con el servidor encendido, `ss -lun | grep 5001` muestra:

    UNCONN 0 0 127.0.0.1:5001 0.0.0.0:*

Sale `UNCONN` ("sin conexión") en lugar de `LISTEN`, porque UDP no escucha conexiones, solo recibe datagramas.

Servidor:

    Recibido de ('127.0.0.1', 46661) : Hola UDP
    Respuesta enviada

Cliente:

    Datagrama enviado
    Respuesta de ('127.0.0.1', 5001) : OK UDP

### Prueba 2: cliente UDP sin servidor

    Datagrama enviado
    No ha llegado respuesta en 3 segundos

En TCP, sin servidor, salía `ConnectionRefusedError` al momento. En UDP **no sale ningún error**: el cliente envía el datagrama sin saber si alguien lo recibe, y solo se da cuenta porque no le llega respuesta.

### Comparación TCP / UDP

| TCP | UDP |
|---|---|
| `SOCK_STREAM` | `SOCK_DGRAM` |
| Usa `connect()` / `accept()` | Usa `sendto()` / `recvfrom()` |
| Hay conexión antes de hablar | No hay conexión |
| Flujo continuo de bytes | Paquetes sueltos (datagramas) |
| Fiable y ordenado | No garantiza que llegue ni el orden |
| Sin servidor: `ConnectionRefusedError` | Sin servidor: no avisa, solo no hay respuesta |
| En `ss` sale `LISTEN` | En `ss` sale `UNCONN` |

---

## Fase 14. Batería de comprobaciones

| Comprobación | Hecho | Dónde |
|---|---|---|
| El servidor aparece como LISTEN en `ss` antes de aceptar clientes | OK | Fase 1 |
| Identificar el PID del servidor con `lsof -i :5000` | OK | Fase 1 (PID 838) |
| `nc` conecta y `accept()` devuelve una dirección | OK | Fase 2 |
| Explicar por qué `servidor` y `conexion` son sockets distintos | OK | Fase 2 (explicado abajo) |
| Al cerrar el programa el puerto deja de aparecer en LISTEN | OK | Fase 3 |
| Provocar y explicar `Address already in use` | OK | Fases 4 y 12 |
| El cliente Python conecta cuando el servidor está activo | OK | Fase 5 |
| El cliente controla `ConnectionRefusedError` sin servidor | OK | Fase 5 |
| Cliente y servidor intercambian bytes y texto en UTF-8 | OK | Fase 6 |
| El servidor ECO devuelve los mensajes | OK | Fase 7 |
| Varios mensajes sin reconectar | OK | Fase 8 |
| SALIR cierra la conversación de forma controlada | OK | Fases 8 y 11 |
| Entender qué significa `recv() == b""` | OK | Fase 8 (explicado abajo) |
| Probar un timeout | OK | Fase 9 |
| Explicar por qué TCP necesita un protocolo de aplicación | OK | Fases 10 y 11 (explicado abajo) |
| Ejecutar un ejemplo UDP y compararlo con TCP | OK | Fase 13 |

### ¿Por qué `servidor` y `conexion` son sockets distintos?

- `servidor` es como la **recepción** de un edificio: está siempre en la puerta esperando a que llegue gente nueva.
- `conexion` es como una **sala privada** para hablar con un cliente concreto.

Cuando `accept()` acepta a un cliente, crea un socket nuevo (`conexion`) solo para él. Así el socket `servidor` queda libre para seguir recibiendo a otros clientes. Cada cliente tiene su propia `conexion`.

### ¿Qué significa `recv() == b""`?

Que el otro lado **ha cerrado la conexión**. `recv()` deja de esperar y devuelve vacío. Es la señal para salir del bucle y cerrar nosotros también.

### ¿Por qué TCP necesita un protocolo de aplicación?

Porque TCP solo transporta un chorro de bytes: no sabe dónde acaba un mensaje (pueden llegar varios pegados, fase 10) ni qué significa cada uno. Por eso nosotros tenemos que poner unas reglas:

- **Dónde acaba cada mensaje:** con `\n`.
- **Qué significa cada mensaje:** comandos como `HOLA|nombre`, `HORA` o `SALIR`, y respuestas `OK|...`, `ERROR|...` o `BYE` (fase 11).

Sin protocolo, cliente y servidor se envían bytes pero no se entienden.

---

## Fase 15. Mini-reto final: descubre la necesidad de concurrencia

### Qué hacemos

Cambiamos el servidor para que no se cierre después de un cliente: ahora tiene un bucle que vuelve a `accept()` para atender al siguiente. La conversación con cada cliente está en la función `atender_cliente()`.

Después conectamos dos clientes a la vez (A y B) para ver qué pasa.

### Qué ocurre

1. El cliente A se conecta y envía `HOLA|A` → recibe `OK|Hola A` al momento.
2. A se queda conectado sin hacer nada.
3. El cliente B se conecta (pone `Conectado`) y envía `HOLA|B`... y **no recibe respuesta**. Se queda esperando.
4. El servidor no muestra nada de B: sigue ocupado con A.
5. Cuando a A se le acaba el tiempo (timeout de 60 segundos), el servidor lo echa, vuelve a `accept()` y **solo entonces** atiende a B, que recibe por fin `OK|Hola B`.

Registro del servidor (se ve que uno va **detrás** del otro):

    Cliente conectado: ('127.0.0.1', 51316)     ← A
    Petición de ('127.0.0.1', 51316) : HOLA|A
    Tiempo agotado con ('127.0.0.1', 51316)
    Conexión cerrada con: ('127.0.0.1', 51316)
    Esperando a un cliente...
    Cliente conectado: ('127.0.0.1', 50252)     ← B (solo cuando A se ha ido)
    Petición de ('127.0.0.1', 50252) : HOLA|B

### ¿Por qué el servidor secuencial no atiende a los dos?

Porque el servidor solo hace **una cosa a la vez**. Mientras está dentro de `atender_cliente()` con A, está atascado en el `recv()` de A esperando sus mensajes, y no vuelve a `accept()` hasta que A se va.

¿Y por qué B pone `Conectado` si nadie lo ha atendido? Porque el sistema operativo deja a B **en la cola** de espera de `listen()`: la conexión TCP se hace, pero el programa todavía no ha hecho `accept()` para B. Su mensaje se queda guardado hasta que el servidor llega a él.

Es como una tienda con un solo dependiente: si un cliente se queda hablando en el mostrador, los demás esperan en la cola aunque ya estén dentro de la tienda.

### Propuesta de arquitectura (sin implementar)

Separar el trabajo en dos:

- **Hilo principal:** solo hace `accept()` en bucle. Cuando llega un cliente, no lo atiende él: se lo pasa a otro y vuelve **enseguida** a `accept()`.
- **Un hilo por cliente:** cada cliente se atiende en su propio hilo (`threading.Thread`) que ejecuta `atender_cliente(conexion, direccion)`.

Así, aunque A se quede parado, su hilo espera solo, y el hilo principal sigue libre para aceptar a B, C...

    Hilo principal:  accept() → crear hilo para A → accept() → crear hilo para B → accept() ...
    Hilo de A:       atender_cliente(A)
    Hilo de B:       atender_cliente(B)

Para no crear hilos sin límite si se conectan muchos clientes, se podría usar un **pool de hilos** (`ThreadPoolExecutor`) con un número máximo de trabajadores. Y si los hilos comparten algo (por ejemplo, un contador de clientes), habría que protegerlo con un `Lock`.

---

## Fase 16. Resumen final

### Ciclo de vida del socket

**Servidor TCP:**

    socket() → bind() → listen() → accept() → recv()/sendall() → close()

**Cliente TCP:**

    socket() → connect() → sendall()/recv() → close()

- `socket()` crea el socket.
- `bind()` lo pone en una IP y un puerto (solo el servidor).
- `listen()` lo pone a escuchar (solo el servidor).
- `accept()` espera a un cliente y crea un socket para él (solo el servidor).
- `connect()` llama al servidor (solo el cliente).
- `sendall()` / `recv()` envían y reciben bytes.
- `close()` cierra el socket y libera el puerto. Con `with` se cierra solo.

### Socket servidor y socket de conexión

- **`servidor`**: el que escucha. Solo sirve para recibir clientes nuevos. Es la "recepción".
- **`conexion`**: el que crea `accept()` para hablar con un cliente concreto. Es la "sala privada".

Cada cliente tiene su propia `conexion`, y `servidor` queda libre para aceptar a otros.

### Comprobaciones con ss / lsof / nc

| Herramienta | Para qué la usamos |
|---|---|
| `ss -ltn \| grep 5000` | Ver si el puerto 5000 está en `LISTEN` |
| `ss -ltnp \| grep 5000` | Lo mismo y además qué programa (PID) lo usa |
| `ss -tan \| grep 5000` | Ver conexiones en `TIME-WAIT` |
| `ss -lun \| grep 5001` | Ver el puerto UDP (`UNCONN`) |
| `lsof -i :5000` | Ver qué programa y PID tiene el puerto |
| `nc 127.0.0.1 5000` | Conectarnos como cliente sin programar nada |

Estas herramientas preguntan al sistema operativo, así que nos dicen lo que pasa **de verdad**, no lo que dice el `print` del programa.

### Errores provocados y diagnóstico

| Error | Causa | Cómo lo vemos | Solución |
|---|---|---|---|
| `ConnectionRefusedError` | No hay servidor en ese puerto | `ss` no muestra nada | Arrancar el servidor, revisar IP y puerto |
| `Address already in use` | El puerto lo usa otro programa o está en `TIME-WAIT` | `ss -ltnp`, `lsof`, `ss -tan` | Cerrar el otro programa / `SO_REUSEADDR` |
| `recv()` se queda esperando | El cliente no envía nada | El servidor no avanza | `settimeout()` |
| `recv()` devuelve `b""` | El otro lado ha cerrado | Mensaje "Cliente desconectado" | Salir del bucle y cerrar |
| Broken pipe / reset | Se escribe en una conexión cerrada | Error al enviar | Comprobar si la conexión sigue viva |

### TCP como flujo de bytes

TCP envía un chorro continuo de bytes, no mensajes sueltos. Varios `sendall()` pueden llegar juntos en un solo `recv()`. Por eso hay que marcar el final de cada mensaje: nosotros usamos `\n`.

### Protocolo básico

Nuestras reglas para que cliente y servidor se entiendan:

| Petición | Respuesta |
|---|---|
| `HOLA|nombre` | `OK|Hola nombre` |
| `HORA` | `OK|hh:mm:ss` |
| `SALIR` | `BYE` |
| Otra cosa | `ERROR|...` |

Cada mensaje termina en `\n` y las partes se separan con `|`. El socket solo lleva bytes; el protocolo decide qué significan.

### Comparación TCP / UDP

| TCP | UDP |
|---|---|
| Con conexión (`connect()` / `accept()`) | Sin conexión (`sendto()` / `recvfrom()`) |
| Flujo de bytes | Datagramas sueltos |
| Fiable y ordenado | Puede perderse o desordenarse |
| Sin servidor: `ConnectionRefusedError` | Sin servidor: no avisa, solo no hay respuesta |
| `LISTEN` en `ss` | `UNCONN` en `ss` |

### Conclusión del mini-reto

Nuestro servidor es **secuencial**: atiende a un cliente detrás de otro. Si el cliente A se queda conectado sin hacer nada, el cliente B tiene que esperar a que A se vaya, aunque ya esté conectado en la cola.

La solución es la **concurrencia**: que el hilo principal solo haga `accept()` y cada cliente se atienda en su propio hilo (o con un pool de hilos). Eso es lo que haremos en la siguiente práctica, el chat multiusuario.

### Historial de Git

Comando:

    git log --oneline --graph --all

Resultado:

    * 1088c75 (HEAD -> main, origin/main, origin/fase-15, origin/HEAD, fase-15) fase-15
    * dac27c8 (origin/fase-14, fase-14) fase-14
    * 05e09ac (origin/fase-13, fase-13) fase-13
    * 9b3f558 (origin/fase-12, fase-12) fase-12
    * 0006afc (origin/fase-11, fase-11) fase-11
    * b59532c (origin/fase-10, fase-10) fase-10
    * dbbe9dc (origin/fase-9, fase-9) fase-9
    * 8fdf14a (origin/fase-8, fase-8) fase-8
    * 3182508 (origin/fase-7, fase-7) fase-7
    * 14a6a3d (origin/fase-6, fase-6) fase-6
    * 5351492 (origin/fase-5, fase-5) fase-5
    * a0ca183 (origin/fase-4, fase-4) fase-4
    * 8074cbf (origin/fase-3, fase-3) fase-3
    * acdd3c3 (origin/fase-2, fase-2) fase-2
    * 7ddc31c (origin/fase-1, fase-1) fase-1
    * 2276623 fase 0 readme
    * d4273ee fase 0
    * 077e33d Initial commit

Qué se ve (fácil):

- Cada línea es un **commit**: una foto del proyecto guardada en ese momento. El código raro del principio (`1088c75`...) es su identificador.
- Hay una **rama por fase** (`fase-1`, `fase-2`... `fase-15`), así se puede volver al código de cualquier fase.
- `origin/...` significa que esa rama también está subida a GitHub.
- `HEAD -> main` indica dónde estamos ahora: en la rama `main`, que tiene la última versión (fase 15).
- El historial es una línea recta: cada fase se construye encima de la anterior.