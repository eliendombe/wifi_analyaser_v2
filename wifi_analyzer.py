import flet as ft
import subprocess
import re
import time
from threading import Thread
import urllib.request
import tempfile
import os

class WiFiAnalyzer:
    def __init__(self):
        self.networks = []
        self.scanning = False
        self.connected_network = None
        self.download_speed = 0
        self.upload_speed = 0
        self.continuous_monitoring = False
        self.monitoring_thread = None
    
    def check_internet_connectivity(self):
        """Vérifier la connectivité Internet"""
        try:
            # Test de connectivité simple avec des serveurs fiables
            test_hosts = [
                "8.8.8.8",  # Google DNS
                "1.1.1.1",  # Cloudflare DNS
                "httpbin.org",
                "google.com"
            ]
            
            for host in test_hosts:
                try:
                    if host.replace('.', '').isdigit():  # IP address
                        # Ping pour les adresses IP
                        result = subprocess.run(
                            ['ping', '-n', '1', '-w', '3000', host],
                            capture_output=True,
                            text=True,
                            timeout=5
                        )
                        if result.returncode == 0:
                            return True
                    else:
                        # Test HTTP pour les domaines
                        req = urllib.request.Request(
                            f"http://{host}",
                            headers={'User-Agent': 'Mozilla/5.0'}
                        )
                        urllib.request.urlopen(req, timeout=5)
                        return True
                except:
                    continue
            
            return False
        except Exception as e:
            print(f"Erreur vérification connectivité: {e}")
            return False

    def measure_download_speed(self, test_size_mb=5):
        """Mesurer la vitesse de téléchargement avec URLs fiables"""
        try:
            # URLs de test fiables avec serveurs stables
            test_urls = [
                ("http://speedtest.ftp.otenet.gr/files/test5Mb.db", 5),
                ("http://ipv4.download.thinkbroadband.com/5MB.zip", 5),
                ("https://ash-speed.hetzner.com/5MB.bin", 5),
                ("http://speedtest.tele2.net/5MB.zip", 5),
                ("https://speed.cloudflare.com/__down?bytes=5242880", 5),
            ]
            
            for test_url, size_mb in test_urls:
                try:
                    req = urllib.request.Request(
                        test_url,
                        headers={
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                            'Accept': '*/*',
                            'Connection': 'close'
                        }
                    )
                    
                    start_time = time.time()
                    response = urllib.request.urlopen(req, timeout=20)
                    
                    # Lire par chunks pour éviter les problèmes de mémoire
                    data_size = 0
                    chunk_size = 8192
                    while True:
                        chunk = response.read(chunk_size)
                        if not chunk:
                            break
                        data_size += len(chunk)
                    
                    end_time = time.time()
                    
                    # Calculer la vitesse en Mbps
                    duration = end_time - start_time
                    if duration > 0:
                        size_mb_actual = data_size / (1024 * 1024)
                        speed_mbps = (size_mb_actual * 8) / duration
                        return round(speed_mbps, 2)
                except Exception as e:
                    print(f"Tentative échouée pour {test_url}: {e}")
                    continue
            
            return 0
        except Exception as e:
            print(f"Erreur mesure download: {e}")
            return 0
    
    def measure_upload_speed(self, test_size_mb=0.5):
        """Mesurer la vitesse d'upload avec serveurs fiables"""
        try:
            # Créer des données de test plus petites pour éviter les timeouts
            test_data = os.urandom(int(test_size_mb * 1024 * 1024))
            
            # URLs de test pour upload (serveurs très fiables)
            test_urls = [
                "https://httpbin.org/post",
                "https://postman-echo.com/post",
                "https://reqres.in/api/upload",
                "https://jsonplaceholder.typicode.com/posts",
            ]
            
            for test_url in test_urls:
                try:
                    req = urllib.request.Request(
                        test_url,
                        data=test_data,
                        method='POST',
                        headers={
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
                            'Content-Type': 'application/octet-stream',
                            'Accept': '*/*',
                            'Connection': 'close'
                        }
                    )
                    
                    start_time = time.time()
                    response = urllib.request.urlopen(req, timeout=15)
                    response.read()
                    end_time = time.time()
                    
                    # Calculer la vitesse en Mbps
                    duration = end_time - start_time
                    if duration > 0:
                        size_mb = len(test_data) / (1024 * 1024)
                        speed_mbps = (size_mb * 8) / duration
                        return round(speed_mbps, 2)
                except Exception as e:
                    print(f"Tentative upload échouée pour {test_url}: {e}")
                    continue
            
            return 0
        except Exception as e:
            print(f"Erreur mesure upload: {e}")
            return 0
    
    def test_speed(self, callback=None):
        """Tester la vitesse de connexion avec vérification de connectivité"""
        try:
            # Vérifier la connectivité Internet d'abord
            if callback:
                callback("Vérification de la connectivité... 🌐")
            
            if not self.check_internet_connectivity():
                if callback:
                    callback("❌ Pas de connexion Internet détectée")
                return {'download': 0, 'upload': 0}
            
            if callback:
                callback("Mesure du download... ⬇️")
            
            # Test download avec taille réduite
            self.download_speed = self.measure_download_speed(test_size_mb=5)
            
            if callback:
                callback("Mesure de l'upload... ⬆️")
            
            # Test upload avec taille encore plus réduite
            self.upload_speed = self.measure_upload_speed(test_size_mb=0.5)
            
            return {
                'download': self.download_speed,
                'upload': self.upload_speed
            }
        except Exception as e:
            print(f"Erreur test vitesse: {e}")
            return {'download': 0, 'upload': 0}
    
    def start_continuous_monitoring(self, callback=None, interval=30):
        """Démarrer la surveillance continue de la vitesse avec optimisations"""
        self.continuous_monitoring = True
        
        def monitor_loop():
            while self.continuous_monitoring:
                try:
                    if callback:
                        callback("Monitoring... ⬇️", "testing")
                    
                    # Test download avec taille réduite
                    self.download_speed = self.measure_download_speed(test_size_mb=5)
                    
                    if not self.continuous_monitoring:
                        break
                    
                    if callback:
                        callback("Monitoring... ⬆️", "testing")
                    
                    # Test upload avec taille réduite
                    self.upload_speed = self.measure_upload_speed(test_size_mb=0.5)
                    
                    if callback:
                        callback(f"Prochain test dans {interval}s", "active", {
                            'download': self.download_speed,
                            'upload': self.upload_speed
                        })
                    
                    # Attendre avant le prochain test
                    for _ in range(interval):
                        if not self.continuous_monitoring:
                            break
                        time.sleep(1)
                    
                except Exception as e:
                    print(f"Erreur monitoring: {e}")
                    time.sleep(5)
        
        self.monitoring_thread = Thread(target=monitor_loop, daemon=True)
        self.monitoring_thread.start()
    
    def stop_continuous_monitoring(self):
        """Arrêter la surveillance continue"""
        self.continuous_monitoring = False
    
    def get_saved_wifi_profiles(self):
        """Obtenir la liste des profils WiFi sauvegardés"""
        try:
            result = subprocess.run(
                ['netsh', 'wlan', 'show', 'profiles'],
                capture_output=True,
                text=True,
                encoding='cp1252'
            )
            
            profiles = []
            for line in result.stdout.split('\n'):
                line = line.strip()
                # Rechercher les lignes contenant les profils
                if ('Profil Tous les utilisateurs' in line or 
                    'All User Profile' in line or
                    'Perfil de todos los usuarios' in line):
                    # Extraire le nom du profil après le ':'
                    parts = line.split(':', 1)
                    if len(parts) > 1:
                        profile_name = parts[1].strip()
                        if profile_name:
                            profiles.append(profile_name)
            
            return profiles
        except Exception as e:
            print(f"Erreur recuperation profils: {e}")
            return []

    def get_wifi_password(self, ssid):
        """Récupérer le mot de passe d'un réseau WiFi sauvegardé"""
        try:
            # Commande pour obtenir le profil avec la clé
            result = subprocess.run(
                ['netsh', 'wlan', 'show', 'profile', f'name="{ssid}"', 'key=clear'],
                capture_output=True,
                text=True,
                encoding='cp1252'
            )
            
            print(f"Debug - Recherche mot de passe pour: {ssid}")
            
            # Rechercher différentes variantes selon la langue du système
            password_keywords = [
                'Contenu de la cle',     # Français sans accent
                'Contenu de la clé',     # Français avec accent  
                'Key Content',           # Anglais
                'Contenido de clave',    # Espagnol
                'Schlüsselinhalt',       # Allemand
                'Contenuto chiave'       # Italien
            ]
            
            # Analyser ligne par ligne
            lines = result.stdout.split('\n')
            for i, line in enumerate(lines):
                line = line.strip()
                
                # Afficher quelques lignes pour debug
                if i < 20:
                    print(f"Debug ligne {i}: {line}")
                
                for keyword in password_keywords:
                    if keyword.lower() in line.lower():
                        parts = line.split(':', 1)
                        if len(parts) > 1:
                            password = parts[1].strip()
                            if password and password != "Absent":
                                print(f"Debug - Mot de passe trouve: {'*' * len(password)}")
                                return password
                            else:
                                print(f"Debug - Mot de passe vide ou absent")
                                return None
            
            print(f"Debug - Aucun mot de passe trouve pour {ssid}")
            return None
            
        except Exception as e:
            print(f"Erreur recuperation mot de passe pour {ssid}: {e}")
            return None

    def get_connected_network_info(self):
        """Obtenir les informations du réseau connecté"""
        try:
            result = subprocess.run(
                ['netsh', 'wlan', 'show', 'interfaces'],
                capture_output=True,
                text=True,
                encoding='cp1252'
            )
            
            info = {}
            for line in result.stdout.split('\n'):
                line = line.strip()
                if 'SSID' in line and 'BSSID' not in line:
                    info['ssid'] = line.split(':', 1)[1].strip()
                elif 'Signal' in line:
                    signal_match = re.search(r'(\d+)%', line)
                    if signal_match:
                        info['signal_percent'] = int(signal_match.group(1))
                        # Conversion approximative % vers dBm
                        info['signal_dbm'] = -100 + (int(signal_match.group(1)) / 2)
                elif 'Canal' in line or 'Channel' in line:
                    info['channel'] = line.split(':', 1)[1].strip()
                elif 'Type de radio' in line or 'Radio type' in line:
                    radio = line.split(':', 1)[1].strip()
                    info['radio'] = radio
                    # Déterminer la bande de fréquence
                    if '802.11a' in radio or '802.11ac' in radio or '802.11ax' in radio or '5' in radio:
                        info['frequency'] = '5 GHz'
                    else:
                        info['frequency'] = '2.4 GHz'
                elif 'Vitesse de réception' in line or 'Receive rate' in line:
                    info['download_speed'] = line.split(':', 1)[1].strip()
                elif 'Vitesse de transmission' in line or 'Transmit rate' in line:
                    info['upload_speed'] = line.split(':', 1)[1].strip()
            
            # Obtenir l'adresse IP
            ip_result = subprocess.run(
                ['ipconfig'],
                capture_output=True,
                text=True,
                encoding='cp1252'
            )
            
            in_wifi_section = False
            for line in ip_result.stdout.split('\n'):
                if 'Wi-Fi' in line or 'Wireless' in line:
                    in_wifi_section = True
                elif 'Ethernet' in line or 'adapter' in line:
                    in_wifi_section = False
                elif in_wifi_section and 'IPv4' in line:
                    ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    if ip_match:
                        info['ip_address'] = ip_match.group(1)
                        break
            
            # Obtenir le mot de passe si disponible
            if 'ssid' in info and info['ssid']:
                info['password'] = self.get_wifi_password(info['ssid'])
            
            return info
        except Exception as e:
            print(f"Erreur lors de la récupération des infos: {e}")
            return {}
    
    def scan_networks(self):
        """Scanner les réseaux WiFi disponibles"""
        try:
            # Commande Windows pour scanner les réseaux
            result = subprocess.run(
                ['netsh', 'wlan', 'show', 'networks', 'mode=Bssid'],
                capture_output=True,
                text=True,
                encoding='cp1252'
            )
            
            networks = []
            current_network = {}
            
            for line in result.stdout.split('\n'):
                line = line.strip()
                
                if line.startswith('SSID'):
                    if current_network and 'ssid' in current_network:
                        networks.append(current_network)
                    ssid = line.split(':', 1)[1].strip()
                    current_network = {'ssid': ssid if ssid else '[Réseau caché]'}
                
                elif 'Type de réseau' in line or 'Network type' in line:
                    current_network['type'] = line.split(':', 1)[1].strip()
                
                elif 'Authentification' in line or 'Authentication' in line:
                    current_network['auth'] = line.split(':', 1)[1].strip()
                
                elif 'Chiffrement' in line or 'Encryption' in line:
                    current_network['encryption'] = line.split(':', 1)[1].strip()
                
                elif 'Signal' in line:
                    signal_match = re.search(r'(\d+)%', line)
                    if signal_match:
                        signal_percent = int(signal_match.group(1))
                        current_network['signal'] = signal_percent
                        # Conversion approximative % vers dBm
                        current_network['signal_dbm'] = -100 + (signal_percent / 2)
                
                elif 'Canal' in line or 'Channel' in line:
                    channel = line.split(':', 1)[1].strip()
                    current_network['channel'] = channel
                    # Déterminer la bande de fréquence selon le canal
                    try:
                        ch_num = int(channel)
                        if ch_num >= 36:
                            current_network['frequency'] = '5 GHz'
                        else:
                            current_network['frequency'] = '2.4 GHz'
                    except:
                        current_network['frequency'] = 'N/A'
            
            if current_network and 'ssid' in current_network:
                networks.append(current_network)
            
            # Ajouter les mots de passe pour les réseaux sauvegardés
            for network in networks:
                if network['ssid'] != '[Réseau caché]':
                    network['password'] = self.get_wifi_password(network['ssid'])
            
            self.networks = networks
            return networks
        
        except Exception as e:
            print(f"Erreur lors du scan: {e}")
            return []

