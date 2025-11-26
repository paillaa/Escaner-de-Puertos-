#Creado por Diego Paillalef 🐱
import socket
import threading
import argparse
import sys
from datetime import datetime

# Contador global para limitar la cantidad de hilos simultáneos y evitar saturación.
MAX_THREADS = 200
# El bloqueo (lock) asegura que la salida (print) no se mezcle cuando muchos hilos escriben a la vez.
print_lock = threading.Lock() 

def scan_port(target_ip, port, timeout):
    """
    Función que escanea un solo puerto y, si está abierto,
    intenta realizar Banner Grabbing.
    """
    banner = "N/A" # Valor predeterminado

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        
        # 1. Chequeo de Conexión
        result = sock.connect_ex((target_ip, port))
        
        if result == 0:
            # 2. Banner Grabbing (Intento de Captura de Banner)
            try:
                # 2.1: Intenta recibir el banner inmediatamente (común en SSH, FTP, SMTP)
                banner_raw = sock.recv(1024)
                
                # Si no se recibió nada, intenta enviar un caracter (común en HTTP, Telnet)
                if not banner_raw:
                    sock.send(b'GET / HTTP/1.1\r\nHost: ' + target_ip.encode() + b'\r\n\r\n')
                    banner_raw = sock.recv(1024)

                # 2.2: Limpieza y decodificación
                if banner_raw:
                    banner = banner_raw.decode(errors='ignore').strip().split('\n')[0]
                
                    # Trunca si es muy largo
                    if len(banner) > 80:
                        banner = banner[:80] + "..." 
                    elif len(banner) == 0:
                        banner = "Banner vacío o no legible"
                
            except Exception as e:
                # Si falla, simplemente el banner permanece como "N/A"
                pass 
            
            # 3. Impresión del Resultado con el Banner
            with print_lock:
                print(f"✅ Puerto {port}: Abierto")
                # Solo imprime el banner si se obtuvo algo útil
                if banner != "N/A" and "Banner vacío" not in banner:
                    print(f"   -> Servicio: {banner}")
        
        sock.close()
        
    except socket.gaierror:
        # Error al resolver la IP
        with print_lock:
            print(f"❌ Error: No se pudo resolver la IP del host '{target_ip}'.")
            sys.exit()
    except Exception as e:
        # Manejo de cualquier otra excepción
        pass

def main():
    """
    Función principal que maneja los argumentos de línea de comandos y el multihilo.
    """
    # 1. Configuración de Argumentos (argparse)
    parser = argparse.ArgumentParser(
        description="PyScanner: Escáner de Puertos TCP Rápido y Multihilo.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    
    parser.add_argument('-t', '--target', required=True, 
                        help='El host objetivo (ej: 192.168.1.1 o google.com)')
    parser.add_argument('-p', '--ports', required=True, 
                        help='Rango de puertos a escanear (ej: 1-1000) o un solo puerto (ej: 80)')
    parser.add_argument('-w', '--timeout', type=float, default=1.0, 
                        help='Tiempo de espera en segundos antes de asumir que el puerto está cerrado (por defecto: 1.0)')

    args = parser.parse_args()
    
    # 2. Obtención y Validación del Objetivo
    target_host = args.target
    timeout = args.timeout
    
    try:
        # Intenta traducir el nombre de host a una IP (necesario para el socket)
        target_ip = socket.gethostbyname(target_host)
    except socket.gaierror:
        print(f"❌ Error: El nombre de host '{target_host}' no pudo ser resuelto.")
        return

    # 3. Obtención y Validación del Rango de Puertos
    port_range_str = args.ports
    ports_to_scan = []
    
    if '-' in port_range_str:
        # Maneja el formato de rango (ej: 1-1024)
        try:
            start_port, end_port = map(int, port_range_str.split('-'))
            ports_to_scan = range(start_port, end_port + 1)
        except ValueError:
            print("❌ Error: Formato de rango de puertos inválido. Use N-M (ej: 1-1000).")
            return
            
    elif ',' in port_range_str:
        # ===> ¡NUEVO! Maneja la lista de puertos separados por comas (ej: 22,80,443)
        try:
            for port in port_range_str.split(','):
                ports_to_scan.append(int(port.strip())) # .strip() elimina espacios extra
        except ValueError:
            print("❌ Error: Formato de lista de puertos (separados por comas) inválido.")
            return

    else:
        # Maneja un solo puerto
        try:
            ports_to_scan = [int(port_range_str)]
        except ValueError:
            print("❌ Error: Puerto individual inválido.")
            return

    # 4. Comienza el Escaneo Multihilo
    
    start_time = datetime.now()
    print("-" * 50)
    print(f"Escaneando objetivo: {target_host} ({target_ip})")
    print(f"Rango de puertos: {args.ports}")
    print(f"Timeout por puerto: {timeout}s")
    print("-" * 50)
    
    threads = []
    
    for port in ports_to_scan:
        # Limita la cantidad de hilos activos para no sobrecargar el sistema
        while threading.active_count() > MAX_THREADS:
            pass # Espera si hay demasiados hilos activos
        
        # Crea e inicia un nuevo hilo para escanear el puerto
        thread = threading.Thread(target=scan_port, args=(target_ip, port, timeout))
        threads.append(thread)
        thread.start()

    # Espera a que todos los hilos terminen
    for thread in threads:
        thread.join()

    # 5. Reporte Final
    end_time = datetime.now()
    total_time = end_time - start_time
    
    print("-" * 50)
    print(f"Escaneo completado en: {total_time}")
    print("-" * 50)

if __name__ == "__main__":
    main()