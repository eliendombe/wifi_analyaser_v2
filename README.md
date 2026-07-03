# 📡 Analyseur WiFi Professionnel

Application Python Flet complète pour analyser, surveiller et tester les réseaux WiFi avec une interface moderne, responsive et des fonctionnalités avancées.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## ✨ Fonctionnalités Principales

### 🔍 Analyse des Réseaux
- **Scan WiFi complet** : Détection de tous les réseaux disponibles
- **Logo WiFi animé** : Change de couleur et d'icône selon la force du signal
- **Tri automatique** : Réseaux classés par puissance de signal
- **Informations détaillées** pour chaque réseau :
  - SSID (nom du réseau)
  - Signal en pourcentage et dBm
  - Bande de fréquence (2.4 GHz / 5 GHz)
  - Type de réseau (Infrastructure, Ad-hoc)
  - Canal WiFi utilisé
  - Type d'authentification (WPA2, WPA3, etc.)
  - Type de chiffrement (AES, TKIP, etc.)

### 📊 Réseau Connecté
- **Affichage dédié** du réseau actuellement connecté
- **Adresse IP** de votre connexion
- **Vitesses de connexion** (upload/download du WiFi)
- **Informations en temps réel** du signal

### ⚡ Test de Vitesse Internet
- **Test unique** : Mesure ponctuelle de la vitesse
- **Monitoring continu** : Surveillance automatique toutes les 30 secondes
- **Mesures précises** :
  - Vitesse de téléchargement (Download) en Mbps
  - Vitesse d'envoi (Upload) en Mbps
- **Serveurs multiples** pour garantir la fiabilité
- **Affichage en temps réel** avec icônes et couleurs

### 🎨 Interface Utilisateur
- **Design moderne** avec thème sombre professionnel
- **Responsive** : S'adapte automatiquement aux mobiles et tablettes
- **Scrollbar visible** pour navigation facile
- **Animations fluides** sur les cartes de réseaux
- **Indicateurs visuels** colorés selon la qualité du signal

## 📋 Prérequis

- **Python 3.8+**
- **Windows** (utilise les commandes `netsh wlan` et `ipconfig`)
- **Connexion Internet** (pour les tests de vitesse)

## 🚀 Installation

1. **Cloner ou télécharger** le projet

2. **Installer les dépendances** :
```bash
pip install -r requirements.txt
```

3. **Lancer l'application** :
```bash
python wifi_analyzer.py
```

## 📖 Guide d'Utilisation

### 1️⃣ Scanner les Réseaux WiFi

1. Cliquez sur le bouton **"Scanner les réseaux"**
2. L'application détecte tous les réseaux WiFi disponibles
3. Les réseaux sont affichés par ordre de signal (du plus fort au plus faible)
4. Le logo WiFi en haut change selon le meilleur signal détecté

### 2️⃣ Tester la Vitesse (Test Unique)

1. Assurez-vous d'être connecté à un réseau WiFi
2. Cliquez sur **"Test Unique"**
3. L'application mesure :
   - Vitesse de téléchargement (fichier de 10 MB)
   - Vitesse d'envoi (fichier de 1 MB)
4. Les résultats s'affichent en Mbps

### 3️⃣ Activer le Monitoring Continu

1. Cliquez sur **"Monitoring Continu"**
2. Le bouton devient rouge **"Arrêter Monitoring"**
3. L'application teste automatiquement la vitesse toutes les 30 secondes
4. Les résultats se mettent à jour en temps réel
5. Cliquez à nouveau pour arrêter le monitoring

## 📊 Informations Affichées

### Pour Chaque Réseau Détecté

| Information | Description | Exemple |
|-------------|-------------|---------|
| **SSID** | Nom du réseau | "MonWiFi_5G" |
| **Signal** | Force en % et dBm | "85% (-45 dBm)" |
| **Bande** | Fréquence utilisée | "5 GHz" ou "2.4 GHz" |
| **Type** | Type de réseau | "Infrastructure" |
| **Canal** | Canal WiFi | "36" ou "6" |
| **Sécurité** | Authentification | "WPA2-Personal" |
| **Chiffrement** | Type de chiffrement | "AES" |

### Pour le Réseau Connecté

