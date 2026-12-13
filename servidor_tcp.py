import socket
from datetime import datetime

HOST = "127.0.0.1"
PUERTO = 5000
SEGUNDOS_ESPERA = 60


def atender_cliente(conexion, direccion):
    print("Atendiendo a:", direccion)
    conexion.settimeout(SEGUNDOS_ESPERA)

    while True:
        try:
            datos = conexion.recv(1024)
        except socket.timeout:
            print("Tiempo agotado con", direccion)
            break
        if datos == b"":
            print("Cliente desconectado:", direccion)
            break

        mensaje = datos.decode("utf-8").strip()
        print("Petición de", direccion, ":", mensaje)

        partes = mensaje.split("|")
        comando = partes[0].upper()

        if comando == "HOLA" and len(partes) >= 2:
            respuesta = "OK|Hola " + partes[1]
        elif comando == "HOLA":
            respuesta = "ERROR|Falta el nombre"
        elif comando == "HORA":
            hora_actual = datetime.now().strftime("%H:%M:%S")
            respuesta = "OK|" + hora_actual
        elif comando == "SALIR":
            respuesta = "BYE"
        else:
            respuesta = "ERROR|Comando desconocido"

        conexion.sendall((respuesta + "\n").encode("utf-8"))

        if comando == "SALIR":
            break

    conexion.close()
    print("Conexión cerrada con:", direccion)


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PUERTO))
    servidor.listen()
    print(f"Servidor escuchando en {HOST}:{PUERTO}")

    while True:
        print("Esperando a un cliente...")
        conexion, direccion = servidor.accept()
        print("Cliente conectado:", direccion)
        atender_cliente(conexion, direccion)