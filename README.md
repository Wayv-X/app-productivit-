# FocusApp — restauration V1.2

Version reconstruite depuis les échanges : chronomètre, pauses manuelles,
pause automatique avec justification, mode formation et crédits 3:1.
Le petit correctif set_mode_locked proposé après les tests V1.2 est inclus
(son effet graphique reste à vérifier sous Windows).

## Installation Windows

Extraire le dossier ZIP dans Documents ou un autre dossier local conservé.
Ouvrir le dossier FocusApp extrait dans VS Code, puis ouvrir son terminal PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

La constante IDLE_LIMIT dans main.py vaut 600 (10 minutes). Mettre 10 uniquement
pendant les tests, puis revenir à 600.

## Sauvegarde du code

```powershell
git init
git add .
git commit -m "Restauration FocusApp V1.2"
git tag v1.2-restauree
```

Git local ne protège pas de la perte de tout le dossier. Garder une copie sur un
support distinct ou pousser vers un dépôt GitHub privé.

## Reprise V1.3

`database.py` est prêt mais n'est pas importé dans `main.py` : c'est volontaire.
Les crédits V1.2 restent uniquement en mémoire et disparaissent à la fermeture.
Aucun ancien crédit ni fichier de base de données n'a été récupéré.
Reprendre le dernier message V1.3 à l'étape 7 (connexion de SQLite à FocusApp),
puis vérifier la base et exécuter les tests V1.3. L'étape de correction du lag
est déjà intégrée au code fourni.
