# Agent Organization OS (v0)

[English](README.md) | [中文](README.zh.md) | **Français**

> Licence : MIT License, voir [LICENSE](LICENSE).

Aider « une personne + une équipe d'agents IA » à fonctionner comme une entreprise : **rôles, tâches, passations, approbations, mémoire**.

Ce n'est pas un nouveau framework multi-agents, et il n'appelle aucun modèle. C'est un ensemble de **règles et de modèles qui vivent dans votre dépôt** :

- **Rôles** : une personne est le responsable, une IA est le coordinateur, et les autres IA se répartissent le travail par spécialité.
- **Tâches** : une Issue par travail, avec le livrable, le relecteur et la définition de « terminé ».
- **Passations** : à la fin de chaque session de travail, ajoutez une entrée au journal de passation pour que la session suivante puisse continuer.
- **Approbations** : les actions externes, les dépenses, les publications et les changements à haut risque attendent toujours l'accord du responsable.
- **Mémoire** : les décisions vont dans un journal de décisions que chacun lit au début de chaque session, pour que l'équipe garde le cap.

## Sommaire

- [Démarrage rapide](#démarrage-rapide)
- [À qui cela s'adresse](#à-qui-cela-sadresse)
- [Mise en place en 5 minutes](#mise-en-place-en-5-minutes)
- [Kit de démarrage exécutable et démo interactive](#kit-de-démarrage-exécutable-et-démo-interactive)
- [Positionnement et différences](#positionnement-et-différences)
- [Carte des répertoires](#carte-des-répertoires)
- [Principes de conception (une ligne chacun)](#principes-de-conception-une-ligne-chacun)
- [État et licence](#état-et-licence)

## Démarrage rapide

Clonez ce dépôt une fois, puis copiez les modèles dans votre propre projet :

```bash
git clone https://github.com/oneaiteam/agent-org-os.git
cd your-project
bash ../agent-org-os/scripts/init.sh . --lang en
```

Le clone et `your-project` sont supposés côte à côte ; sinon remplacez `../agent-org-os` par le chemin du clone. Sans `--lang en`, les modèles chinois sont copiés. La mise en place demande bash, Python 3 (les deux vérificateurs n'utilisent que la bibliothèque standard) et Git (seul le contrôle « ajout uniquement » utilise l'historique Git). Si votre projet n'est pas encore un dépôt Git, lancez-y d'abord `git init`. La suite est dans [Mise en place en 5 minutes](#mise-en-place-en-5-minutes).

## À qui cela s'adresse

Au lancement, cela s'adresse aux **développeurs indépendants qui utilisent plusieurs agents IA en même temps** : vous gardez ouverts plusieurs outils ou agents de code, ils travaillent chacun de leur côté, ne connaissent pas l'avancement des autres et peuvent finir par modifier les mêmes lignes. Ce système utilise les fichiers d'un dépôt Git (Issues, PR, journal de passation, journal de décisions) comme tableau commun, afin qu'ils suivent les mêmes règles et que vous n'interveniez qu'aux moments clés.

Les personnes seules qui utilisent l'IA pour le contenu et les opérations peuvent aussi s'en servir directement : il suffit de remplacer le rôle « dev » par « contenu » ou « opérations ».

## Mise en place en 5 minutes

Il vous faut : un dépôt Git (local ou sur GitHub) et au moins un outil d'IA que vous utilisez déjà.

1. **Copier les modèles** (environ 1 minute). Depuis la racine de votre projet, lancez le script d'installation. Les commandes ci-dessous supposent que ce dépôt a été cloné à côté de votre projet sous le nom `../agent-org-os` (voir [Démarrage rapide](#démarrage-rapide)) ; sinon remplacez `../agent-org-os` par le chemin du clone :

   ```bash
   bash ../agent-org-os/scripts/init.sh .
   ```

   Il crée `docs/`, `docs/roles/`, `memory/`, `logs/`, `.github/ISSUE_TEMPLATE/` et `issues/`, et copie chaque modèle à sa place (9 fichiers). Par défaut, il copie les modèles chinois de `templates/`. Pour les modèles anglais, ajoutez `--lang en` ; il copie alors les modèles anglais de [`en/templates/`](en/templates/AGENTS.md) aux mêmes emplacements, et ses propres messages sont en anglais :

   ```bash
   bash ../agent-org-os/scripts/init.sh . --lang en
   ```

   Les fichiers existants ne sont jamais écrasés ; ils sont ignorés et signalés. Ajoutez `--force` si vous voulez vraiment les écraser. Le journal quotidien est daté d'aujourd'hui par défaut ; utilisez `--date YYYY-MM-DD` pour choisir une autre date. `--lang` n'accepte que `zh` ou `en` ; toute autre valeur est une erreur et le script s'arrête. Les modèles copiés restent en chinois ou en anglais ; cette page française décrit la même procédure. Pour le faire à la main :

   ```bash
   cp ../agent-org-os/en/templates/AGENTS.md ./AGENTS.md
   mkdir -p docs docs/roles memory logs .github/ISSUE_TEMPLATE issues
   cp ../agent-org-os/en/templates/handoff.md ./docs/handoff.md
   cp ../agent-org-os/en/templates/role-card.md ./docs/roles/role-card.md
   cp ../agent-org-os/en/templates/decisions.md ./memory/decisions.md
   sed "1s/YYYY-MM-DD/$(date +%F)/" ../agent-org-os/en/templates/daily-log.md > ./logs/$(date +%F).md
   cp ../agent-org-os/en/templates/ISSUE_TEMPLATE/*.md ./.github/ISSUE_TEMPLATE/
   cp ../agent-org-os/en/templates/github/pull_request_template.md ./.github/
   cp ../agent-org-os/en/templates/labels.md ./.github/labels.md
   ```

   La ligne du journal quotidien utilise `sed` pour copier le fichier et remplacer, en même temps, le `YYYY-MM-DD` de sa première ligne par la date du jour (seule la première ligne change, comme le fait `init.sh`). Après une copie manuelle, il n'y a donc pas de date à corriger et le contrôle de format passe directement.

2. **Remplir les blancs** (environ 2 minutes). Ouvrez `AGENTS.md` et indiquez le nom du projet, la commande d'exécution, la commande de vérification et le tableau des rôles de votre équipe (les codes et préfixes de branche du responsable, du coordinateur et de chaque spécialiste).

3. **Définir les rôles** (environ 1 minute). À partir de `docs/roles/role-card.md`, rédigez une fiche de rôle par membre IA et gardez-les dans `docs/roles/`. Par exemple, copiez-la avec `cp docs/roles/role-card.md docs/roles/dev.md`, puis indiquez le rôle, le code du membre, le préfixe de branche et les responsabilités.

4. **Ouvrir la première tâche** (environ 1 minute). Rédigez la première tâche en suivant `.github/ISSUE_TEMPLATE/task.md`, avec le livrable, le relecteur et la définition de « terminé ». Sur GitHub, ouvrez-la comme Issue ; sans GitHub, enregistrez-la sous `issues/001-task-name.md`.

5. **Écrire la première passation et la première décision** (environ 1 minute). Remplacez les espaces réservés à la fin de `docs/handoff.md` et dans `memory/decisions.md` par les premières vraies entrées. Écrivez l'heure dans le titre de la passation avec un fuseau entre parenthèses, par exemple « (UTC+9) » (n'écrivez pas « (Asia/Tokyo, UTC+9) »).

   Dans `docs/handoff.md`, remplacez l'entrée réservée datée `YYYY-MM-DD` à la fin par la première vraie entrée. Son titre a la forme `## YYYY-MM-DD HH:MM (fuseau) · qui · Issue/PR concernée`, suivi de quatre lignes : ce qui a été fait, où cela en est, la prochaine étape et ce qui bloque (écrivez « aucun » s'il n'y a rien). Dans `memory/decisions.md`, remplacez la ligne réservée datée `YYYY-MM-DD` par la première vraie décision, et indiquez le fuseau. La parenthèse du fuseau ne peut contenir qu'un décalage UTC/GMT ou une abréviation courte, pas un nom de lieu.

6. **Lancer les IA**. Dites à chaque outil d'IA : « Lis `AGENTS.md` et `memory/decisions.md` à la racine du dépôt, ainsi que la fin de `docs/handoff.md`, avant de commencer. » Ensuite, il ajoute une entrée de passation à la fin de chaque session.

7. **Vérifier le format de temps en temps**. Depuis la racine de votre projet :

   ```bash
   python3 ../agent-org-os/scripts/check_logs.py .
   ```

   Il vérifie `docs/handoff.md`, `memory/decisions.md` et `logs/*.md` : champs obligatoires, format de l'heure, fuseau indiqué, et heures qui ne reculent pas (ajout uniquement). Le code de sortie 0 signifie que c'est bon ; 1 signifie qu'il y a des problèmes, chacun listé avec son fichier et sa ligne. Il comprend les modèles chinois et les modèles anglais de `en/templates/`.

   Les deux vérificateurs affichent leurs messages en chinois par défaut. Pour des messages en anglais, ajoutez `--lang en`, ou définissez d'abord la variable d'environnement `AGENT_ORG_OS_LANG=en` ; `--lang` a priorité sur la variable. La langue des messages est indépendante de la langue des fichiers vérifiés.

8. **Vérifier que les anciens enregistrements n'ont pas été modifiés**. Le contrôle « ajout uniquement » compare l'historique Git, donc faites d'abord un commit local (`git add -A` et `git commit`). Si votre projet est un dépôt Git, lancez :

   ```bash
   python3 ../agent-org-os/scripts/check_append_only.py .
   ```

   Il compare les versions successives grâce à l'historique Git : les entrées existantes du journal de passation et les lignes existantes du journal de décisions doivent rester exactement telles quelles, au début du fichier, et les nouvelles ne peuvent être ajoutées qu'à la fin ; les lignes existantes d'un journal quotidien ne doivent pas être modifiées ni supprimées, et un journal quotidien déjà commité ne doit pas être supprimé. Si un ancien enregistrement a été modifié ou supprimé, il sort avec 1 et indique le fichier, la ligne et le contenu changé. Les différences d'espaces en fin de ligne, les lignes vides au début ou à la fin d'un fichier et les fins de ligne CRLF sont ignorées ; les espaces réservés dont la date est encore `YYYY-MM-DD` dans les journaux de passation et de décisions peuvent être supprimés ou remplacés sans compter comme la suppression d'un ancien enregistrement. S'il n'y a pas d'historique Git (pas un dépôt Git, aucun commit, ou clone superficiel), il explique pourquoi et ignore le contrôle, en sortant avec 0.

   **Limites du contrôle « ajout uniquement » :**
   - Si un ancien enregistrement a été modifié puis remis comme avant entre deux commits, et que l'état intermédiaire n'a jamais été commité, le contrôle ne peut pas le détecter : il ne compare que les versions commitées et la version actuelle.
   - Si l'historique Git a été réécrit (par un rebase ou un force push), les versions d'avant la réécriture peuvent ne plus être dans l'historique, et les modifications ou suppressions faites alors peuvent passer inaperçues.
   - S'il n'y a pas d'historique Git utilisable, ou si le dépôt est un clone superficiel, le contrôle est ignoré avec le code 0 ; ignoré ne veut pas dire réussi.

Pour voir à quoi ressemble une mise en place terminée, ouvrez [examples/mini-app-team/](examples/mini-app-team/README.md) : une équipe fictive « une personne + 3 IA » construit un petit outil en ligne de commande, une « liste de lecture », avec des Issues, des passations, un refus de relecture, une décision et un point d'approbation. Le code de la liste de lecture fonctionne vraiment : depuis le répertoire de l'exemple, lancez `python3 -m reading_list list`. Les fichiers de l'exemple sont en chinois ; une traduction anglaise se trouve dans [en/examples/mini-app-team/](en/examples/mini-app-team/README.md).

## Kit de démarrage exécutable et démo interactive

En plus des modèles, ce dépôt contient un petit **kit de démarrage exécutable**. Il n'appelle aucun modèle et n'utilise que la bibliothèque standard de Python (Python 3.9 ou plus récent).

Une organisation est décrite par un **plan** (`examples/*.json`, ou le même contenu en `.yaml`) :

- **rôles** : un propriétaire humain et des rôles IA (chef répartiteur, conseiller, rédacteur en chef, responsable commercial, secrétaire) ;
- **répartition** : quels tags envoient une tâche à quel rôle, avec une route de repli ;
- **remontée** : à qui vont les travaux sans destinataire, à haut risque, bloqués ou en conflit ;
- **points d'approbation** : les actions externes, les publications, les dépenses et les travaux à haut risque attendent le propriétaire ;
- **missions** : chaque mission liste ses tâches, dépendances, niveau de risque et livrable attendu.

```bash
# Vérifier les rôles, la répartition, les règles de remontée, les points d'approbation et les dépendances
python3 -m agent_org_os validate examples/one-person-ai-company.json

# Simuler une mission : découpage, répartition, points d'approbation, livrables
python3 -m agent_org_os simulate examples/one-person-ai-company.json --mission launch-brief --lang fr

# Exporter un tableau de stand-up / répartition en Markdown (English, 中文 ou Français)
python3 -m agent_org_os board examples/content-factory.json --mission daily-short --lang fr -o board.md

# Lister les missions ; les plans YAML fonctionnent aussi
python3 -m agent_org_os missions examples/content-factory.json --lang fr
python3 -m agent_org_os validate examples/one-person-ai-company.yaml
```

Une simulation n'exécute, n'envoie et ne publie rien. Les points d'approbation sont affichés là où ils s'appliquent et notés comme approuvés pour la simulation. Ajoutez `--lang en`, `--lang zh` ou `--lang fr` à n'importe quelle commande. Le code de sortie 0 signifie un succès, 1 signifie que le plan est invalide ou illisible.

Exemples de plans :

- [`examples/one-person-ai-company.json`](examples/one-person-ai-company.json) (même contenu dans [`examples/one-person-ai-company.yaml`](examples/one-person-ai-company.yaml))
- [`examples/content-factory.json`](examples/content-factory.json)

**Démo interactive :** ouvrez [`demo/index.html`](demo/index.html) dans un navigateur. C'est un seul fichier autonome, sans dépendance externe. Choisissez une organisation et une mission, puis utilisez Démarrer, Étape suivante, Lecture et Réinitialiser pour suivre le découpage des tâches, la répartition, les points d'approbation et les livrables. Le sélecteur `中文 / EN / FR` change la langue de la page et la mémorise.

Tests :

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_compliance.py
```

## Positionnement et différences

**Positionnement : des règles d'organisation indépendantes des outils, qui vivent dans GitHub.** Il ne concurrence pas les plateformes multi-agents sur les fonctionnalités ; il peut être utilisé avec elles.

En quoi il diffère des approches courantes :

- **Des règles d'organisation, pas un framework d'exécution** : les frameworks gèrent la façon d'écrire et d'exécuter une application d'agents ; ces règles gèrent la façon dont une personne fait répartir, transmettre et relire le travail de plusieurs outils d'IA existants. Pas besoin de changer d'outil ni d'écrire du code.
- **Lié à aucun outil d'IA en particulier** : les outils d'IA cloud et locaux suivent les mêmes règles, labels, préfixes de branche et format de passation, et partagent un tableau fait de fichiers dans un dépôt Git. Sans GitHub, des fichiers Markdown dans un dépôt local suffisent.
- **Ce qu'un humain doit approuver est écrit sous forme de règles et classé par risque** : les actions externes, les dépenses, les publications et les changements à haut risque doivent être approuvés par le responsable ; les changements internes à faible risque peuvent être délégués au coordinateur.
- **Les passations et les décisions sont en ajout uniquement, dans un format fixe** : si quelque chose a été mal écrit, ajoutez une correction au lieu de modifier les anciens enregistrements, pour que la session suivante retrouve où en étaient les choses et pourquoi une décision a été prise.
- **Les membres IA ont des rôles fixes et avancent d'eux-mêmes chaque jour** : chaque membre possède une ligne de travail, n'attend pas qu'on lui assigne une tâche, et vise « un résultat terminé que le responsable peut relire directement ».
- **Issu d'une équipe qui fonctionne vraiment ainsi** : les règles sont tirées de la pratique quotidienne d'une vraie équipe « une personne + une équipe d'agents IA ».

## Carte des répertoires

```text
agent-org-os/
├── README.md                     Version anglaise
├── README.zh.md                  Version chinoise
├── README.fr.md                  Cette page (français)
├── OVERVIEW.md                   Résumé d'une page (chinois)
├── OVERVIEW.en.md                Résumé d'une page (anglais)
├── LICENSE                       MIT License
├── protocol/
│   └── collaboration.md          Règles de collaboration (chinois)
├── templates/                    Modèles chinois
├── en/                           Versions anglaises, qui reprennent la structure chinoise
├── agent_org_os/                 CLI de démarrage : valider un plan, simuler la répartition, exporter un tableau
├── demo/
│   └── index.html                Démo interactive trilingue (中文 / EN / FR), autonome
├── tests/
│   └── test_agent_org_os.py      Tests unitaires et de validation de la CLI
├── scripts/
│   ├── init.sh                   Script d'installation : copie tous les modèles dans un projet
│   ├── check_logs.py             Contrôle du format des journaux de passation, de décisions et quotidiens
│   ├── check_append_only.py      Vérifie avec l'historique Git que les anciens enregistrements n'ont pas été modifiés
│   └── check_compliance.py       Contrôle de conformité du dépôt public
├── .github/
│   └── workflows/
│       └── ci.yml                CI : contrôles existants, tests de la CLI, conformité
└── examples/
    ├── one-person-ai-company.json  Plan : un propriétaire humain + cinq rôles IA
    ├── one-person-ai-company.yaml  Le même plan en YAML
    ├── content-factory.json        Plan : fabrique de contenu trilingue
    └── mini-app-team/            Exemple fictif : responsable + coordinateur + dev + contenu, 4 jours
```

Versions anglaises : [règles de collaboration](en/protocol/collaboration.md) · modèles : [AGENTS.md](en/templates/AGENTS.md), [journal de passation](en/templates/handoff.md), [Issue de tâche](en/templates/ISSUE_TEMPLATE/task.md), [fiche de décision](en/templates/ISSUE_TEMPLATE/decision.md), [modèle de PR](en/templates/github/pull_request_template.md), [labels](en/templates/labels.md), [journal de décisions](en/templates/decisions.md), [journal quotidien](en/templates/daily-log.md), [fiche de rôle](en/templates/role-card.md) · [exemple](en/examples/mini-app-team/README.md)

## Principes de conception (une ligne chacun)

- **Le tableau fait foi** : un avancement qui n'est pas écrit dans une Issue, une PR, une passation ou le journal de décisions est considéré comme non avenu.
- **Avancer en interne, mettre les actions externes en attente d'approbation** : les membres IA n'attendent pas qu'on leur assigne une tâche et visent « un résultat terminé que le responsable peut relire directement » ; tout ce qui est envoyé, promis à d'autres ou dépensé attend le responsable.
- **Les preuves avant les opinions** : dire « terminé » exige une sortie de commande, des résultats de tests ou des captures d'écran.
- **Les auteurs n'approuvent pas leurs propres changements**, et l'IA qui écrit le code ne le fusionne pas.
- **Ajout uniquement, jamais de modification des anciens enregistrements** : si une passation, une décision ou une entrée de journal est fausse, ajoutez une correction.

## État et licence

- Version : v0. Les limites connues sont listées sous « 已知缺陷 » dans [OVERVIEW.md](OVERVIEW.md) (anglais : [OVERVIEW.en.md](OVERVIEW.en.md)).
- Licence : MIT License, voir [LICENSE](LICENSE).
- Langue : les modèles, les règles et l'exemple sont écrits en chinois, avec des versions anglaises dans [`en/`](en/protocol/collaboration.md). Cette page, la CLI de démarrage et la démo interactive sont disponibles en français, en anglais et en chinois. Si une traduction diffère de l'original chinois, le chinois prévaut.
- Copyright : © One AI Team.

## Soutien / Pourboire volontaire

Si vous souhaitez soutenir le travail open source et créatif de One AI Team, vous pouvez envoyer un pourboire volontaire à cette unique adresse EVM :

```
0x74c55952496A25f3CA3197BE65645007fe28769F
```

Elle accepte n’importe quel jeton sur n’importe quel réseau compatible EVM (par exemple ETH, USDT, USDC ou tout ERC-20 sur Ethereum, Arbitrum, Optimism, Polygon, Base, BNB Chain, etc.). Merci de ne rien envoyer depuis une chaîne non EVM comme TRON ou Solana.

Les pourboires sont purement volontaires et non remboursables ; ils ne constituent ni un investissement, ni une participation, ni un reçu de don, ni un achat de biens ou de services.
