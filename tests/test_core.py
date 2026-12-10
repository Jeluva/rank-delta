import os
import unittest
from rank_delta import core

EJ = os.path.join(os.path.dirname(__file__), "..", "ejemplos")


class T(unittest.TestCase):
    def setUp(self):
        self.a = core.leer(os.path.join(EJ, "antes.csv"))
        self.d = core.leer(os.path.join(EJ, "despues.csv"))

    def test_clasificacion(self):
        r = core.comparar(self.a, self.d)
        self.assertEqual(r["subio"][0]["keyword"], "rank tracker")
        self.assertEqual([x["keyword"] for x in r["nueva"]], ["white label seo"])
        self.assertEqual([x["keyword"] for x in r["perdida"]], ["seo reporting"])

    def test_top10(self):
        entran, salen = core.top10_cambios(self.a, self.d)
        self.assertIn("white label seo", entran)
        self.assertIn("competitor analysis", salen)

    def test_visibilidad_fuera_top10(self):
        self.assertEqual(core.visibilidad({"x": {"position": 11, "volume": 100}}), 0)


if __name__ == "__main__":
    unittest.main()
