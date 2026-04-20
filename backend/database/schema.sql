-- ============================================================
-- SHAREWAY — IFRI_comotorage
-- Schéma de base de données MySQL / PostgreSQL
-- Fichier  : database/schema.sql
-- Auteur   : Équipe SHAREWAY — PIL1 2024-2025
-- ============================================================

-- ── Création et sélection de la base ────────────────────────
CREATE DATABASE IF NOT EXISTS shareway_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE shareway_db;

-- ── Désactiver les contraintes FK temporairement ─────────────
SET FOREIGN_KEY_CHECKS = 0;

-- ============================================================
-- TABLE : utilisateur
-- Modèle utilisateur personnalisé (AbstractBaseUser Django)
-- ============================================================
CREATE TABLE IF NOT EXISTS utilisateur (
    id                       BIGINT          NOT NULL AUTO_INCREMENT,
    -- Identité
    nom                      VARCHAR(100)    NOT NULL,
    prenom                   VARCHAR(100)    NOT NULL,
    email                    VARCHAR(254)    NOT NULL UNIQUE,
    telephone                VARCHAR(20)     NOT NULL UNIQUE,
    sexe                     CHAR(1)         NOT NULL DEFAULT ''
                                 COMMENT 'H=Homme F=Femme A=Autre',
    photo                    VARCHAR(255)    NULL
                                 COMMENT 'Chemin relatif dans MEDIA_ROOT/profils/',
    -- Authentification
    password                 VARCHAR(128)    NOT NULL
                                 COMMENT 'Hash bcrypt géré par Django',
    last_login               DATETIME(6)     NULL,
    -- Rôle
    role                     ENUM('passager','conducteur','les_deux')
                                 NOT NULL DEFAULT 'passager',
    -- Trajet habituel
    point_depart_habituel    VARCHAR(255)    NOT NULL DEFAULT '',
    latitude_depart          DOUBLE          NULL,
    longitude_depart         DOUBLE          NULL,
    horaire_depart_habituel  TIME            NULL,
    horaire_arrivee_habituel TIME            NULL,
    -- Permissions Django
    is_active                TINYINT(1)      NOT NULL DEFAULT 1,
    is_staff                 TINYINT(1)      NOT NULL DEFAULT 0,
    is_superuser             TINYINT(1)      NOT NULL DEFAULT 0,
    date_inscription         DATETIME(6)     NOT NULL,

    PRIMARY KEY (id),
    INDEX idx_utilisateur_email     (email),
    INDEX idx_utilisateur_telephone (telephone),
    INDEX idx_utilisateur_role      (role)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Comptes utilisateurs SHAREWAY';


-- ============================================================
-- TABLE : vehicule
-- Véhicule associé à un conducteur (1-à-1)
-- ============================================================
CREATE TABLE IF NOT EXISTS vehicule (
    id               BIGINT       NOT NULL AUTO_INCREMENT,
    utilisateur_id   BIGINT       NOT NULL UNIQUE,
    marque           VARCHAR(60)  NOT NULL,
    modele           VARCHAR(60)  NOT NULL,
    couleur          VARCHAR(40)  NOT NULL DEFAULT '',
    immatriculation  VARCHAR(20)  NOT NULL DEFAULT '',
    nb_places        SMALLINT     NOT NULL DEFAULT 3
                         COMMENT 'Places disponibles pour passagers',

    PRIMARY KEY (id),
    CONSTRAINT fk_vehicule_utilisateur
        FOREIGN KEY (utilisateur_id)
        REFERENCES utilisateur(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Véhicules des conducteurs';


-- ============================================================
-- TABLE : trajet
-- Offres et demandes de covoiturage
-- ============================================================
CREATE TABLE IF NOT EXISTS trajet (
    id               BIGINT        NOT NULL AUTO_INCREMENT,
    utilisateur_id   BIGINT        NOT NULL,
    type_trajet      ENUM('offre','demande')
                         NOT NULL COMMENT 'Offre (conducteur) ou Demande (passager)',
    -- Itinéraire
    point_depart     VARCHAR(255)  NOT NULL,
    point_arrivee    VARCHAR(255)  NOT NULL,
    lat_depart       DOUBLE        NOT NULL COMMENT 'Latitude du point de départ',
    lng_depart       DOUBLE        NOT NULL COMMENT 'Longitude du point de départ',
    lat_arrivee      DOUBLE        NOT NULL COMMENT 'Latitude du point d'arrivée',
    lng_arrivee      DOUBLE        NOT NULL COMMENT 'Longitude du point d'arrivée',
    -- Horaire
    heure_depart     TIME          NOT NULL,
    date_trajet      DATE          NOT NULL,
    -- Spécifique offre
    nb_places_dispo  SMALLINT      NOT NULL DEFAULT 1,
    -- Récurrence
    jours_semaine    VARCHAR(20)   NOT NULL DEFAULT ''
                         COMMENT 'Ex: 0,1,2,3,4 → Lun-Ven',
    commentaire      TEXT          NOT NULL DEFAULT '',
    statut           ENUM('actif','complet','annule','termine')
                         NOT NULL DEFAULT 'actif',
    date_creation    DATETIME(6)   NOT NULL,

    PRIMARY KEY (id),
    CONSTRAINT fk_trajet_utilisateur
        FOREIGN KEY (utilisateur_id)
        REFERENCES utilisateur(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    INDEX idx_trajet_utilisateur  (utilisateur_id),
    INDEX idx_trajet_type         (type_trajet),
    INDEX idx_trajet_date         (date_trajet),
    INDEX idx_trajet_statut       (statut),
    INDEX idx_trajet_geo_depart   (lat_depart, lng_depart),
    INDEX idx_trajet_heure        (heure_depart)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Offres et demandes de trajet';


-- ============================================================
-- TABLE : matching
-- Résultats de l'algorithme de mise en correspondance
-- ============================================================
CREATE TABLE IF NOT EXISTS matching (
    id                   BIGINT   NOT NULL AUTO_INCREMENT,
    trajet_conducteur_id BIGINT   NOT NULL COMMENT 'Trajet de type offre',
    trajet_passager_id   BIGINT   NOT NULL COMMENT 'Trajet de type demande',
    score                DOUBLE   NOT NULL COMMENT 'Score de pertinence 0-100',
    statut               ENUM('propose','accepte','refuse','annule')
                             NOT NULL DEFAULT 'propose',
    date_matching        DATETIME(6) NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_matching_paire (trajet_conducteur_id, trajet_passager_id),

    CONSTRAINT fk_matching_conducteur
        FOREIGN KEY (trajet_conducteur_id)
        REFERENCES trajet(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_matching_passager
        FOREIGN KEY (trajet_passager_id)
        REFERENCES trajet(id)
        ON DELETE CASCADE,

    INDEX idx_matching_score   (score DESC),
    INDEX idx_matching_statut  (statut)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Résultats de matching conducteur-passager';


-- ============================================================
-- TABLE : conversation
-- Fil de discussion lié à un matching accepté
-- ============================================================
CREATE TABLE IF NOT EXISTS conversation (
    id            BIGINT      NOT NULL AUTO_INCREMENT,
    matching_id   BIGINT      NULL UNIQUE,
    date_creation DATETIME(6) NOT NULL,

    PRIMARY KEY (id),
    CONSTRAINT fk_conversation_matching
        FOREIGN KEY (matching_id)
        REFERENCES matching(id)
        ON DELETE SET NULL
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Conversations entre participants';


-- ============================================================
-- TABLE : conversation_participants  (M2M auto Django)
-- ============================================================
CREATE TABLE IF NOT EXISTS conversation_participants (
    id               BIGINT NOT NULL AUTO_INCREMENT,
    conversation_id  BIGINT NOT NULL,
    utilisateur_id   BIGINT NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_conv_user (conversation_id, utilisateur_id),

    CONSTRAINT fk_cp_conversation
        FOREIGN KEY (conversation_id)
        REFERENCES conversation(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_cp_utilisateur
        FOREIGN KEY (utilisateur_id)
        REFERENCES utilisateur(id)
        ON DELETE CASCADE
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;


-- ============================================================
-- TABLE : message
-- Messages échangés dans une conversation
-- ============================================================
CREATE TABLE IF NOT EXISTS message (
    id               BIGINT      NOT NULL AUTO_INCREMENT,
    conversation_id  BIGINT      NOT NULL,
    expediteur_id    BIGINT      NOT NULL,
    contenu          TEXT        NOT NULL,
    horodatage       DATETIME(6) NOT NULL,
    lu               TINYINT(1)  NOT NULL DEFAULT 0,

    PRIMARY KEY (id),
    CONSTRAINT fk_message_conversation
        FOREIGN KEY (conversation_id)
        REFERENCES conversation(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_message_expediteur
        FOREIGN KEY (expediteur_id)
        REFERENCES utilisateur(id)
        ON DELETE CASCADE,

    INDEX idx_message_conversation (conversation_id),
    INDEX idx_message_horodatage   (horodatage),
    INDEX idx_message_lu           (lu)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Messages des conversations';


-- ============================================================
-- TABLE : notification
-- Notifications en temps réel pour chaque utilisateur
-- ============================================================
CREATE TABLE IF NOT EXISTS notification (
    id            BIGINT       NOT NULL AUTO_INCREMENT,
    utilisateur_id BIGINT      NOT NULL,
    type_notif    ENUM('match','message','trajet','systeme')
                      NOT NULL DEFAULT 'systeme',
    contenu       TEXT         NOT NULL,
    lien          VARCHAR(255) NOT NULL DEFAULT '',
    lu            TINYINT(1)   NOT NULL DEFAULT 0,
    date_creation DATETIME(6)  NOT NULL,

    PRIMARY KEY (id),
    CONSTRAINT fk_notification_utilisateur
        FOREIGN KEY (utilisateur_id)
        REFERENCES utilisateur(id)
        ON DELETE CASCADE,

    INDEX idx_notification_utilisateur (utilisateur_id),
    INDEX idx_notification_lu          (lu),
    INDEX idx_notification_date        (date_creation DESC)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Notifications push utilisateurs';


-- ── Réactiver les contraintes FK ─────────────────────────────
SET FOREIGN_KEY_CHECKS = 1;


-- ============================================================
-- DONNÉES DE TEST (fixtures)
-- Mots de passe : "shareway2025" (hash Django argon2)
-- ============================================================

INSERT INTO utilisateur
    (nom, prenom, email, telephone, sexe, role,
     point_depart_habituel, latitude_depart, longitude_depart,
     horaire_depart_habituel, is_active, is_staff, is_superuser,
     date_inscription, password, last_login)
VALUES
    ('DIALLO',   'Fatoumata', 'fatoumata@etud.ifri-uac.bj', '+22997000001', 'F', 'passager',
     'Cotonou Centre, Marché Saint-Michel', 6.3676, 2.4252,
     '07:30:00', 1, 0, 0, NOW(), 'pbkdf2_sha256$600000$placeholder$hash', NULL),

    ('ADJO',     'Kokou',     'kokou@etud.ifri-uac.bj',     '+22997000002', 'H', 'conducteur',
     'Cotonou Centre, Carrefour Kindonou', 6.3580, 2.4200,
     '07:15:00', 1, 0, 0, NOW(), 'pbkdf2_sha256$600000$placeholder$hash', NULL),

    ('KADER',    'Youssouf',  'youssouf@etud.ifri-uac.bj',  '+22997000003', 'H', 'conducteur',
     'Fidjrossè Nord',                     6.3800, 2.3900,
     '07:45:00', 1, 0, 0, NOW(), 'pbkdf2_sha256$600000$placeholder$hash', NULL),

    ('MENSAH',   'Aïcha',     'aicha@etud.ifri-uac.bj',     '+22997000004', 'F', 'passager',
     'Akpakpa, Derrière Clôture',          6.3553, 2.4502,
     '08:00:00', 1, 0, 0, NOW(), 'pbkdf2_sha256$600000$placeholder$hash', NULL),

    ('ADMIN',    'Super',     'admin@shareway.ifri-uac.bj',  '+22997000000', 'H', 'les_deux',
     'Campus IFRI',                         6.4069, 2.3356,
     '08:00:00', 1, 1, 1, NOW(), 'pbkdf2_sha256$600000$placeholder$hash', NULL);

INSERT INTO vehicule (utilisateur_id, marque, modele, couleur, immatriculation, nb_places)
VALUES
    (2, 'Toyota', 'Corolla', 'Blanc',  'BJ 1234 AB', 3),
    (3, 'Honda',  'Civic',   'Gris',   'BJ 5678 CD', 2);

INSERT INTO trajet
    (utilisateur_id, type_trajet, point_depart, point_arrivee,
     lat_depart, lng_depart, lat_arrivee, lng_arrivee,
     heure_depart, date_trajet, nb_places_dispo, jours_semaine, statut, date_creation)
VALUES
    (2, 'offre',   'Cotonou Centre', 'Campus IFRI',
     6.3580, 2.4200, 6.4069, 2.3356,
     '07:30:00', CURDATE(), 3, '0,1,2,3,4', 'actif', NOW()),

    (3, 'offre',   'Fidjrossè Nord', 'Campus IFRI',
     6.3800, 2.3900, 6.4069, 2.3356,
     '07:45:00', CURDATE(), 2, '0,1,2,3,4', 'actif', NOW()),

    (1, 'demande', 'Cotonou Centre', 'Campus IFRI',
     6.3676, 2.4252, 6.4069, 2.3356,
     '07:30:00', CURDATE(), 1, '0,1,2,3,4', 'actif', NOW()),

    (4, 'demande', 'Akpakpa',        'Campus IFRI',
     6.3553, 2.4502, 6.4069, 2.3356,
     '08:00:00', CURDATE(), 1, '0,1,2,3,4', 'actif', NOW());
