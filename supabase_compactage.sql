-- ============================================================================
-- Compactage hebdomadaire — SANS PERTE DE DONNÉES
-- ============================================================================
-- Les mises à jour et purges quotidiennes laissent dans les tables des
-- lignes « mortes » (anciennes versions) qui occupent le disque sans être
-- lues. VACUUM FULL réécrit chaque table avec ses seules lignes vivantes,
-- index compris, et rend l'espace. Aucune ligne vivante n'est touchée : c'est
-- une réorganisation physique, pas une suppression.
-- Verrou exclusif le temps de la réécriture (≈ 1 min par table) : un sync qui
-- tombe pile dessus échoue et repasse au cycle suivant.
-- Instructions jouées une par une (VACUUM est interdit dans une transaction).
-- ============================================================================
VACUUM FULL public.padel_slots;
ANALYZE public.padel_slots;
VACUUM FULL public.sessions;
ANALYZE public.sessions;
VACUUM FULL public.padel_stats_horaire;
ANALYZE public.padel_stats_horaire;
VACUUM FULL public.padel_clubs;
ANALYZE public.padel_clubs;
