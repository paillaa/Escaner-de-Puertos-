# Escaner-de-Puertos
Escáner de Puertos TCP Avanzado y Multihilo
Este proyecto es un escáner de puertos TCP (PyScanner) desarrollado en Python. Fue creado para la fase inicial y más crítica de la cadena de ataque en ciberseguridad: el reconocimiento activo y la identificación de servicios.

PyScanner demuestra la capacidad de crear herramientas de red rápidas y eficientes, utilizando concurrencia para optimizar el tiempo de escaneo y técnicas de Banner Grabbing para identificar versiones de software.

💡 Diseño y Justificación Técnica
Las siguientes decisiones técnicas fueron tomadas para que PyScanner fuera una herramienta robusta, eficiente y apta para un entorno profesional:

1. Banner Grabbing Avanzado (Identificación de Servicios) 🔬
Valor Principal: El escáner va más allá de solo saber que un puerto está abierto. Implementa una lógica activa para intentar capturar el banner (saludo) del servicio (ej. OpenSSH 6.6.1, Apache 2.4).

Mecanismo: La lógica es adaptativa: primero intenta recibir el saludo pasivamente y, si no hay respuesta, envía una solicitud HTTP (GET /) para forzar una respuesta del servidor.

Relevancia en Seguridad: Esta identificación de versiones es crucial, ya que permite al pentester buscar vulnerabilidades específicas (CVEs) para esa versión, siendo el puente entre el reconocimiento y la explotación.

2. Alto Rendimiento con Concurrencia (Multihilo) ⚡
Eficiencia: El escaneo de puertos es lento debido a la espera por timeouts en puertos cerrados. Se utilizó el módulo threading para realizar cientos de conexiones de puertos simultáneamente.

Programación Avanzada: Esto demuestra la habilidad de gestionar recursos y escribir código eficiente, usando un bloqueo (threading.Lock) para asegurar que los resultados en la consola se impriman de forma limpia a pesar de la concurrencia.

3. Interfaz Profesional (Argparse) 💻
Se usó el módulo argparse para permitir una sintaxis de línea de comandos familiar a la industria.

El manejo de entradas es robusto, aceptando rangos de puertos (1-1000), listas separadas por comas (22,80,443), y puertos individuales.

⚙️ Funcionalidad Clave
Protocolo: Escaneo de puertos TCP
Método de Escaneo: Utiliza socket.connect_ex(), el método no bloqueante para escaneo eficiente.
Identificación:Captura y decodificación de banners de servicios activos.
Control:Tiempo de espera (-w) ajustable para equilibrar velocidad y precisión en el escaneo.

🚀 Uso (Ejecución desde la Terminal)
Para utilizar PyScanner, navega a la carpeta del script y ejecuta el comando con los argumentos obligatorios:

Escaneo Rápido (Local): python pyscanner.py -t 127.0.0.1 -p 1-100
Escaneo de Puertos Específicos: python pyscanner.py -t scanme.nmap.org -p 22,80,443 -w 2.0
Escaneo con Timeout Ajustado: python pyscanner.py -t 192.168.1.1 -p 1-500 -w 0.5

🧑‍💻 Autor
Diego Paillalef - www.linkedin.com/in/diego-paillalef-456699283
