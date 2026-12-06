# Portfolio de Sébastien Rondeau Cameira

Site statique autonome, créé avec Sites. Les fichiers publiés sont dans dist/.
Le contact renvoie vers le formulaire existant du domaine personnel. Aucun message n'a été envoyé pendant la validation.

## Vérifications avant publication

Exécuter `python3 scripts/check_site.py dist` pour contrôler les ressources,
les liens et les ancres locaux. La commande ne visite aucun site externe.
`python3 -m unittest discover -s tests -v` vérifie le comportement du contrôle.
Le workflow lance les vérifications sur les propositions pertinentes et
ne publie sur GitHub Pages qu’après leur réussite sur la branche principale.
