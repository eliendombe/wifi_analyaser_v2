# 📚 Documentation Technique - Analyseur WiFi Pro

## Table des Matières

1. [Architecture](#architecture)
2. [Classes et Méthodes](#classes-et-méthodes)
3. [Interface Utilisateur](#interface-utilisateur)
4. [Flux de Données](#flux-de-données)
5. [API Système](#api-système)
6. [Tests de Vitesse](#tests-de-vitesse)
7. [Gestion des Erreurs](#gestion-des-erreurs)
8. [Optimisations](#optimisations)

---

## Architecture

### Vue d'Ensemble

```
┌─────────────────────────────────────────┐
│         Interface Flet (UI)             │
│  ┌───────────────────────────────────┐  │
│  │  Logo WiFi Animé                  │  │
│  │  Boutons de Contrôle              │  │
│  │  Informations Réseau Connecté     │  │
│  │  Test de Vitesse                  │  │
│  │  Liste des Réseaux                │  │
│  └───────────────────────────────────┘  │
└─────────────────────────────────────────┘
                    ↕
┌─────────────────────────────────────────┐
│      Classe WiFiAnalyzer                │
│  ┌───────────────────────────────────┐  │
│  │  Scan Réseaux                     │  │
│  │  Info Réseau Connecté             │  │
│  │  Tests de Vitesse                 │  │
│  │  Monitoring Continu               │  │
│  └───────────────────────────────────┘  │
└─────────────────────────────────────────┘
                    ↕
┌─────────────────────────────────────────┐
│      API Système Windows                │
│  ┌───────────────────────────────────┐  │
│  │  netsh wlan                       │  │
│  │  ipconfig                         │  │
│  │  urllib (HTTP)                    │  │
│  └───────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

### Composants Principaux

1. **Interface Utilisateur (Flet)**
   - Gestion de l'affichage
   - Événements utilisateur
   - Mise à jour en temps réel

2. **Logique Métier (WiFiAnalyzer)**
   - Analyse des réseaux
   - Tests de performance
   - Traitement des données

3. **API Système**
   - Commandes Windows
   - Requêtes HTTP
   - Gestion des threads

---

## Classes et Méthodes

### Classe `WiFiAnalyzer`

#### Attributs

```python
self.networks = []              # Liste des réseaux détectés
self.scanning = False           # État du scan
self.connected_network = None   # Réseau connecté
self.download_speed = 0         # Vitesse download (Mbps)
self.upload_speed = 0           # Vitesse upload (Mbps)
self.continuous_monitoring = False  # État monitoring
self.monitoring_thread = None   # Thread de monitoring
```

#### Méthodes Principales

##### `scan_networks()`

**Description** : Scanne tous les réseaux WiFi disponibles

**Commande utilisée** :
```bash
netsh wlan show networks mode=Bssid
```

**Retour** :
```python
[
    {
        'ssid': 'MonWiFi',
        'signal': 85,
        'signal_dbm': -42.5,
        'type': 'Infrastructure',
        'auth': 'WPA2-Personal',
        'encryption': 'AES',
        'channel': '36',
        'frequency': '5 GHz'
    },
    ...
]
```

**Algorithme** :
1. Exécute la commande `netsh wlan show networks mode=Bssid`
2. Parse la sortie ligne par ligne
3. Extrait les informations de chaque réseau
4. Calcule le signal en dBm : `dBm = -100 + (signal% / 2)`
5. Détermine la bande de fréquence selon le canal
6. Retourne la liste des réseaux

##### `get_connected_network_info()`

**Description** : Récupère les informations du réseau actuellement connecté

**Commandes utilisées** :
```bash
netsh wlan show interfaces
ipconfig
```

**Retour** :
```python
{
    'ssid': 'MonWiFi',
    'signal_percent': 85,
    'signal_dbm': -42.5,
    'channel': '36',
    'radio': '802.11ac',
    'frequency': '5 GHz',
    'download_speed': '866 Mbps',
    'upload_speed': '866 Mbps',
    'ip_address': '192.168.1.100'
}
```

**Algorithme** :
1. Exécute `netsh wlan show interfaces`
2. Extrait SSID, signal, canal, type radio, vitesses
3. Détermine la bande de fréquence (2.4/5 GHz)
4. Exécute `ipconfig` pour obtenir l'IP
5. Parse la section WiFi pour extraire l'IPv4
6. Retourne les informations complètes

##### `measure_download_speed(test_size_mb=10)`

**Description** : Mesure la vitesse de téléchargement

**Serveurs de test** :
- `http://ipv4.download.thinkbroadband.com/10MB.zip`
- `http://speedtest.tele2.net/10MB.zip`
- `http://212.183.159.230/10MB.zip`
- `https://bouygues.testdebit.info/10M.iso`

**Algorithme** :
```python
1. Pour chaque serveur de test :
   a. Créer une requête HTTP avec headers
   b. Démarrer le chronomètre
   c. Télécharger le fichier par chunks (8KB)
   d. Arrêter le chronomètre
   e. Calculer : speed_mbps = (size_mb * 8) / duration
   f. Si succès, retourner la vitesse
   g. Sinon, essayer le serveur suivant
2. Si tous échouent, retourner 0
```

**Formule de calcul** :
```
Vitesse (Mbps) = (Taille (MB) × 8) / Durée (secondes)
```

##### `measure_upload_speed(test_size_mb=1)`

**Description** : Mesure la vitesse d'envoi

**Serveurs de test** :
- `http://speedtest.tele2.net/upload.php`
- `https://httpbin.org/post`
- `https://postman-echo.com/post`

**Algorithme** :
```python
1. Générer des données aléatoires (1 MB)
2. Pour chaque serveur de test :
   a. Créer une requête POST avec les données
   b. Démarrer le chronomètre
   c. Envoyer les données
   d. Arrêter le chronomètre
   e. Calculer : speed_mbps = (size_mb * 8) / duration
   f. Si succès, retourner la vitesse
   g. Sinon, essayer le serveur suivant
3. Si tous échouent, retourner 0
```

##### `test_speed(callback=None)`

**Description** : Effectue un test de vitesse complet (download + upload)

**Paramètres** :
- `callback` : Fonction appelée pour mettre à jour le statut

**Retour** :
```python
{
    'download': 85.5,  # Mbps
    'upload': 42.3     # Mbps
}
```

**Flux** :
```
1. Callback("Mesure du download... ⬇️")
2. download_speed = measure_download_speed()
3. Callback("Mesure de l'upload... ⬆️")
4. upload_speed = measure_upload_speed()
5. Retourner {download, upload}
```

##### `start_continuous_monitoring(callback, interval=30)`

**Description** : Démarre la surveillance continue de la vitesse

**Paramètres** :
- `callback(msg, status, results)` : Fonction de mise à jour
- `interval` : Intervalle entre les tests (secondes)

**Algorithme** :
```python
1. Définir continuous_monitoring = True
2. Créer un thread daemon :
   Tant que continuous_monitoring :
     a. Callback("Monitoring... ⬇️", "testing")
     b. Mesurer download_speed
     c. Callback("Monitoring... ⬆️", "testing")
     d. Mesurer upload_speed
     e. Callback("Prochain test dans 30s", "active", results)
     f. Attendre interval secondes
3. Démarrer le thread
```

##### `stop_continuous_monitoring()`

**Description** : Arrête la surveillance continue

**Algorithme** :
```python
1. Définir continuous_monitoring = False
2. Le thread se termine automatiquement
```

---

## Interface Utilisateur

### Composants Flet

#### Logo WiFi Animé

```python
wifi_icon = ft.Icon(
    name=ft.Icons.WIFI,
    size=100,
    color=ft.Colors.BLUE_400
)
```

**Comportement** :
- Change d'icône selon le signal (0-4 barres)
- Change de couleur selon la qualité
- Taille responsive (100px desktop, adaptatif mobile)

#### Boutons de Contrôle

1. **Scanner les réseaux**
   - Icône : `ft.Icons.SEARCH`
   - Couleur : Bleu (`BLUE_700`)
   - Action : Lance `scan_clicked()`

2. **Test Unique**
   - Icône : `ft.Icons.SPEED`
   - Couleur : Violet (`PURPLE_700`)
   - Action : Lance `speed_test_clicked()`

3. **Monitoring Continu**
   - Icône : `ft.Icons.AUTORENEW` / `ft.Icons.STOP`
   - Couleur : Violet / Rouge
   - Action : Lance/arrête `monitor_clicked()`

#### Carte Réseau

```python
ft.Container(
    content=ft.Column([
        # Ligne 1 : Icône + SSID + Signal
        ft.Row([
            ft.Icon(...),
            ft.Column([
                ft.Text("SSID: MonWiFi"),
                ft.Text("85% (-42 dBm)")
            ]),
            ft.ProgressBar(...)
        ]),
        # Ligne 2 : Détails
        ft.Row([
            ft.Text("Type: Infrastructure"),
            ft.Text("Canal: 36")
        ])
    ]),
    padding=12,
    border_radius=10,
    bgcolor="#1a1f3a"
)
```

### Responsive Design

#### Breakpoints

```python
def page_resize(e):
    if page.width < 600:  # Mobile
        page.padding = 5
        main_container.padding = 10
    else:  # Desktop
        page.padding = 10
        main_container.padding = 20
```

#### Adaptations Mobile

- Padding réduit (5px vs 10px)
- Textes plus petits
- Boutons en colonne avec `wrap=True`
- Overflow avec ellipsis
- Scrollbar toujours visible

---

## Flux de Données

### Scan des Réseaux

```
Utilisateur clique "Scanner"
    ↓
scan_clicked() désactive le bouton
    ↓
Thread séparé : scan_thread()
    ↓
analyzer.scan_networks()
    ↓
netsh wlan show networks
    ↓
Parse des résultats
    ↓
Tri par signal
    ↓
Création des cartes UI
    ↓
page.update()
    ↓
Réactivation du bouton
```

### Test de Vitesse Unique

```
Utilisateur clique "Test Unique"
    ↓
speed_test_clicked() désactive les boutons
    ↓
Thread séparé : speed_test_thread()
    ↓
analyzer.test_speed(callback)
    ↓
measure_download_speed()
    ↓
Téléchargement fichier 10MB
    ↓
Calcul vitesse download
    ↓
measure_upload_speed()
    ↓
Upload fichier 1MB
    ↓
Calcul vitesse upload
    ↓
Mise à jour UI
    ↓
Réactivation des boutons
```

### Monitoring Continu

```
Utilisateur clique "Monitoring Continu"
    ↓
monitor_clicked() change le bouton
    ↓
analyzer.start_continuous_monitoring()
    ↓
Thread daemon : monitor_loop()
    ↓
Boucle infinie :
  ├─ Test download
  ├─ Test upload
  ├─ Mise à jour UI
  ├─ Attente 30 secondes
  └─ Répéter
    ↓
Utilisateur clique "Arrêter"
    ↓
analyzer.stop_continuous_monitoring()
    ↓
Thread se termine
```

---

## API Système

### Commandes Windows

#### `netsh wlan show networks mode=Bssid`

**Sortie exemple** :
```
SSID 1 : MonWiFi
    Type de réseau            : Infrastructure
    Authentification: WPA2-Personal
    Chiffrement               : AES
    BSSID 1                   :           aa:bb:cc:dd:ee:ff
         Signal               : 85%
         Type de radio        : 802.11ac
         Canal                : 36
```

**Parsing** :
```python
for line in result.stdout.split('\n'):
    if line.startswith('SSID'):
        ssid = line.split(':', 1)[1].strip()
    elif 'Signal' in line:
        signal = int(re.search(r'(\d+)%', line).group(1))
```

#### `netsh wlan show interfaces`

**Sortie exemple** :
```
    SSID                   : MonWiFi
    Signal                 : 85%
    Canal                  : 36
    Type de radio          : 802.11ac
    Vitesse de réception   : 866 Mbps
    Vitesse de transmission: 866 Mbps
```

#### `ipconfig`

**Sortie exemple** :
```
Carte réseau sans fil Wi-Fi :
   Adresse IPv4. . . . . . . . . . . . . .: 192.168.1.100
```

---

## Tests de Vitesse

### Protocole HTTP

#### Download

```python
req = urllib.request.Request(
    url,
    headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
        'Accept': '*/*',
        'Connection': 'keep-alive'
    }
)

start = time.time()
response = urllib.request.urlopen(req, timeout=30)

# Lecture par chunks
data_size = 0
while True:
    chunk = response.read(8192)  # 8KB
    if not chunk:
        break
    data_size += len(chunk)

duration = time.time() - start
speed_mbps = (data_size / 1024 / 1024 * 8) / duration
```

#### Upload

```python
test_data = os.urandom(1024 * 1024)  # 1 MB

req = urllib.request.Request(
    url,
    data=test_data,
    method='POST',
    headers={
        'User-Agent': 'Mozilla/5.0',
        'Content-Type': 'application/octet-stream'
    }
)

start = time.time()
response = urllib.request.urlopen(req, timeout=30)
response.read()
duration = time.time() - start

speed_mbps = (1 * 8) / duration
```

### Serveurs de Test

#### Critères de Sélection

1. **Disponibilité** : Uptime > 99%
2. **Vitesse** : Bande passante élevée
3. **Géographie** : Serveurs européens
4. **Fiabilité** : Pas de limitation de débit

#### Fallback

Si un serveur échoue, l'application essaie automatiquement le suivant dans la liste.

---

## Gestion des Erreurs

### Types d'Erreurs

#### Erreurs Réseau

```python
try:
    response = urllib.request.urlopen(req, timeout=30)
except urllib.error.HTTPError as e:
    print(f"HTTP Error {e.code}: {e.reason}")
except urllib.error.URLError as e:
    print(f"URL Error: {e.reason}")
except socket.timeout:
    print("Timeout")
```

#### Erreurs Système

```python
try:
    result = subprocess.run(['netsh', 'wlan', 'show', 'networks'])
except FileNotFoundError:
    print("Commande netsh non trouvée")
except subprocess.CalledProcessError as e:
    print(f"Erreur commande: {e.returncode}")
```

#### Erreurs de Parsing

```python
try:
    signal = int(re.search(r'(\d+)%', line).group(1))
except (AttributeError, ValueError):
    signal = 0  # Valeur par défaut
```

### Stratégies de Récupération

1. **Retry** : Essayer plusieurs serveurs
2. **Timeout** : Limiter à 30 secondes
3. **Valeurs par défaut** : Retourner 0 ou "N/A"
4. **Logging** : Afficher les erreurs dans la console
5. **UI** : Informer l'utilisateur via le statut

---

## Optimisations

### Performance

#### Threading

```python
# Éviter le blocage de l'UI
Thread(target=scan_thread, daemon=True).start()
```

**Avantages** :
- UI reste responsive
- Plusieurs opérations simultanées
- Threads daemon se terminent avec l'app

#### Lecture par Chunks

```python
# Au lieu de :
data = response.read()  # Charge tout en mémoire

# Utiliser :
while True:
    chunk = response.read(8192)
    if not chunk:
        break
    data_size += len(chunk)
```

**Avantages** :
- Moins de mémoire utilisée
- Meilleure gestion des gros fichiers
- Pas de timeout sur fichiers volumineux

### Mémoire

#### Nettoyage

```python
# Vider la liste avant nouveau scan
networks_list.controls.clear()
page.update()
```

#### Threads Daemon

```python
Thread(target=func, daemon=True).start()
```

Les threads daemon se terminent automatiquement quand l'application se ferme.

### Réseau

#### Timeout

```python
urllib.request.urlopen(req, timeout=30)
```

Évite les blocages infinis.

#### Compression

Les serveurs de test utilisent souvent la compression gzip automatiquement.

---

## Exemples de Code

### Ajouter un Nouveau Serveur de Test

```python
# Dans measure_download_speed()
test_urls = [
    ("http://nouveau-serveur.com/10MB.zip", 10),
    # ... autres serveurs
]
```

### Changer l'Intervalle de Monitoring

```python
# Dans monitor_clicked()
analyzer.start_continuous_monitoring(
    callback=update_monitoring,
    interval=60  # 60 secondes au lieu de 30
)
```

### Personnaliser les Couleurs

```python
# Dans get_signal_color()
if signal >= 80:
    return ft.Colors.BLUE_400  # Au lieu de GREEN_400
```

### Ajouter une Information

```python
# Dans create_network_card()
ft.Text(
    f"Nouvelle info: {network.get('nouvelle_info', 'N/A')}",
    size=11,
    color=ft.Colors.GREY_400
)
```

---

## Conclusion

Cette documentation couvre tous les aspects techniques de l'Analyseur WiFi Pro. Pour toute question ou contribution, consultez le README.md ou ouvrez une issue sur le dépôt du projet.

**Version** : 1.0.0  
**Dernière mise à jour** : 2024
