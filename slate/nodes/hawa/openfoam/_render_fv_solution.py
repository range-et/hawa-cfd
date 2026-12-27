def _render_fv_solution(res_tol: float, p_ref_lines: str) -> str:
    res = f'        p               {res_tol:.12g};\n        U               {res_tol:.12g};\n'
    txt = (
        _FOAM_HEADER.format(cls='dictionary', obj='fvSolution') +
        'solvers\n{\n    p\n    {\n        solver          GAMG;\n        smoother        GaussSeidel;\n        tolerance       1e-11;\n        relTol          0.01;\n    }\n    pFinal\n    {\n        $p;\n        relTol          0;\n    }\n    U\n    {\n        solver          smoothSolver;\n        smoother        symGaussSeidel;\n        tolerance       1e-11;\n        relTol          0.01;\n    }\n}\nSIMPLE\n{\n    nNonOrthogonalCorrectors 0;\n    consistent      yes;\n' +
        p_ref_lines +
        '    residualControl\n    {\n' +
        res +
        '    }\n}\nPISO\n{\n    nCorrectors     2;\n    nNonOrthogonalCorrectors 0;\n' +
        p_ref_lines +
        '}\nrelaxationFactors\n{\n    equations\n    {\n        U               0.9;\n    }\n}\n'
    )
    return txt
