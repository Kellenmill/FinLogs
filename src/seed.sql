-- Starter data for the Shark Data project

INSERT INTO species
    (common_name, scientific_name, family, habitat, max_length_m, diet, conservation_status)
VALUES
    ('Great White Shark', 'Carcharodon carcharias', 'Lamnidae',
     'Coastal and offshore temperate waters', 6.1,
     'Fish, seals, sea lions, and other marine mammals', 'Vulnerable'),
    ('Tiger Shark', 'Galeocerdo cuvier', 'Galeocerdidae',
     'Tropical and warm-temperate coastal waters', 5.5,
     'Generalist: fish, sea turtles, seabirds, carrion', 'Near Threatened'),
    ('Whale Shark', 'Rhincodon typus', 'Rhincodontidae',
     'Tropical and warm-temperate open ocean', 18.0,
     'Filter feeder: plankton, krill, small fish', 'Endangered'),
    ('Bull Shark', 'Carcharhinus leucas', 'Carcharhinidae',
     'Warm coastal waters, estuaries, and rivers', 4.0,
     'Fish, rays, other sharks, turtles', 'Vulnerable'),
    ('Great Hammerhead', 'Sphyrna mokarran', 'Sphyrnidae',
     'Tropical coastal waters and continental shelves', 6.1,
     'Stingrays, bony fish, other sharks', 'Critically Endangered'),
    ('Shortfin Mako', 'Isurus oxyrinchus', 'Lamnidae',
     'Temperate and tropical open ocean', 4.0,
     'Fast fish such as tuna and swordfish, squid', 'Endangered'),
    ('Basking Shark', 'Cetorhinus maximus', 'Cetorhinidae',
     'Cool temperate coastal and open waters', 12.0,
     'Filter feeder: zooplankton', 'Endangered');

-- Sightings look up species_id by scientific name so they don't depend on id order
INSERT INTO sightings
    (species_id, sighting_date, location, latitude, longitude,
     est_length_m, observer, notes)
VALUES
    ((SELECT id FROM species WHERE scientific_name = 'Carcharodon carcharias'),
     '2026-06-12', 'Farallon Islands, California', 37.70, -123.05, 4.5, 'J. Rivera',
     'Observed breaching near a seal colony.'),
    ((SELECT id FROM species WHERE scientific_name = 'Rhincodon typus'),
     '2026-04-03', 'Ningaloo Reef, Western Australia', -22.60, 113.55, 9.0, 'A. Chen',
     'Feeding at the surface; tour boat kept 3 m distance.'),
    ((SELECT id FROM species WHERE scientific_name = 'Sphyrna mokarran'),
     '2026-02-21', 'Bimini, Bahamas', 25.73, -79.32, 3.2, 'M. Okafor',
     'Single individual patrolling sandy shallows.'),
    ((SELECT id FROM species WHERE scientific_name = 'Cetorhinus maximus'),
     '2026-07-30', 'Cornwall, United Kingdom', 50.05, -5.45, 7.0, NULL,
     'Slow surface feeding with mouth open.');
