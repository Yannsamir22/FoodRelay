# Guide en français : comprendre l'application

> **Statut :** ce guide décrit l'application **telle qu'elle est conçue**. Rien n'est encore programmé. Toutes les données de ce guide sont **fictives**.

## 1. L'idée en une phrase
L'application est une **API** (un service que d'autres programmes appellent) qui aide une organisation de distribution alimentaire à savoir **ce qu'elle a en stock**, **à qui elle le promet**, **comment elle le livre** et **si les chiffres sont justes à la fin**.

## 2. Le problème résolu
Imaginons un entrepôt avec des sacs de riz. Avec un simple tableur :
- deux employés peuvent promettre **les mêmes sacs** à deux familles ;
- un lot proche de la date limite est oublié et **périme** ;
- après la livraison, personne ne peut dire **de quel lot** venait le colis.

L'application règle ces trois problèmes.

## 3. Les cinq acteurs
| Acteur | Ce qu'il fait |
|---|---|
| **Administrateur** | Crée les comptes, les entrepôts, les véhicules |
| **Gestionnaire d'entrepôt** | Enregistre les lots, approuve les commandes, réserve le stock, traite les retours |
| **Répartiteur (dispatcher)** | Prépare la livraison : estimation du trajet, choix du chauffeur et du véhicule |
| **Chauffeur** | Fait avancer la livraison et prouve la remise |
| **Client / bénéficiaire** | Passe commande et confirme la réception avec un code |

## 4. Les notions clés
- **Lot (batch)** : une quantité d'un produit, d'un fournisseur, avec **une date de péremption**.
- **FEFO** (*First Expired, First Out*) : on sort **d'abord ce qui périme le plus tôt**.
- **En stock / réservé / disponible** : *disponible = en stock − réservé*. Un lot périmé n'est jamais disponible.
- **Journal des mouvements** : chaque changement de stock est écrit **une fois pour toutes** (on n'efface jamais). C'est la mémoire de l'application.

## 5. Une histoire complète (exemple fictif)
**Contexte.** L'entrepôt « Entrepôt Central Démo » a deux lots de *Riz, sac de 25 kg* :

| Lot | Quantité | Péremption |
|---|---|---|
| LOT-A | 5 sacs | 28 février 2027 |
| LOT-B | 10 sacs | 30 juin 2027 |

**Étape 1 — La commande.** Awa (cliente fictive du « Centre communautaire A ») commande **8 sacs**. La commande est en attente : **aucun stock n'est encore réservé**. (`POST /orders`)

**Étape 2 — L'approbation.** Le gestionnaire vérifie et approuve. (`POST /orders/{id}/approve`)

**Étape 3 — La réservation FEFO.** Le gestionnaire lance l'allocation (`POST /orders/{id}/allocate`). Le système prend **5 sacs du LOT-A** (il périme en premier) puis **3 sacs du LOT-B**. Tout se passe dans **une seule transaction** : soit tout est réservé, soit rien.
> *Si Awa avait demandé 20 sacs*, il n'y a que 15 disponibles : l'API répond **409 INSUFFICIENT_STOCK** et indique le manque (5 sacs). Rien n'est réservé.

*Et si deux gestionnaires cliquent en même temps ?* La base de données **verrouille les lots** : le deuxième doit attendre, voit le stock déjà réservé et reçoit un refus propre. Le stock ne peut jamais être promis deux fois.

**Étape 4 — Le trajet.** Le répartiteur demande une estimation (`POST /deliveries/routes/estimate`). L'application interroge **Google Routes** avec deux coordonnées fictives et reçoit, par exemple, **5 400 m** et **960 s** (16 minutes de conduite estimée).
> *Si Google ne répond pas* : l'application répond « **UNAVAILABLE** » avec des valeurs vides. **Elle n'invente jamais une heure d'arrivée.** Le répartiteur fixe lui-même l'horaire.

**Étape 5 — L'affectation.** Le répartiteur choisit un chauffeur libre et un véhicule libre (`POST /deliveries`). La livraison est **PLANIFIÉE**.

**Étape 6 — Le départ.** Au chargement, la livraison passe à **DISPATCHED** : le stock **quitte physiquement** l'entrepôt (réservé et en stock diminuent de 8).

**Étape 7 — Le résumé intelligent (Gemini).** Le gestionnaire demande un résumé (`POST /insights/ai/summary`). Voici le principe, important à comprendre :
1. L'application **calcule elle-même** les chiffres (par exemple : disponible = 7 sacs).
2. Elle envoie à **Gemini** seulement ces faits, sans nom de client ni adresse.
3. Gemini écrit un texte avec des **repères** comme `{{F1}}` à la place des nombres.
4. L'application **remplace** les repères par les vrais chiffres de sa base.

Si Gemini écrit un nombre de lui-même (« 500 sacs »), le texte est **rejeté**. Si Gemini est en panne, une **version simple, écrite par l'application**, est renvoyée (`source: FALLBACK`). Gemini ne peut **jamais** modifier le stock.

**Étape 8 — La remise.** Le chauffeur passe à *IN_TRANSIT* puis *ARRIVED*. Awa consulte son **code de remise** (`GET /deliveries/{id}/handoff-code`), par exemple *482913* (fictif), et le donne au chauffeur. Le chauffeur envoie la preuve (`POST /deliveries/{id}/proof`) avec le code et les quantités. Un chauffeur **non affecté** à cette livraison est refusé. Après 5 mauvais codes, la preuve est bloquée.

**Étape 9 — Les retours.** Sur 8 sacs, Awa en **accepte 6** et en **refuse 2** (emballage déchiré). La livraison devient *PARTIALLY_DELIVERED*. Les 2 sacs reviennent à l'entrepôt : le gestionnaire les enregistre. Ils sont **mis de côté** (en quarantaine) : **ils ne redeviennent pas disponibles automatiquement**. Après inspection, le gestionnaire choisit *remettre en stock* (si le lot n'est pas périmé) ou *détruire*.

**Étape 10 — Le rapprochement.** Le rapport de réconciliation (`GET /reports/reconciliation`) affiche :

| Expédié | Livré | Refusé | Retourné | Perdu | Restant dû |
|---|---|---|---|---|---|
| 8 | 6 | 2 | 2 | 0 | 0 |

Il vérifie aussi que les compteurs de chaque lot **correspondent au journal**. Un écart est signalé, jamais corrigé en silence.

## 6. Ce que l'application ne fait pas
Pas de suivi GPS en temps réel, pas d'heure d'arrivée promise, pas de paiement, pas d'écran (on utilise Swagger UI), pas de prévision statistique : « insights » signifie ici des **résumés de données enregistrées**.

## 7. Comment le code sera organisé
Une seule application **FastAPI** en modules (authentification, catalogue, stock, commandes, livraisons, résumés, rapports) et une base **PostgreSQL**. Les appels à Google et Gemini passent par des « adaptateurs » séparés, avec des délais courts, peu de nouvelles tentatives et une solution de secours.

## 8. Petit lexique
| Terme | Signification |
|---|---|
| API REST | Service web qu'on appelle avec des requêtes HTTP (GET, POST, PATCH) |
| JWT | Jeton signé qui prouve qui vous êtes |
| RBAC | Droits selon le rôle |
| Transaction | Ensemble d'opérations toutes réussies ou toutes annulées |
| Verrou de ligne | Blocage temporaire d'une ligne de la base pour éviter les conflits |
| Fallback | Solution de secours quand un service externe échoue |

## 9. Où lire la suite
Voir le [README](README.md) pour l'ordre de lecture ; les 12 documents détaillent chaque partie en anglais.