- **SSID** : Nom du réseau actuel
- **Signal** : Force en % et dBm
- **Bande de fréquence** : 2.4 GHz ou 5 GHz
- **Canal** : Canal utilisé
- **Adresse IP** : Votre IP locale
- **Vitesse Upload** : Vitesse d'envoi du WiFi (Mbps)
- **Vitesse Download** : Vitesse de réception du WiFi (Mbps)

## 🎨 Indicateurs de Signal

L'application utilise un code couleur pour indiquer la qualité du signal :

| Couleur | Plage | Qualité | Icône |
|---------|-------|---------|-------|
| 🟢 **Vert** | 80-100% | Excellent | WiFi 4 barres |
| 🟡 **Jaune-vert** | 60-79% | Très bon | WiFi 4 barres |
| 🟠 **Orange** | 40-59% | Bon | WiFi 2 barres |
| 🟠 **Orange foncé** | 20-39% | Faible | WiFi 1 barre |
| 🔴 **Rouge** | 0-19% | Très faible | WiFi 0 barre |

## 🔧 Architecture Technique

### Structure du Code

```
wifi_analyzer.py
├── WiFiAnalyzer (Classe)
│   ├── scan_networks()              # Scan des réseaux WiFi
│   ├── get_connected_network_info() # Info réseau connecté
│   ├── measure_download_speed()     # Test download
│   ├── measure_upload_speed()       # Test upload
│   ├── test_speed()                 # Test unique
│   ├── start_continuous_monitoring()# Monitoring continu
│   └── stop_continuous_monitoring() # Arrêt monitoring
│
└── main(page)                       # Interface Flet
    ├── Composants UI
    ├── Gestionnaires d'événements
    └── Mise en page responsive
```

### Technologies Utilisées

- **Flet** : Framework UI moderne pour Python
- **subprocess** : Exécution des commandes système Windows
- **urllib** : Tests de vitesse HTTP
- **threading** : Exécution asynchrone des tâches

### Serveurs de Test de Vitesse

**Download :**
- ThinkBroadband (UK)
- Tele2 (Europe)
- Serveurs publics internationaux

**Upload :**
- Tele2
- HTTPBin
- Postman Echo

## 🎯 Cas d'Usage

### Pour les Particuliers
- Vérifier la couverture WiFi dans votre maison
- Trouver le meilleur emplacement pour votre routeur
- Surveiller la stabilité de votre connexion
- Détecter les réseaux voisins qui interfèrent

### Pour les Professionnels
- Audit de réseaux WiFi
- Diagnostic de problèmes de connexion
- Optimisation de la couverture réseau
- Tests de performance en continu

### Pour les Techniciens
- Analyse rapide des réseaux disponibles
- Vérification de la configuration WiFi
- Tests de vitesse avant/après intervention
- Documentation des performances réseau

## ⚠️ Limitations

- **Windows uniquement** : Utilise les commandes `netsh` et `ipconfig`
- **Droits administrateur** : Certaines informations peuvent nécessiter des privilèges élevés
- **Tests de vitesse** : Dépendent de la disponibilité des serveurs de test
- **Monitoring continu** : Consomme de la bande passante (tests toutes les 30s)

## 🐛 Dépannage

### L'application ne détecte aucun réseau
- Vérifiez que votre adaptateur WiFi est activé
- Exécutez l'application en tant qu'administrateur
- Vérifiez que le service WLAN est démarré

### Les tests de vitesse échouent
- Vérifiez votre connexion Internet
- Désactivez temporairement votre pare-feu/antivirus
- Essayez le test unique avant le monitoring continu

### L'interface ne s'affiche pas correctement
- Mettez à jour Flet : `pip install --upgrade flet`
- Vérifiez votre version de Python (3.8+ requis)

## 📝 Changelog

### Version 1.0.0 (2024)
- ✅ Scan complet des réseaux WiFi
- ✅ Affichage détaillé des informations réseau
- ✅ Logo WiFi animé et responsive
- ✅ Test de vitesse unique
- ✅ Monitoring continu de la vitesse
- ✅ Interface responsive mobile/desktop
- ✅ Scrollbar visible
- ✅ Informations du réseau connecté

## 📄 License

MIT License - Libre d'utilisation et de modification

## 👨‍💻 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :
- Signaler des bugs
- Proposer des améliorations
- Ajouter de nouvelles fonctionnalités

## 🙏 Remerciements

- **Flet** pour le framework UI
- **Communauté Python** pour les outils et bibliothèques
- **Serveurs de test** publics pour les mesures de vitesse

---

**Développé avec ❤️ en Python**
