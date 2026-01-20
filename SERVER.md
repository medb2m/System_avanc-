# Configuration du serveur web

## Port

Le serveur web utilise maintenant le **port 4321** au lieu de 8080 pour éviter les conflits avec nginx.

## Démarrage

```bash
./run_server.sh
```

Le serveur sera accessible sur : **http://localhost:4321**

## Vérification

Pour vérifier que le serveur fonctionne :

```bash
# Vérifier que le port est libre
netstat -tlnp | grep 4321
# ou
ss -tlnp | grep 4321

# Tester avec curl
curl http://localhost:4321
```

## Arrêt du serveur

Appuyez sur `Ctrl+C` dans le terminal où le serveur tourne, ou :

```bash
pkill -f "web/server"
```

## Dépannage

### Le port 4321 est déjà utilisé

Si le port est occupé, vous pouvez :
1. Trouver le processus : `lsof -i :4321` ou `netstat -tlnp | grep 4321`
2. Arrêter le processus ou changer le port dans `web/server.c` (ligne 16)

### Le serveur ne répond pas

1. Vérifiez que le serveur est compilé : `ls -lh web/server`
2. Vérifiez les logs dans le terminal
3. Vérifiez que le répertoire `results/` existe
4. Vérifiez les permissions : `chmod +x web/server`
