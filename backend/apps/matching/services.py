"""
SHAREWAY — apps/matching/services.py
═══════════════════════════════════════════════════════════════
Algorithme de matching conducteur ↔ passager

Étape 1 — Filtre géographique (Haversine)
  Distance entre points de départ <= SEUIL_DISTANCE_KM
  Distance entre points d'arrivée <= SEUIL_DISTANCE_KM

Étape 2 — Filtre temporel
  |heure_conducteur - heure_passager| <= SEUIL_MINUTES

Étape 3 — Score de pertinence
  score = (1 - dist_norm) × POIDS_GEO + (1 - temps_norm) × POIDS_TEMPS

Seuils configurables :
  SEUIL_DISTANCE_KM  = 2.0 km
  SEUIL_MINUTES      = 30 minutes
  POIDS_GEO          = 0.60
  POIDS_TEMPS        = 0.40
═══════════════════════════════════════════════════════════════
"""
import math
from datetime import datetime, timedelta
from .models import Matching
from apps.trajets.models import Trajet

# ── Paramètres ────────────────────────────────────────────────
SEUIL_DISTANCE_KM = 2.0
SEUIL_MINUTES     = 30
POIDS_GEO         = 0.60
POIDS_TEMPS       = 0.40


# ── Formule de Haversine ──────────────────────────────────────
def haversine(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Calcule la distance orthodromique (à vol d'oiseau) entre deux
    coordonnées GPS, en kilomètres.
    """
    R = 6371.0  # Rayon de la Terre en km
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi       = math.radians(lat2 - lat1)
    dlambda    = math.radians(lng2 - lng1)

    a = (math.sin(dphi / 2) ** 2
         + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


# ── Différence horaire en minutes ─────────────────────────────
def ecart_minutes(t1, t2) -> float:
    """Retourne la valeur absolue de l'écart entre deux objets time, en min."""
    dt1 = datetime.combine(datetime.today(), t1)
    dt2 = datetime.combine(datetime.today(), t2)
    return abs((dt2 - dt1).total_seconds()) / 60


# ── Score de pertinence (0-100) ───────────────────────────────
def calculer_score(dist_depart: float, dist_arrivee: float, ecart_min: float) -> float:
    """
    dist_depart  : distance entre points de départ (km)
    dist_arrivee : distance entre points d'arrivée (km)
    ecart_min    : écart horaire (minutes)
    Retour       : score entre 0 et 100 (arrondi à 2 décimales)
    """
    dist_moy   = (dist_depart + dist_arrivee) / 2
    dist_norm  = min(dist_moy / SEUIL_DISTANCE_KM, 1.0)
    temps_norm = min(ecart_min / SEUIL_MINUTES,   1.0)

    score = ((1 - dist_norm) * POIDS_GEO + (1 - temps_norm) * POIDS_TEMPS) * 100
    return round(score, 2)


# ── Matching pour un trajet donné ─────────────────────────────
def calculer_matchings_pour_trajet(trajet: Trajet) -> list:
    """
    Calcule et persiste les matchings pour un trajet nouvellement publié.
    - Si trajet est une OFFRE  → cherche des DEMANDES compatibles
    - Si trajet est une DEMANDE → cherche des OFFRES compatibles
    Retourne la liste des objets Matching créés.
    """
    type_oppose = 'demande' if trajet.type_trajet == 'offre' else 'offre'

    candidats = Trajet.objects.filter(
        type_trajet=type_oppose,
        statut='actif',
        date_trajet=trajet.date_trajet,
    ).exclude(utilisateur=trajet.utilisateur)

    matchings_crees = []

    for candidat in candidats:
        # ── Filtre géographique ──────────────────────────────
        dist_dep = haversine(
            trajet.lat_depart,   trajet.lng_depart,
            candidat.lat_depart, candidat.lng_depart,
        )
        if dist_dep > SEUIL_DISTANCE_KM:
            continue

        dist_arr = haversine(
            trajet.lat_arrivee,   trajet.lng_arrivee,
            candidat.lat_arrivee, candidat.lng_arrivee,
        )
        if dist_arr > SEUIL_DISTANCE_KM:
            continue

        # ── Filtre temporel ───────────────────────────────────
        ecart = ecart_minutes(trajet.heure_depart, candidat.heure_depart)
        if ecart > SEUIL_MINUTES:
            continue

        # ── Score ─────────────────────────────────────────────
        score = calculer_score(dist_dep, dist_arr, ecart)

        # ── Détermine offre / demande ─────────────────────────
        if trajet.type_trajet == 'offre':
            trajet_conducteur, trajet_passager = trajet, candidat
        else:
            trajet_conducteur, trajet_passager = candidat, trajet

        # ── Persistance (éviter les doublons) ─────────────────
        matching, created = Matching.objects.get_or_create(
            trajet_conducteur=trajet_conducteur,
            trajet_passager=trajet_passager,
            defaults={'score': score, 'statut': 'propose'},
        )
        if not created and matching.score < score:
            matching.score = score
            matching.save()

        if created:
            matchings_crees.append(matching)
            # Notifier les deux utilisateurs
            _notifier_match(matching)

    return matchings_crees


# ── Notification suite à un match ─────────────────────────────
def _notifier_match(matching: Matching):
    """Crée une notification pour les deux parties du match."""
    from apps.notifications.models import Notification

    conducteur = matching.trajet_conducteur.utilisateur
    passager   = matching.trajet_passager.utilisateur
    score      = matching.score

    Notification.objects.create(
        utilisateur=conducteur,
        type_notif='match',
        contenu=f"Nouveau match trouvé avec {passager.nom_complet} ! Score : {score}%",
        lien=f"/api/matching/{matching.id}/",
    )
    Notification.objects.create(
        utilisateur=passager,
        type_notif='match',
        contenu=f"Nouveau match trouvé avec {conducteur.nom_complet} ! Score : {score}%",
        lien=f"/api/matching/{matching.id}/",
    )
