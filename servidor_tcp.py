import socket

HOST = "127.0.0.1"
PUERTO = 5000

servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind((HOST, PUERTO))
servidor.listen()

print(f"Servidor escuchando en {HOST}:{PUERTO}")
print("Esperando a un cliente...")

conexion, direccion = servidor.accept()
print("Cliente conectado:", direccion)

input("Pulsa ENTER para cerrar...")
servidor.close()