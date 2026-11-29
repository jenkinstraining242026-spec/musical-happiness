# Kit de travaux pratiques — « DevOps : démarche et outils » (MG708)

Ce kit accompagne les deux journées de formation. Il contient l'application fil rouge **Catalogue** (une petite API web Python / Flask d'un organisme de formation) et, pour chaque TP, l'**état final attendu**. Les participants décompressent le kit une seule fois, au TP 1, dans `~/kit`, puis y puisent les fichiers à chaque TP.

## Prérequis

- Un compte GitHub personnel (les comptes d'entreprise bloquent parfois GitHub Codespaces).
- GitHub Codespaces avec la configuration par défaut : 2 cœurs, 8 Go de mémoire, Python 3.12 et Docker déjà installés. Rien à installer sur le poste.
- Le quota gratuit de Codespaces suffit pour les deux jours. Pensez à arrêter ou supprimer les Codespaces après la formation (github.com/codespaces).

## Contenu

| Dossier | Utilisé au | Contenu |
|---|---|---|
| `app/` | TP 1, étape 1 | Application de départ : `app.py`, `catalogue.py`, 9 tests (`pytest`), `requirements*.txt`, `VERSION` (1.0.0), `.flake8`, `.gitignore` |
| `tp1/` | TP 1 | État final : + pipeline `.github/workflows/ci.yml` (GitHub Actions : flake8, pytest, livrable) et `livrable.sh` (archive `catalogue-<version>-<commit>.tar.gz` + empreinte SHA-256) |
| `devcontainer/` | Jour 1, exercice Dev Container | `devcontainer.json` : poste de développement décrit en code (image Python 3.12) |
| `vagrant/` | Jour 1, démonstration (simulée dans les slides) | `Vagrantfile` (VirtualBox, Ubuntu 24.04) et `provision.sh`, pour pratiquer en autonomie sur un poste équipé de VirtualBox et Vagrant |
| `tp2/` | TP 2 | État final : + `Dockerfile` (image slim, utilisateur non root, HEALTHCHECK, gunicorn), `.dockerignore`, `sante.py`, `compose.yaml` (application + PostgreSQL 16) |
| `tp3/` | TP 3 | Provisioning Ansible de deux serveurs simulés (conteneurs Ubuntu 24.04) : `compose-serveurs.yaml`, `ansible.cfg`, `inventaire.ini`, `group_vars/web.yml`, `templates/catalogue.env.j2`, `provision.yml` |
| `tp4/` | TP 4 | Déploiement complet : `deploy.yml` (Ansible + collection community.docker) et `db/` (changelog Liquibase : 001 table, 002 données, 003 colonne `duree_jours` pour la version 1.1.0) |
| `tp5/` | TP 5 | Pile Elastic : `compose-elk.yaml`, `.env` (version 8.19.0), `logstash/pipeline/catalogue.conf`, `Dockerfile` propre au TP 5 (dossier `/journaux`), `charge.sh` (génération de trafic) |

## Déroulé des TP (rappel des commandes clés)

**TP 1 — Intégration continue.** Créer le dépôt public `catalogue` (avec README), ouvrir un Codespace, y glisser `Kit_TP_MG708.zip`, puis :
`unzip -q Kit_TP_MG708.zip -d ~/kit && rm Kit_TP_MG708.zip && cp -r ~/kit/app/. .` ; vérifier en local (`flake8`, `pytest -v`) ; ajouter le pipeline (`cp -r ~/kit/tp1/.github ~/kit/tp1/livrable.sh .`) ; casser un test sur une branche (remise à 15 % : 2 tests échouent) ; protéger `main` (vérification « qualite » obligatoire).

**Exercice Dev Container.** Sur une branche `poste-dev` : `.devcontainer/devcontainer.json` copié du kit ; créer un second Codespace sur cette branche ; `python -m pytest -q` ; supprimer ce Codespace.

**TP 2 — Docker.** `cp ~/kit/tp2/{Dockerfile,.dockerignore,compose.yaml,sante.py,requirements.txt} .` ; `docker build --build-arg VERSION=$(cat VERSION) -t catalogue:$(cat VERSION) .` ; `docker compose up -d --build` ; version 1.0.1 puis retour à 1.0.0.

**TP 3 — Ansible (provisioning).** `pip install ansible requests` ; `cp -r ~/kit/tp3 infra && cd infra` ; `docker compose -f compose-serveurs.yaml up -d` ; `ansible web -m ping` (échec attendu : pas de Python sur les serveurs) ; `ansible-playbook provision.yml` ; rejeu (`changed=0`) ; `--check --diff` ; dérive simulée sur srv2 puis corrigée.

**TP 4 — Ansible et Liquibase (déploiement).** À la racine du dépôt : `docker compose down` ; `cp -r ~/kit/tp4/{deploy.yml,db} .` ; `echo 1.0.0 > VERSION` ; `ansible-playbook deploy.yml`. Alias pour Liquibase :

```bash
alias lb='docker run --rm --network catalogue_reseau \
  -v "$PWD/db:/liquibase/changelog:ro" liquibase/liquibase:4.33.0 \
  --defaults-file=/liquibase/changelog/liquibase.properties \
  --show-banner=false'
```

Version 1.1.0 : décommenter l'inclusion du changeset 003 dans `db/db.changelog-master.yaml`, `echo 1.1.0 > VERSION`, `lb status`, `lb update-sql`, `ansible-playbook deploy.yml`. Retour arrière applicatif : `ansible-playbook deploy.yml -e version=1.0.0 -e migrer=false` ; retour arrière de la base (facultatif) : `lb rollback --tag=1.0.0`.

**TP 5 — ELK.** Pendant la théorie du module 7 : `cd ~/kit/tp5 && docker compose -f compose-elk.yaml pull`. Puis `docker rm -f catalogue-web catalogue-db` ; `docker compose -f compose-elk.yaml up -d` ; `bash charge.sh 600 &` ; Kibana sur le port 5601 (onglet « Ports » du Codespace) ; data view `catalogue-*`, champ de temps `@timestamp` ; requêtes KQL `statut >= 500`, `categorie : "erreur_serveur"`, `not route : "/health"`. Fin : `docker compose -f compose-elk.yaml down -v`.

## Versions figées et licences

| Composant | Version | Remarque |
|---|---|---|
| Python (image) | `python:3.12-slim` | |
| PostgreSQL | `postgres:16-alpine` | |
| Liquibase | `liquibase/liquibase:4.33.0` | Licence Apache 2.0. Depuis la 5.0 (septembre 2025), l'édition communautaire est sous licence FSL : à vérifier avant tout usage en entreprise. |
| Elastic (Elasticsearch, Logstash, Kibana) | 8.19.0, fixée dans `tp5/.env` | La branche 9.x est la plus récente ; les manipulations sont identiques. Sécurité désactivée : usage en TP uniquement. |
| Serveurs simulés du TP 3 | `ubuntu:24.04` | |
| Ansible | dernière version installée par `pip install ansible` | Utilise la collection `community.docker` incluse dans le paquet `ansible`. |
| Actions GitHub | `actions/checkout@v6`, `actions/setup-python@v6`, `actions/upload-artifact@v6` | |
| Vagrant | box `bento/ubuntu-24.04`, fournisseur VirtualBox | Vagrant est sous licence BSL depuis 2023. |

Les mots de passe en clair (`catalogue`) et la sécurité désactivée d'Elasticsearch sont volontaires pour un environnement de TP ; ils ne doivent jamais être reproduits en production (coffre de secrets, Ansible Vault, sécurité Elastic activée).

## Ce qui a été vérifié lors de la préparation du kit

Le kit a été vérifié dans un environnement Linux avec Docker, sans accès au registre Docker Hub ni à GitHub Codespaces. Les images de base (Python, PostgreSQL, Ubuntu, Liquibase) ont donc été remplacées, pour les tests, par des images équivalentes construites localement.

- **Application** : 9 tests réussis (`pytest`), aucune remarque de `flake8`.
- **TP 1** : `ci.yml` validé par `actionlint` (non exécuté sur GitHub) ; `livrable.sh` exécuté (archive, manifeste, empreinte).
- **TP 2** : image construite et exécutée (état `healthy`, utilisateur `appli`, journaux JSON) ; `compose.yaml` validé par `docker compose config`.
- **TP 3** : playbook exécuté sur deux conteneurs Ubuntu 24.04 sans Python : échec attendu de `ping`, amorçage par le module `raw`, première exécution (`ok=8 changed=6`), rejeu (`changed=0`), changement de variable prévisualisé avec `--check --diff`, dérive détectée et corrigée. `ansible-lint` sans remarque.
- **TP 4** : déploiement exécuté de bout en bout avec Liquibase 4.33.0 et PostgreSQL 16 : version 1.0.0 (tag posé), rejeu (`changed=0`), version 1.1.0 (colonne `duree_jours`), retour arrière applicatif, `lb status`, `lb history`, `lb update-sql`, `lb rollback --tag=1.0.0`. `ansible-lint` sans remarque.
- **TP 5** : écriture des journaux JSON par l'application dans le volume partagé vérifiée ; `compose-elk.yaml` validé par `docker compose config`. **La pile Elasticsearch, Logstash et Kibana n'a pas pu être exécutée** (images non accessibles depuis l'environnement de préparation).
- **Vagrant** : syntaxe du `Vagrantfile` vérifiée (`ruby -c`) ; **Vagrant n'a pas été exécuté** (pas d'hyperviseur) : la démonstration est simulée dans les slides.
- **Dev Container** : JSON valide ; **non exécuté dans un Codespace**.

**Recommandation forte** : la veille de la formation, jouez chaque TP en entier dans un Codespace neuf, en particulier le TP 5 (pile Elastic, accès à Kibana par le transfert de ports des Codespaces) et l'exercice Dev Container.

## Dépannage rapide

| Symptôme | Cause probable | Solution |
|---|---|---|
| Le port 5000 est déjà utilisé | Un conteneur d'un TP précédent, ou `flask run` du TP 1, tourne encore | `docker ps`, puis `docker rm -f <nom>` ; ou `kill %1` |
| `ansible: command not found` après l'installation | Le terminal n'a pas rechargé son PATH | Ouvrir un nouveau terminal |
| `ansible web -m ping` échoue au TP 3 | Normal avant le playbook : Python absent des serveurs | Lancer `ansible-playbook provision.yml` |
| `lb status` n'affiche aucun changeset en attente en 1.1.0 | L'inclusion du 003 est restée commentée, ou mal indentée | `cat db/db.changelog-master.yaml` : les trois lignes doivent être alignées sous les autres `- include:` |
| Kibana ne s'ouvre pas | Kibana démarre encore, ou le port 5601 n'est pas transféré | Attendre, `docker compose -f compose-elk.yaml logs kibana`, onglet « Ports » du Codespace |
| Aucun document dans Kibana | Période trop courte, ou Logstash pas encore prêt | Période « Last 1 hour » ; `docker compose -f compose-elk.yaml logs logstash` |
| Le Codespace de la branche `poste-dev` n'a pas Docker | Normal : l'image du Dev Container ne contient pas Docker | Revenir au Codespace principal (branche `main`) pour les TP 2 à 5 |
