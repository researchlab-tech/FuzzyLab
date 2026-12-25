"""Smoke tests pentru Streamlit: python -m unittest -v test_ui."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP=Path(__file__).with_name("app.py")

class InterfaceTests(unittest.TestCase):
    def app(self):
        return AppTest.from_file(str(APP),default_timeout=45).run()
    def check(self,app):
        self.assertEqual(len(app.exception),0,[e.message for e in app.exception])
    def test_interactive_nominal_and_perturbed(self):
        a=self.app();self.check(a)
        a.slider[0].set_value(.5).run();self.check(a)
        self.assertTrue(any("1.0000 V" in m.value for m in a.metric))
        a.main.radio[0].set_value("Cu abateri").run(); self.check(a)
        a.number_input(key="ref").set_value(2.).run();self.check(a)
        self.assertTrue(any("Abatere ΣV" in e.value for e in a.info))
    def test_architecture(self):
        a=self.app();a.sidebar.radio[0].set_value("Arhitectură și model").run();self.check(a)
        self.assertTrue(any("Blocul de fuzzificare" in h.value for h in a.subheader))
    def test_mc_reference_and_zero(self):
        a=self.app();a.sidebar.radio[0].set_value("Analiza toleranțelor").run();self.check(a)
        self.assertTrue(any("4.264 mV" in m.value for m in a.metric))
        for index in range(2,6):a.number_input[index].set_value(0.)
        a.number_input[0].set_value(100)
        a.button[0].click().run();self.check(a)
        self.assertTrue(all(m.value.startswith("0.000") for m in a.metric))
    def test_validation(self):
        a=self.app();a.sidebar.radio[0].set_value("Validare").run();self.check(a)
        self.assertTrue(any(m.value=="8/8" for m in a.metric))

if __name__=="__main__":unittest.main()
