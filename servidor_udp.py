import socket

HOST = "127.0.0.1"
PUERTO = 5001

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as servidor:
    servidor.bind((HOST, PUERTO))
    print(f"Servidor UDP en {HOST}:{PUERTO}")
    print("Esperando un datagrama...")

    datos, direccion = servidor.recvfrom(1024)
    print("Recibido de", direccion, ":", datos.decode("utf-8"))

    servidor.sendto(b"OK UDP", direccion)
    print("Respuesta enviada")

print("Servidor UDP cerrado")