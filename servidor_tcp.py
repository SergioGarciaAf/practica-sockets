import socket

HOST = "127.0.0.1"
PUERTO = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.bind((HOST, PUERTO))
    servidor.listen()
    print(f"Servidor escuchando en {HOST}:{PUERTO}")
    print("Esperando a un cliente...")

    conexion, direccion = servidor.accept()
    print("Cliente conectado:", direccion)

    conexion.close()
    print("Conexión con el cliente cerrada")

print("Servidor cerrado")