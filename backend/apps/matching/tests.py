"""
SHAREWAY — apps/matching/tests.py
Tests unitaires de l'algorithme de matching (haversine + scoring)
Exécuter : pytest apps/matching/tests.py -v
"""
import pytest
from .services import haversine, ecart_minutes, calculer_score
from datetime import time


# ── Tests Haversine ────────────────────────────────────────────
class TestHaversine:

    def test_meme_point(self):
        """Distance d'un point à lui-même = 0."""
        assert haversine(6.3676, 2.4252, 6.3676, 2.4252) == pytest.approx(0.0, abs=1e-6)

    def test_cotonou_campus(self):
        """
        Distance approximative Cotonou Centre → Campus UAC Abomey-Calavi.
        Environ 11-13 km selon le point exact.
        """
        # Cotonou Centre (approx)
        lat1, lng1 = 6.3676, 2.4252
        # Campus IFRI UAC (approx)
        lat2, lng2 = 6.4069, 2.3356
        dist = haversine(lat1, lng1, lat2, lng2)
        assert 8 < dist < 16, f"Distance inattendue : {dist:.2f} km"

    def test_points_proches(self):
        """Deux points à ~500 m l'un de l'autre."""
        lat1, lng1 = 6.3676, 2.4252
        lat2, lng2 = 6.3720, 2.4252   # ~490 m vers le nord
        dist = haversine(lat1, lng1, lat2, lng2)
        assert 0.4 < dist < 0.6

    def test_points_eloignes(self):
        """Deux points à > 2 km = exclus du matching."""
        lat1, lng1 = 6.3676, 2.4252
        lat2, lng2 = 6.4200, 2.4252   # ~5.8 km vers le nord
        dist = haversine(lat1, lng1, lat2, lng2)
        assert dist > 2.0


# ── Tests écart temporel ───────────────────────────────────────
class TestEcartMinutes:

    def test_meme_heure(self):
        assert ecart_minutes(time(7, 30), time(7, 30)) == pytest.approx(0.0)

    def test_ecart_15_min(self):
        assert ecart_minutes(time(7, 30), time(7, 45)) == pytest.approx(15.0)

    def test_ecart_30_min(self):
        assert ecart_minutes(time(7, 0), time(7, 30)) == pytest.approx(30.0)

    def test_ecart_inverse(self):
        """L'écart est symétrique."""
        assert ecart_minutes(time(8, 0), time(7, 30)) == pytest.approx(30.0)

    def test_ecart_superieur_seuil(self):
        """Ecart de 45 min → dépasse le seuil de 30 min."""
        assert ecart_minutes(time(7, 0), time(7, 45)) > 30


# ── Tests scoring ──────────────────────────────────────────────
class TestCalculerScore:

    def test_match_parfait(self):
        """Même point de départ, même heure → score maximal (~100)."""
        score = calculer_score(dist_depart=0.0, dist_arrivee=0.0, ecart_min=0.0)
        assert score == pytest.approx(100.0)

    def test_match_mediocre(self):
        """Distance et écart aux limites des seuils → score ~0."""
        score = calculer_score(
            dist_depart=2.0,
            dist_arrivee=2.0,
            ecart_min=30.0,
        )
        assert score == pytest.approx(0.0, abs=1.0)

    def test_score_entre_0_et_100(self):
        """Le score est toujours dans [0, 100]."""
        for dist in [0.0, 1.0, 2.0, 3.0]:
            for ecart in [0, 15, 30, 60]:
                score = calculer_score(dist, dist, ecart)
                assert 0.0 <= score <= 100.0, f"Score hors bornes : {score}"

    def test_poids_geo_dominant(self):
        """Avec POIDS_GEO=0.6, la distance influence plus que l'heure."""
        score_geo_bon   = calculer_score(dist_depart=0.1, dist_arrivee=0.1, ecart_min=25.0)
        score_temps_bon = calculer_score(dist_depart=1.8, dist_arrivee=1.8, ecart_min=2.0)
        assert score_geo_bon > score_temps_bon

    def test_score_croissant_avec_proximite(self):
        """Plus les points sont proches, plus le score est élevé."""
        s1 = calculer_score(0.1, 0.1, 5.0)
        s2 = calculer_score(0.5, 0.5, 5.0)
        s3 = calculer_score(1.5, 1.5, 5.0)
        assert s1 > s2 > s3
