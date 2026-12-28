import json
import unittest
from pathlib import Path
import numpy as np
from p3_abx import combine, exact_abx
from course_word2vec import select_variants
import random

class Tests(unittest.TestCase):
    def test_combine(self):
        a = np.eye(2)
        b = np.array([[1.,0.],[1.,0.]])
        v = combine(a,b,.6)
        np.testing.assert_allclose(v@v.T,.6*(a@a.T)+.4*(b@b.T))

    def test_abx(self):
        g = np.array([[1.,.9,0.,0.],[.9,1.,0.,0.],[0.,0.,1.,.8],[0.,0.,.8,1.]])
        self.assertAlmostEqual(exact_abx(g,list("abcd"),[list("ab"),list("cd")]),1.)

    def test_missing(self):
        pools = [[dict(text="nowy tekst",rank=.8)],[]]
        chosen, missing = select_variants(pools,[[1.],[]],[1.,1.],random.Random(42))
        self.assertEqual(len(chosen),1)
        self.assertEqual(missing,[1])

    def test_notebooks(self):
        for path in Path(__file__).parent.glob("P3_0*.ipynb"):
            for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]:
                if cell["cell_type"]=="code":
                    compile("".join(cell["source"]),str(path),"exec")

if __name__=="__main__":
    unittest.main()
