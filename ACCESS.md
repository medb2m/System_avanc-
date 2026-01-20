# Accès au serveur web depuis l'extérieur

## Configuration réseau

Le serveur écoute sur **toutes les interfaces** (0.0.0.0:4321), ce qui permet l'accès depuis l'extérieur.

## Démarrage du serveur

### Méthode 1 : Script automatique (recommandé)

```bash
./start_server.sh
```

Ce script :
- Compile le serveur si nécessaire
- Démarre le serveur en arrière-plan
- Affiche les URLs d'accès

### Méthode 2 : Manuel

```bash
# Compiler
make

# Démarrer en arrière-plan
nohup ./web/server > /tmp/systemeavance_server.log 2>&1 &
```

## Arrêt du serveur

```bash
./stop_server.sh
```

Ou manuellement :
```bash
pkill -f "web/server"
```

## Vérification

### Vérifier que le serveur tourne

```bash
# Vérifier le processus
ps aux | grep "web/server" | grep -v grep

# Vérifier le port
netstat -tlnp | grep 4321
# ou
ss -tlnp | grep 4321
```

### Tester localement

```bash
curl http://localhost:4321
```

### Tester depuis l'extérieur

Depuis votre PC Windows, ouvrez :
```
http://72.61.145.239:4321
```

## Logs

Pour voir les logs du serveur :

```bash
tail -f /tmp/systemeavance_server.log
```

## Firewall

Le port 4321 doit être ouvert dans le firewall. Vérifiez avec :

```bash
ufw status | grep 4321
```

Si le port n'est pas ouvert :

```bash
sudo ufw allow 4321/tcp
```

## Dépannage

### Le serveur ne répond pas depuis l'extérieur

1. **Vérifiez que le serveur tourne** :
   ```bash
   ps aux | grep "web/server"
   ```

2. **Vérifiez que le port écoute sur toutes les interfaces** :
   ```bash
   netstat -tlnp | grep 4321
   ```
   Doit afficher `0.0.0.0:4321` (pas seulement `127.0.0.1:4321`)

3. **Vérifiez le firewall** :
   ```bash
   ufw status | grep 4321
   ```

4. **Vérifiez les logs** :
   ```bash
   tail -20 /tmp/systemeavance_server.log
   ```

5. **Vérifiez qu'il n'y a pas de firewall cloud** :
   - Si vous utilisez AWS/GCP/Azure, vérifiez les groupes de sécurité
   - Le port 4321 doit être autorisé dans les règles de sécurité

### Le serveur démarre puis s'arrête

Vérifiez les logs pour voir l'erreur :
```bash
cat /tmp/systemeavance_server.log
```

### Le port est déjà utilisé

Si le port 4321 est déjà utilisé par un autre processus :
```bash
lsof -i :4321
# ou
netstat -tlnp | grep 4321
```

Arrêtez le processus ou changez le port dans `web/server.c` (ligne 16).

## Accès permanent

Pour que le serveur démarre automatiquement au boot, vous pouvez créer un service systemd ou utiliser cron :

```bash
# Ajouter au crontab pour démarrage au boot
crontab -e
# Ajouter cette ligne :
@reboot cd /root/systemeavance && ./start_server.sh
```
