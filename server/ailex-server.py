#!/usr/bin/env python3
"""
AILEX v6.0 — Dashboard Server
Servidor local para o painel de controle estático.
"""

import http.server
import socketserver
import os
import webbrowser
from pathlib import Path

PORT = 8888
DIRECTORY = Path.home()

class AilexHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def log_message(self, format, *args):
        # Silenciar logs de requisição
        pass

def start_server():
    os.chdir(DIRECTORY)

    with socketserver.TCPServer(("", PORT), AilexHandler) as httpd:
        print(f"""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║           🤖 AILEX v6.0 ULTRA PREMIUM LUXURY            ║
║                                                          ║
║           Painel de Controle Estático                    ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝

📊 Dashboard disponível em:
   http://localhost:{PORT}/ailex-dashboard.html

⚡ AILEX v6.0 Operacional
   • 33 Agentes Ativos
   • Vision Module 500%
   • Zero-Bug Constitution
   • Design Imperial v4
   • Research Ultra

📂 Arquivo: ~/ailex-dashboard.html

🛑 Pressione Ctrl+C para parar o servidor

        """)

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n✅ Servidor encerrado.")

if __name__ == "__main__":
    start_server()