def main(page: ft.Page):
    page.title = "Analyseur WiFi Pro"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 10
    page.bgcolor = "#0a0e27"
    page.scroll = ft.ScrollMode.AUTO
    
    # Responsive: adapter le padding selon la largeur
    def page_resize(e):
        if page.width < 600:
            page.padding = 5
            main_container.padding = 10
        else:
            page.padding = 10
            main_container.padding = 20
        page.update()
    
    page.on_resize = page_resize
    
    analyzer = WiFiAnalyzer()
    
    # Variable pour contrôler l'affichage des mots de passe
    show_passwords = False
    
    # Logo WiFi animé (responsive)
    wifi_icon = ft.Icon(
        ft.Icons.WIFI,
        size=100,
        color=ft.Colors.BLUE_400
    )
    
    signal_text = ft.Text(
        "En attente...",
        size=20,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.WHITE
    )
    
    # Informations du réseau connecté
    connected_info = ft.Container(
        content=ft.Column(
            [
                ft.Text(
                    "Réseau Connecté",
                    size=16,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.BLUE_300
                ),
                ft.Text(
                    "Aucune connexion",
                    size=12,
                    color=ft.Colors.GREY_500
                ),
            ],
            spacing=5
        ),
        padding=15,
        border_radius=10,
        bgcolor="#1a1f3a",
        border=ft.border.Border(
            top=ft.border.BorderSide(1, ft.Colors.BLUE_900),
            right=ft.border.BorderSide(1, ft.Colors.BLUE_900),
            bottom=ft.border.BorderSide(1, ft.Colors.BLUE_900),
            left=ft.border.BorderSide(1, ft.Colors.BLUE_900),
        ),
        visible=False
    )
    
    # Liste des réseaux avec scrollbar visible
    networks_list = ft.Column(
        spacing=10,
        scroll=ft.ScrollMode.ALWAYS,
    )
    
    status_text = ft.Text(
        "Cliquez sur 'Scanner' pour détecter les réseaux",
        size=14,
        color=ft.Colors.GREY_400,
        italic=True
    )
    
    # Section test de vitesse
    speed_test_status = ft.Text(
        "Test automatique après scan",
        size=12,
        color=ft.Colors.GREY_400,
        italic=True
    )
    
    download_speed_text = ft.Text(
        "0 Mbps",
        size=24,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.ORANGE_400
    )
    
    upload_speed_text = ft.Text(
        "0 Mbps",
        size=24,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.GREEN_400
    )
    
    speed_test_container = ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.SPEED, color=ft.Colors.PURPLE_400, size=30),
                        ft.Text(
                            "Test de Vitesse",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.PURPLE_400
                        ),
                    ],
                    spacing=10
                ),
                ft.Divider(height=1, color=ft.Colors.GREY_800),
                ft.Row(
                    [
                        ft.Column(
                            [
                                ft.Row(
                                    [
                                        ft.Icon(ft.Icons.ARROW_DOWNWARD, size=20, color=ft.Colors.ORANGE_400),
                                        ft.Text("Download", size=14, color=ft.Colors.GREY_400),
                                    ],
                                    spacing=5
                                ),
                                download_speed_text,
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=5,
                            expand=True
                        ),
                        ft.VerticalDivider(width=1, color=ft.Colors.GREY_800),
                        ft.Column(
                            [
                                ft.Row(
                                    [
                                        ft.Icon(ft.Icons.ARROW_UPWARD, size=20, color=ft.Colors.GREEN_400),
                                        ft.Text("Upload", size=14, color=ft.Colors.GREY_400),
                                    ],
                                    spacing=5
                                ),
                                upload_speed_text,
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=5,
                            expand=True
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_AROUND,
                    spacing=10
                ),
                ft.Container(
                    content=speed_test_status,
                    alignment=ft.alignment.Alignment.CENTER,
                    padding=5
                ),
            ],
            spacing=10
        ),
        padding=15,
        border_radius=10,
        bgcolor="#1a1f3a",
        border=ft.border.Border(
            top=ft.border.BorderSide(1, ft.Colors.PURPLE_900),
            right=ft.border.BorderSide(1, ft.Colors.PURPLE_900),
            bottom=ft.border.BorderSide(1, ft.Colors.PURPLE_900),
            left=ft.border.BorderSide(1, ft.Colors.PURPLE_900),
        ),
        visible=False
    )
    
    # Conteneur d'information sur les mots de passe
    password_info_container = ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.INFO, color=ft.Colors.YELLOW_400, size=30),
                        ft.Text(
                            "Informations Mots de Passe",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.YELLOW_400
                        ),
                    ],
                    spacing=10
                ),
                ft.Divider(height=1, color=ft.Colors.GREY_800),
                ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.CHECK_CIRCLE, color=ft.Colors.GREEN_400, size=20),
                                ft.Text(
                                    "Réseaux sauvegardés: Mots de passe récupérables",
                                    size=12,
                                    color=ft.Colors.GREEN_400
                                ),
                            ],
                            spacing=5
                        ),
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.CANCEL, color=ft.Colors.RED_400, size=20),
                                ft.Text(
                                    "Réseaux non connectés: Mots de passe non accessibles",
                                    size=12,
                                    color=ft.Colors.RED_400
                                ),
                            ],
                            spacing=5
                        ),
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.SECURITY, color=ft.Colors.ORANGE_400, size=20),
                                ft.Text(
                                    "Sécurité: Seuls vos réseaux sauvegardés sont visibles",
                                    size=12,
                                    color=ft.Colors.ORANGE_400
                                ),
                            ],
                            spacing=5
                        ),
                    ],
                    spacing=8
                ),
            ],
            spacing=10
        ),
        padding=15,
        border_radius=10,
        bgcolor="#1a1f3a",
        border=ft.border.Border(
            top=ft.border.BorderSide(1, ft.Colors.YELLOW_900),
            right=ft.border.BorderSide(1, ft.Colors.YELLOW_900),
            bottom=ft.border.BorderSide(1, ft.Colors.YELLOW_900),
            left=ft.border.BorderSide(1, ft.Colors.YELLOW_900),
        ),
        visible=True
    )
    
    def get_signal_color(signal):
        """Retourne la couleur selon la force du signal"""
        if signal >= 80:
            return ft.Colors.GREEN_400
        elif signal >= 60:
            return ft.Colors.LIGHT_GREEN_400
        elif signal >= 40:
            return ft.Colors.ORANGE_400
        elif signal >= 20:
            return ft.Colors.DEEP_ORANGE_400
        else:
            return ft.Colors.RED_400
    
    def get_signal_icon(signal):
        """Retourne l'icône selon la force du signal"""
        if signal >= 80:
            return ft.Icons.SIGNAL_WIFI_4_BAR
        elif signal >= 60:
            return ft.Icons.SIGNAL_WIFI_4_BAR
        elif signal >= 40:
            return ft.Icons.WIFI_2_BAR
        elif signal >= 20:
            return ft.Icons.WIFI_1_BAR
        else:
            return ft.Icons.SIGNAL_WIFI_0_BAR
    
    def update_wifi_logo(signal):
        """Met à jour le logo WiFi selon le signal"""
        wifi_icon.icon = get_signal_icon(signal)
        wifi_icon.color = get_signal_color(signal)
        signal_text.value = f"Signal: {signal}%"
        signal_text.color = get_signal_color(signal)
        page.update()
    
    def create_network_card(network):
        """Crée une carte pour afficher un réseau (responsive)"""
        signal = network.get('signal', 0)
        signal_dbm = network.get('signal_dbm', 0)
        password = network.get('password')
        
        # Créer les éléments de mot de passe
        password_elements = []
        if password:
            password_text = ft.Text(
                "••••••••" if not show_passwords else password,
                size=10,
                color=ft.Colors.YELLOW_400,
                weight=ft.FontWeight.BOLD
            )
            
            eye_icon = ft.IconButton(
                icon=ft.Icons.VISIBILITY_OFF if not show_passwords else ft.Icons.VISIBILITY,
                icon_size=16,
                icon_color=ft.Colors.GREY_400,
                tooltip="Afficher/Masquer le mot de passe",
                on_click=lambda e: toggle_password_visibility()
            )
            
            password_elements = [
                ft.Row(
                    [
                        ft.Text("Mot de passe: ", size=10, color=ft.Colors.GREY_400),
                        password_text,
                        eye_icon,
                    ],
                    spacing=5
                )
            ]
        elif network.get('ssid') != '[Réseau caché]':
            # Afficher un message pour les réseaux sans mot de passe sauvegardé
            password_elements = [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.LOCK, size=14, color=ft.Colors.GREY_600),
                        ft.Text("Mot de passe non sauvegardé", size=10, color=ft.Colors.GREY_600, italic=True),
                    ],
                    spacing=5
                )
            ]
        
        return ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            # Icône du signal
                            ft.Icon(
                                get_signal_icon(signal),
                                size=35,
                                color=get_signal_color(signal)
                            ),
                            # Informations principales
                            ft.Column(
                                [
                                    ft.Text(
                                        f"SSID: {network.get('ssid', 'N/A')}",
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                        color=ft.Colors.WHITE,
                                        overflow=ft.TextOverflow.ELLIPSIS,
                                    ),
                                    ft.Row(
                                        [
                                            ft.Text(
                                                f"{signal}% ({signal_dbm:.0f} dBm)",
                                                size=11,
                                                color=get_signal_color(signal),
                                                weight=ft.FontWeight.BOLD
                                            ),
                                            ft.Text(
                                                f"{network.get('frequency', 'N/A')}",
                                                size=11,
                                                color=ft.Colors.CYAN_400
                                            ),
                                        ],
                                        spacing=10,
                                        wrap=True
                                    ),
                                ],
                                spacing=5,
                                expand=True
                            ),
                            # Barre de signal
                            ft.Column(
                                [
                                    ft.Text(
                                        f"{signal}%",
                                        size=18,
                                        weight=ft.FontWeight.BOLD,
                                        color=get_signal_color(signal)
                                    ),
                                    ft.ProgressBar(
                                        value=signal / 100,
                                        width=80,
                                        color=get_signal_color(signal),
                                        bgcolor=ft.Colors.GREY_800
                                    ),
                                ],
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER
                            )
                        ],
                        alignment=ft.MainAxisAlignment.START,
                        spacing=10,
                        wrap=False
                    ),
                    # Ligne de séparation
                    ft.Divider(height=1, color=ft.Colors.GREY_800),
                    # Détails supplémentaires
                    ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(
                                        f"Type: {network.get('type', 'N/A')}",
                                        size=10,
                                        color=ft.Colors.GREY_400
                                    ),
                                    ft.Text(
                                        f"Canal: {network.get('channel', 'N/A')}",
                                        size=10,
                                        color=ft.Colors.GREY_400
                                    ),
                                ],
                                spacing=3
                            ),
                            ft.Column(
                                [
                                    ft.Text(
                                        f"Sécurité: {network.get('auth', 'N/A')}",
                                        size=10,
                                        color=ft.Colors.GREY_400,
                                        overflow=ft.TextOverflow.ELLIPSIS,
                                    ),
                                    ft.Text(
                                        f"Chiffrement: {network.get('encryption', 'N/A')}",
                                        size=10,
                                        color=ft.Colors.GREY_400
                                    ),
                                ],
                                spacing=3
                            ),
                        ],
                        spacing=20,
                        wrap=True
                    ),
                    # Mot de passe si disponible
                    *password_elements,
                ],
                spacing=8
            ),
            padding=12,
            border_radius=10,
            bgcolor="#1a1f3a",
            border=ft.border.Border(
                top=ft.border.BorderSide(1, ft.Colors.BLUE_900),
                right=ft.border.BorderSide(1, ft.Colors.BLUE_900),
                bottom=ft.border.BorderSide(1, ft.Colors.BLUE_900),
                left=ft.border.BorderSide(1, ft.Colors.BLUE_900),
            ),
        )

    def toggle_password_visibility():
        """Basculer l'affichage des mots de passe"""
        nonlocal show_passwords
        show_passwords = not show_passwords
        
        # Mettre à jour l'icône du bouton global
        password_toggle_btn.icon = ft.Icons.VISIBILITY_OFF if not show_passwords else ft.Icons.VISIBILITY
        password_toggle_btn.tooltip = "Afficher les mots de passe" if not show_passwords else "Masquer les mots de passe"
        
        # Refaire le scan pour mettre à jour l'affichage
        if analyzer.networks:
            networks_list.controls.clear()
            for network in sorted(analyzer.networks, key=lambda x: x.get('signal', 0), reverse=True):
                networks_list.controls.append(create_network_card(network))
        
        # Mettre à jour les infos du réseau connecté
        if connected_info.visible:
            conn_info = analyzer.get_connected_network_info()
            if conn_info and 'ssid' in conn_info:
                update_connected_info_display(conn_info)
        
        page.update()
    
    def test_password_functionality():
        """Tester la fonctionnalité de récupération des mots de passe"""
        print("=== Test de recuperation des mots de passe ===")
        profiles = analyzer.get_saved_wifi_profiles()
        print(f"Profils WiFi sauvegardes trouves: {len(profiles)}")
        
        for profile in profiles[:3]:  # Tester les 3 premiers profils
            print(f"Test du profil: {profile}")
            password = analyzer.get_wifi_password(profile)
            if password:
                print(f"[OK] Mot de passe recupere pour {profile}")
            else:
                print(f"[ECHEC] Aucun mot de passe pour {profile}")
        print("=== Fin du test ===")
    
    # Tester la fonctionnalité au démarrage (commenté pour éviter les erreurs)
    # test_password_functionality()
    
    def update_connected_info_display(conn_info):
        """Mettre à jour l'affichage des informations du réseau connecté"""
        password = conn_info.get('password')
        password_elements = []
        
        if password:
            password_elements = [
                ft.Divider(height=1, color=ft.Colors.GREY_800),
                ft.Row(
                    [
                        ft.Text("Mot de passe: ", size=12, color=ft.Colors.GREY_400),
                        ft.Text(
                            "••••••••" if not show_passwords else password,
                            size=12,
                            color=ft.Colors.YELLOW_400,
                            weight=ft.FontWeight.BOLD
                        ),
                    ],
                    spacing=5
                )
            ]
        
        connected_info.content = ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.WIFI_TETHERING, color=ft.Colors.GREEN_400, size=30),
                        ft.Text(
                            "Réseau Connecté",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.GREEN_400
                        ),
                    ],
                    spacing=10
                ),
                ft.Divider(height=1, color=ft.Colors.GREY_800),
                ft.Row(
                    [
                        ft.Column(
                            [
                                ft.Text(
                                    f"SSID: {conn_info.get('ssid', 'N/A')}",
                                    size=14,
                                    weight=ft.FontWeight.BOLD,
                                    color=ft.Colors.WHITE
                                ),
                                ft.Text(
                                    f"Signal: {conn_info.get('signal_percent', 0)}% ({conn_info.get('signal_dbm', 0):.0f} dBm)",
                                    size=12,
                                    color=ft.Colors.CYAN_300
                                ),
                                ft.Text(
                                    f"Bande: {conn_info.get('frequency', 'N/A')} | Canal: {conn_info.get('channel', 'N/A')}",
                                    size=12,
                                    color=ft.Colors.GREY_400
                                ),
                            ],
                            spacing=5,
                            expand=True
                        ),
                        ft.Column(
                            [
                                ft.Text(
                                    f"IP: {conn_info.get('ip_address', 'N/A')}",
                                    size=12,
                                    color=ft.Colors.BLUE_300
                                ),
                                ft.Row(
                                    [
                                        ft.Icon(ft.Icons.ARROW_UPWARD, size=14, color=ft.Colors.GREEN_300),
                                        ft.Text(
                                            f"{conn_info.get('upload_speed', 'N/A')}",
                                            size=12,
                                            color=ft.Colors.GREEN_300
                                        ),
                                    ],
                                    spacing=5
                                ),
                                ft.Row(
                                    [
                                        ft.Icon(ft.Icons.ARROW_DOWNWARD, size=14, color=ft.Colors.ORANGE_300),
                                        ft.Text(
                                            f"{conn_info.get('download_speed', 'N/A')}",
                                            size=12,
                                            color=ft.Colors.ORANGE_300
                                        ),
                                    ],
                                    spacing=5
                                ),
                            ],
                            spacing=5,
                            horizontal_alignment=ft.CrossAxisAlignment.END
                        ),
                    ],
                    spacing=20
                ),
                *password_elements,
            ],
            spacing=10
        )
    
    def scan_clicked(e):
        """Gestion du clic sur le bouton Scanner"""
        scan_btn.disabled = True
        monitor_btn.disabled = True
        status_text.value = "Scan en cours..."
        status_text.color = ft.Colors.BLUE_400
        networks_list.controls.clear()
        page.update()
        
        # Scanner dans un thread séparé
        def scan_thread():
            # Obtenir les infos du réseau connecté
            conn_info = analyzer.get_connected_network_info()
            
            if conn_info and 'ssid' in conn_info:
                connected_info.visible = True
                speed_test_container.visible = True
                update_connected_info_display(conn_info)
                
                # Test de vitesse automatique après scan
                speed_test_status.value = "Test de vitesse automatique..."
                speed_test_status.color = ft.Colors.BLUE_400
                download_speed_text.value = "0 Mbps"
                upload_speed_text.value = "0 Mbps"
                page.update()
                
                def update_status(msg):
                    speed_test_status.value = msg
                    page.update()
                
                results = analyzer.test_speed(callback=update_status)
                
                download_speed_text.value = f"{results['download']} Mbps"
                upload_speed_text.value = f"{results['upload']} Mbps"
                speed_test_status.value = "Test terminé automatiquement!"
                speed_test_status.color = ft.Colors.GREEN_400
                page.update()
            
            networks = analyzer.scan_networks()
            
            if networks:
                # Trouver le réseau avec le meilleur signal
                best_signal = max([n.get('signal', 0) for n in networks])
                update_wifi_logo(best_signal)
                
                # Afficher les réseaux
                for network in sorted(networks, key=lambda x: x.get('signal', 0), reverse=True):
                    networks_list.controls.append(create_network_card(network))
                
                status_text.value = f"{len(networks)} réseau(x) détecté(s)"
                status_text.color = ft.Colors.GREEN_400
            else:
                status_text.value = "Aucun réseau détecté"
                status_text.color = ft.Colors.RED_400
                wifi_icon.color = ft.Colors.GREY_600
                signal_text.value = "Aucun signal"
            
            scan_btn.disabled = False
            monitor_btn.disabled = False
            page.update()
        
        Thread(target=scan_thread, daemon=True).start()
    
    def monitor_clicked(e):
        """Gestion du monitoring continu"""
        if not analyzer.continuous_monitoring:
            # Démarrer le monitoring
            monitor_btn.text = "Arrêter Monitoring"
            monitor_btn.icon = ft.Icons.STOP
            monitor_btn.style.bgcolor = ft.Colors.RED_700
            speed_test_status.value = "Monitoring actif..."
            speed_test_status.color = ft.Colors.PURPLE_400
            page.update()
            
            def update_monitoring(msg, status="testing", results=None):
                speed_test_status.value = msg
                if status == "active" and results:
                    download_speed_text.value = f"{results['download']} Mbps"
                    upload_speed_text.value = f"{results['upload']} Mbps"
                page.update()
            
            analyzer.start_continuous_monitoring(callback=update_monitoring, interval=30)
        else:
            # Arrêter le monitoring
            analyzer.stop_continuous_monitoring()
            monitor_btn.text = "Monitoring Continu"
            monitor_btn.icon = ft.Icons.AUTORENEW
            monitor_btn.style.bgcolor = ft.Colors.PURPLE_700
            speed_test_status.value = "Monitoring arrêté"
            speed_test_status.color = ft.Colors.GREY_400
            page.update()
    
    # Bouton de scan
    scan_btn = ft.ElevatedButton(
        "Scanner les réseaux",
        icon=ft.Icons.SEARCH,
        on_click=scan_clicked,
        style=ft.ButtonStyle(
            color=ft.Colors.WHITE,
            bgcolor=ft.Colors.BLUE_700,
            padding=15,
        ),
        height=50,
    )
    
    # Bouton monitoring continu
    monitor_btn = ft.ElevatedButton(
        "Monitoring Continu",
        icon=ft.Icons.AUTORENEW,
        on_click=monitor_clicked,
        style=ft.ButtonStyle(
            color=ft.Colors.WHITE,
            bgcolor=ft.Colors.PURPLE_700,
            padding=15,
        ),
        height=50,
    )
    
    # Bouton pour afficher/masquer les mots de passe
    password_toggle_btn = ft.IconButton(
        icon=ft.Icons.VISIBILITY_OFF,
        icon_size=30,
        icon_color=ft.Colors.YELLOW_400,
        tooltip="Afficher les mots de passe",
        on_click=lambda e: toggle_password_visibility(),
        style=ft.ButtonStyle(
            bgcolor=ft.Colors.GREY_800,
            padding=10,
        ),
    )
    
    # Bouton de test des mots de passe
    test_password_btn = ft.IconButton(
        icon=ft.Icons.BUG_REPORT,
        icon_size=25,
        icon_color=ft.Colors.ORANGE_400,
        tooltip="Tester la récupération des mots de passe",
        on_click=lambda e: test_password_functionality(),
        style=ft.ButtonStyle(
            bgcolor=ft.Colors.GREY_800,
            padding=8,
        ),
    )
    
    # Interface principale avec scrollbar
    main_container = ft.Container(
        content=ft.Column(
            [
                # En-tête avec logo
                ft.Container(
                    content=ft.Column(
                        [
                            wifi_icon,
                            signal_text,
                            ft.Text(
                                "Analyseur WiFi Pro",
                                size=22,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.WHITE,
                                text_align=ft.TextAlign.CENTER,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8
                    ),
                    padding=15,
                    border_radius=15,
                    bgcolor="#1a1f3a",
                    border=ft.border.Border(
                        top=ft.border.BorderSide(2, ft.Colors.BLUE_900),
                        right=ft.border.BorderSide(2, ft.Colors.BLUE_900),
                        bottom=ft.border.BorderSide(2, ft.Colors.BLUE_900),
                        left=ft.border.BorderSide(2, ft.Colors.BLUE_900),
                    ),
                ),
                
                # Boutons
                ft.Column(
                    [
                        ft.Row(
                            [
                                scan_btn,
                                password_toggle_btn,
                                test_password_btn,
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=10,
                            wrap=True
                        ),
                        ft.Row(
                            [
                                monitor_btn,
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=10,
                            wrap=True
                        ),
                    ],
                    spacing=10,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER
                ),
                
                # Informations du réseau connecté
                connected_info,
                
                # Test de vitesse
                speed_test_container,
                
                # Informations sur les mots de passe
                password_info_container,
                
                # Statut
                ft.Container(
                    content=status_text,
                    alignment=ft.alignment.Alignment.CENTER,
                ),
                
                # Liste des réseaux avec scrollbar
                ft.Container(
                    content=networks_list,
                    padding=10,
                    border_radius=10,
                    bgcolor="#0f1229",
                    height=500,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=20,
        expand=True
    )
    
    page.add(main_container)

if __name__ == "__main__":
    ft.run(main)

