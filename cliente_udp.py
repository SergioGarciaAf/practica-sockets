import socket

HOST = "127.0.0.1"
PUERTO = 5001
SEGUNDOS_ESPERA = 3

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cliente:
    cliente.settimeout(SEGUNDOS_ESPERA)
    cliente.sendto(b"Hola UDP", (HOST, PUERTO))
    print("Datagrama enviado")

    try:
        datos, direccion = cliente.recvfrom(1024)
        print("Respuesta de", direccion, ":", datos.decode("utf-8"))
    except socket.timeout:
        print(f"No ha llegado respuesta en {SEGUNDOS_ESPERA} segundos")

print("Cliente UDP cerrado")