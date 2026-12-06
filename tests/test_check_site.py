from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from scripts.check_site import validate


class PublishedSiteTest(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def write(self, name, content=""):
        file = self.root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8")

    def test_existing_assets_and_anchors_pass_without_checking_external_sites(self):
        self.write("index.html", '''
            <link href="theme/style.css" rel="stylesheet">
            <img src="/icon%20test.png">
            <a href="#">Haut</a><a href="#accueil">Accueil</a>
            <a href="dossier/?q=x#caf%C3%A9">Lire</a>
            <a href="https://example.invalid/page">Site externe</a>
            <main id="accueil"></main>
        ''')
        self.write("theme/style.css", 'body{background:url("../icon%20test.png")}')
        self.write("icon test.png")
        self.write("dossier/index.html", '<h1 id="café">Café</h1>')
        self.assertEqual(validate(self.root), [])

    def test_missing_targets_and_escape_are_reported(self):
        self.write("index.html", '''
            <link href="style.css" rel="stylesheet"><img src="absent.png">
            <a href="#absente">Erreur</a><a href="../sortie">Hors site</a>
        ''')
        self.write("style.css", '/* url(ignore.png) */ body{background:url(fond.png)}')
        errors = validate(self.root)
        self.assertEqual(len(errors), 4, errors)
        self.assertTrue(any("ancre introuvable : #absente" in issue for issue in errors))
        self.assertTrue(any("fichier introuvable : absent.png" in issue for issue in errors))
        self.assertTrue(any("fichier introuvable : fond.png" in issue for issue in errors))
        self.assertTrue(any("hors du dossier publié" in issue for issue in errors))

    def test_missing_entry_point_fails(self):
        self.assertTrue(validate(self.root))
