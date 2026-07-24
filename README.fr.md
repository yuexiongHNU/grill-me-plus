# Grill Me Plus

> Un interrogatoire conscient des branches, équilibrant couverture et profondeur.

[![CI](https://github.com/yuexiongHNU/grill-me-plus/actions/workflows/ci.yml/badge.svg)](https://github.com/yuexiongHNU/grill-me-plus/actions/workflows/ci.yml)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Grill Me Plus met un plan à l'épreuve sans laisser une réponse intéressante
accaparer tout l'entretien.** Il conserve une carte visible des questions
principales, identifie la source de chaque relance et utilise un seuil de clarté
évalué par le LLM pour décider si une nouvelle relance est réellement utile.

[English](README.md) · [简体中文](README.zh-CN.md) ·
[日本語](README.ja.md) · [Français](README.fr.md)

[Skill](skills/grill-me-plus/SKILL.md) · [Conception](docs/design.md) ·
[Compatibilité](docs/compatibility.md) · [Cas comportementaux](evals/cases.json)

> **Cas d'usage privilégié :** les propositions vastes ou évolutives qu'un
> utilisateur examine avec un Agent au fil de plusieurs échanges. La carte
> stable permet de conserver le périmètre, les décisions et les risques non
> résolus. Pour une petite question ponctuelle, une critique directe est
> généralement plus rapide.

## L'innovation principale

**Une carte, deux files, un seuil de clarté.**

| Mécanisme | Ce que l'utilisateur voit | Pourquoi c'est utile |
|---|---|---|
| Carte principale | `Q1`, `Q2`, ... | Les dimensions importantes ne disparaissent pas dans une digression |
| Branches traçables | `Q2.F1 · 1/4` | Chaque relance indique sa source et l'utilisation du plafond |
| Arrêt adaptatif | `clair après 1/4` | Le LLM s'arrête dès que la décision est claire |
| Plafond utilisateur | `max follow-ups 4` | L'utilisateur contrôle le maximum, pas une boucle invisible |
| Points de couverture | `3/7 principales · 1 en attente` | La couverture, la profondeur et les risques restent visibles |

Le maximum de relances est un **plafond, jamais un quota**. Une branche configurée
pour quatre relances peut en utiliser zéro, une ou quatre. Chaque relance
supplémentaire doit répondre à une ambiguïté susceptible de modifier réellement
la décision suivante.

## Déroulement de l'entretien

```mermaid
flowchart TD
    A["Construire la carte Q1..Qn"] --> B["Poser la prochaine question principale Qk"]
    B --> C["L'utilisateur répond"]
    C --> D{"Une ambiguïté importante subsiste ?"}
    D -- "Non" --> E["Marquer Qk comme claire et revenir au fil principal"]
    D -- "Oui" --> F{"Relances utilisées sous le plafond utilisateur ?"}
    F -- "Oui" --> G["Poser Qk.Fx et afficher utilisé/plafond"]
    G --> C
    F -- "Non" --> H["Mettre en attente le risque et l'hypothèse provisoire"]
    E --> I{"Reste-t-il des questions principales ?"}
    H --> I
    I -- "Oui" --> B
    I -- "Non" --> J["Revoir les branches en attente les plus risquées"]
    J --> K["Résumer la couverture et demander confirmation"]
    K --> L["S'arrêter sans implémenter"]
```

Le seuil de clarté vérifie si deux interprétations plausibles changeraient la
recommandation, si une décision manque encore, si une question suivante est
bloquée ou si un risque majeur n'est ni traité ni accepté. Si aucune condition
ne s'applique, la branche est terminée.

## Exemple : le plafond n'est pas consommé automatiquement

```text
$grill-me-plus Testez rigoureusement mon plan de lancement.
Maximum 4 relances par question principale. N'implémentez rien pour l'instant.

[Main Q2/6 · Périmètre]
Quels parcours sont explicitement exclus de la première version ?
Réponse recommandée : exclure l'administration et l'intégration des partenaires.

Utilisateur : l'administration est exclue, mais les partenaires pourraient rester.

[Follow-up Q2.F1 · from Q2 · 1/4]
Inclure les partenaires modifierait-il la date ou imposerait-il une autre validation ?
Réponse recommandée : les exclure du pilote et les valider séparément.

Utilisateur : oui, une autre validation est nécessaire, donc ils sont exclus.

Branche Q2 : claire après 1/4 relance ; retour au fil principal.

[Main Q3/6 · Modes d'échec]
...
```

Le plafond est de quatre, mais une seule relance a été nécessaire. Les trois
restantes ne sont pas utilisées puisque la décision est déjà claire.

## Comparaison avec une exploration sans limite

```text
Profondeur sans limite :
Q1 -> Q1.F1 -> Q1.F2 -> Q1.F3 -> ... -> la carte initiale disparaît

Grill Me Plus :
Q1 -> seuil de clarté -> Q1.F1 si nécessaire -> clair/en attente -> Q2 -> Q3 -> couverture
```

Ce n'est pas une recherche purement en largeur. C'est une **profondeur adaptative
et plafonnée dans une boucle donnant la priorité à la couverture**.

## Installation

```sh
npx skills add yuexiongHNU/grill-me-plus --skill grill-me-plus -g
```

Invocation explicite :

```text
$grill-me-plus Testez cette architecture.
Maximum 3 relances par branche. Ne l'implémentez pas encore.
```

Le nom distinct `grill-me-plus` lui permet de coexister avec le Skill
`grill-me` d'origine.

## Configuration des relances

| Instruction utilisateur | Effet |
|---|---|
| `max follow-ups 4` | Définit le plafond de session pour chaque branche principale |
| `Q3 max follow-ups 6` | Remplace le plafond uniquement pour Q3 |
| `max follow-ups 0` | Désactive les relances déclenchées par les réponses |
| `go deeper on Q3` | Approfondit Q3 dans la limite restante |
| `return to the main line` | Met la branche en attente et reprend le fil principal |

Sans réglage utilisateur, le modèle choisit et annonce un plafond initial entre
`1-5` selon la complexité et le risque ; `3` est recommandé pour un entretien
ordinaire. L'utilisateur peut le modifier à tout moment.

## Compatibilité entre agents

| Hôte | Invocation explicite | État actuel |
|---|---|---|
| Codex | `$grill-me-plus` | Contrat testé ; le comportement dépend encore du modèle |
| Claude Code | `/grill-me-plus` | Format compatible ; validation d'exécution en attente |
| Cursor | `/grill-me-plus` | Format compatible ; validation d'exécution en attente |
| WorkBuddy | `@skill:grill-me-plus` | Format du paquet compatible ; import et exécution à valider |
| Hermes Agent | `/grill-me-plus` | Format compatible ; validation d'exécution en attente |

Le contrat portable se trouve dans `SKILL.md` ; `agents/openai.yaml` est une
extension facultative pour l'interface Codex. Consultez la
[compatibilité entre agents](docs/compatibility.md) pour les commandes
d'installation, les définitions d'état et la liste de validation. Ici, Claude
signifie Claude Code, et non les applications Claude web ou desktop.

## Statut et compatibilité

Grill Me Plus est expérimental (`0.x`). Ses instructions Markdown suivent la
convention courante des dossiers Agent Skills. Les déclarations de compatibilité
distinguent le format portable des tests d'exécution propres à chaque hôte. Le
comportement dépend toujours du respect des instructions par l'agent et le
modèle hôtes.

Ce dépôt ne contient ni télémétrie, ni service réseau, ni dépendance d'exécution,
ni paquet publié.

## Projet dérivé indépendant

Grill Me Plus est un projet dérivé indépendant du workflow `grill-me` /
`grilling`, distribué sous licence MIT dans
[`mattpocock/skills`](https://github.com/mattpocock/skills). Il n'est ni affilié
au projet d'origine ni approuvé officiellement par celui-ci. La mention de droit
d'auteur d'origine est conservée dans [LICENSE](LICENSE) et [NOTICE](NOTICE).
