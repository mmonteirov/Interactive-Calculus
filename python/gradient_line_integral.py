#!/usr/bin/env python3
"""
Gradiente e Integral de Linha em superfícies z = f(x, y)
=========================================================

Script de estudo de Cálculo II/III. Para uma função f(x, y) e uma curva
plana C: r(t) = (x(t), y(t)), t ∈ [a, b], ele:

* calcula simbolicamente (SymPy) o gradiente ∇f = (f_x, f_y);
* avalia ∇f em um ponto P e desenha o vetor sobre a superfície
  (direção de subida máxima) e no plano xy, junto do vetor normal;
* desenha o campo gradiente e as curvas de nível no "piso" do gráfico;
* calcula numericamente (regra de Simpson):
    - o comprimento de C,
    - a integral de linha escalar     ∫_C f ds,
    - a integral de linha vetorial    ∫_C ∇f · dr,
  e confere o Teorema Fundamental das Integrais de Linha:
        ∫_C ∇f · dr = f(r(b)) − f(r(a));
* exporta tudo em um gráfico 3D interativo (Plotly) em HTML e,
  opcionalmente, em PNG.

Exemplos
--------
    python gradient_line_integral.py
    python gradient_line_integral.py --f "x**2 - y**2" --domain -2 2 -2 2 --point 1 0.5
    python gradient_line_integral.py --x "t" --y "t**2 - 1" --t-range -1.5 1.5
    python gradient_line_integral.py --png grafico.png --no-show

Aceita a notação brasileira: sen, tg, ln (ex.: --f "sen(x)*cos(y)") e "^" para potência.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

import numpy as np
import plotly.graph_objects as go
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

x, y, t = sp.symbols("x y t", real=True)

# Nomes aceitos nas expressões (inclui a notação usada nas aulas no Brasil)
LOCAIS = {
    "x": x, "y": y, "t": t, "pi": sp.pi, "e": sp.E,
    "sen": sp.sin, "tg": sp.tan, "ln": sp.log, "arcsen": sp.asin, "arctg": sp.atan,
}
TRANSFORMACOES = standard_transformations + (convert_xor, implicit_multiplication_application)


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def ler_expr(texto: str, variaveis: set[sp.Symbol]) -> sp.Expr:
    """Converte texto em expressão SymPy, validando as variáveis usadas."""
    try:
        expr = parse_expr(texto, local_dict=LOCAIS, transformations=TRANSFORMACOES)
    except Exception as erro:  # noqa: BLE001 - mensagem amigável para o usuário
        raise SystemExit(f"Erro: não consegui interpretar '{texto}': {erro}") from erro
    sobrando = expr.free_symbols - variaveis
    if sobrando:
        nomes = ", ".join(sorted(str(s) for s in sobrando))
        permitidas = ", ".join(sorted(str(v) for v in variaveis))
        raise SystemExit(f"Erro: '{texto}' usa variáveis desconhecidas ({nomes}). Use apenas {permitidas}.")
    return expr


def vetorizar(expr: sp.Expr, args: tuple[sp.Symbol, ...]):
    """lambdify que sempre devolve um array do formato da entrada (mesmo para constantes)."""
    func = sp.lambdify(args, expr, "numpy")

    def wrapper(*vals):
        with np.errstate(all="ignore"):
            res = func(*vals)
        return np.broadcast_to(np.asarray(res, dtype=float), np.broadcast(*vals).shape).copy()

    return wrapper


def simpson(valores: np.ndarray, a: float, b: float) -> float:
    """Regra de Simpson composta para amostras igualmente espaçadas (número ímpar de pontos)."""
    n = len(valores) - 1
    if n % 2:
        raise ValueError("Simpson precisa de um número par de subintervalos.")
    h = (b - a) / n
    return float(h / 3 * (valores[0] + valores[-1] + 4 * valores[1:-1:2].sum() + 2 * valores[2:-1:2].sum()))


@dataclass
class Resultados:
    gradiente: tuple[sp.Expr, sp.Expr]
    ponto: tuple[float, float, float]
    grad_ponto: tuple[float, float]
    comprimento: float
    integral_escalar: float
    integral_vetorial: float
    diferenca_potencial: float


# ---------------------------------------------------------------------------
# Cálculo
# ---------------------------------------------------------------------------

def calcular(args) -> tuple[Resultados, dict]:
    f_expr = ler_expr(args.f, {x, y})
    xt_expr = ler_expr(args.x, {t})
    yt_expr = ler_expr(args.y, {t})

    fx_expr, fy_expr = sp.diff(f_expr, x), sp.diff(f_expr, y)
    f = vetorizar(f_expr, (x, y))
    fx = vetorizar(fx_expr, (x, y))
    fy = vetorizar(fy_expr, (x, y))

    xt, yt = vetorizar(xt_expr, (t,)), vetorizar(yt_expr, (t,))
    dxt, dyt = vetorizar(sp.diff(xt_expr, t), (t,)), vetorizar(sp.diff(yt_expr, t), (t,))

    # Ponto P e gradiente
    px, py = args.point
    pz = float(f(np.array(px), np.array(py)))
    gx, gy = float(fx(np.array(px), np.array(py))), float(fy(np.array(px), np.array(py)))

    # Integrais de linha (Simpson com 4000 subintervalos)
    a, b = args.t_range
    T = np.linspace(a, b, 4001)
    X, Y = xt(T), yt(T)
    dX, dY = dxt(T), dyt(T)
    rapidez = np.hypot(dX, dY)
    comprimento = simpson(rapidez, a, b)
    integral_escalar = simpson(f(X, Y) * rapidez, a, b)
    integral_vetorial = simpson(fx(X, Y) * dX + fy(X, Y) * dY, a, b)
    diferenca = float(f(X[-1:], Y[-1:])[0] - f(X[:1], Y[:1])[0])

    if not np.isfinite([comprimento, integral_escalar, integral_vetorial]).all():
        raise SystemExit("Erro: f ou r(t) não está definida em algum ponto da curva.")

    res = Resultados(
        gradiente=(fx_expr, fy_expr),
        ponto=(px, py, pz),
        grad_ponto=(gx, gy),
        comprimento=comprimento,
        integral_escalar=integral_escalar,
        integral_vetorial=integral_vetorial,
        diferenca_potencial=diferenca,
    )
    funcs = dict(f=f, fx=fx, fy=fy, f_expr=f_expr, curva=(X, Y))
    return res, funcs


# ---------------------------------------------------------------------------
# Gráfico
# ---------------------------------------------------------------------------

def montar_figura(args, res: Resultados, funcs: dict) -> go.Figure:
    f, fx, fy = funcs["f"], funcs["fx"], funcs["fy"]
    xmin, xmax, ymin, ymax = args.domain
    D = max(xmax - xmin, ymax - ymin)

    # Malha da superfície
    gx_ = np.linspace(xmin, xmax, 150)
    gy_ = np.linspace(ymin, ymax, 150)
    XX, YY = np.meshgrid(gx_, gy_)
    ZZ = f(XX, YY)
    ZZ[~np.isfinite(ZZ)] = np.nan
    zmin, zmax = np.nanpercentile(ZZ, 0.5), np.nanpercentile(ZZ, 99.5)
    if zmax - zmin < 1e-9:
        zmin, zmax = zmin - 1, zmax + 1
    ZZ = np.clip(ZZ, zmin, zmax)
    piso = zmin - 0.35 * (zmax - zmin)

    fig = go.Figure()

    # Superfície com curvas de nível projetadas no piso
    fig.add_trace(go.Surface(
        x=XX, y=YY, z=ZZ, colorscale="Viridis", opacity=0.9, name="z = f(x, y)",
        colorbar=dict(title="f(x, y)", len=0.6, thickness=14),
        contours=dict(z=dict(show=True, usecolormap=True, project_z=True, width=2, start=zmin, end=zmax,
                             size=(zmax - zmin) / 12)),
        hovertemplate="x=%{x:.2f}<br>y=%{y:.2f}<br>f=%{z:.3f}<extra></extra>",
    ))
    # Campo gradiente no piso
    n = 13
    cx = np.linspace(xmin, xmax, n + 2)[1:-1]
    cy = np.linspace(ymin, ymax, n + 2)[1:-1]
    CX, CY = np.meshgrid(cx, cy)
    U, Vv = fx(CX, CY), fy(CX, CY)
    ok = np.isfinite(U) & np.isfinite(Vv) & (np.hypot(U, Vv) > 1e-9)
    fig.add_trace(go.Cone(
        x=CX[ok], y=CY[ok], z=np.full(ok.sum(), piso), u=U[ok], v=Vv[ok], w=np.zeros(ok.sum()),
        sizemode="scaled", sizeref=0.55, anchor="center", colorscale=[[0, "#334155"], [1, "#334155"]], showscale=False,
        name="campo ∇f", hovertemplate="∇f = (%{u:.2f}, %{v:.2f})<extra></extra>",
    ))

    # Curva C sobre a superfície e sua projeção no plano xy
    X, Y = funcs["curva"]
    Zc = f(X, Y)
    fig.add_trace(go.Scatter3d(x=X, y=Y, z=Zc, mode="lines", line=dict(width=8, color="#f59e0b"),
                               name="C sobre a superfície"))
    fig.add_trace(go.Scatter3d(x=X, y=Y, z=np.full_like(X, piso), mode="lines",
                               line=dict(width=5, color="#b45309", dash="dash"), name="C no plano xy"))
    fig.add_trace(go.Scatter3d(x=[X[0], X[-1]], y=[Y[0], Y[-1]], z=[Zc[0], Zc[-1]], mode="markers",
                               marker=dict(size=6, color=["#16a34a", "#dc2626"]), name="início / fim de C"))

    # Gradiente no ponto P
    px, py, pz = res.ponto
    gx, gy = res.grad_ponto
    mag = np.hypot(gx, gy)
    escala = 0.18 * D / max(mag, 1e-9)
    fig.add_trace(go.Scatter3d(x=[px, px], y=[py, py], z=[pz, piso], mode="lines+markers",
                               line=dict(color="#475569", dash="dot", width=3),
                               marker=dict(size=[6, 4], color="#0f172a"), name="P", showlegend=False))
    if mag > 1e-9:
        # ∇f no plano xy (piso)
        fig.add_trace(seta((px, py, piso), (gx * escala, gy * escala, 0), "#e11d48", "∇f(P) no plano xy"))
        # direção de subida máxima sobre a superfície: (gx, gy, |∇f|²) tem projeção ∇f
        fig.add_trace(seta((px, py, pz), (gx * escala, gy * escala, mag ** 2 * escala), "#e11d48",
                           "subida máxima em P"))
    normal = np.array([-gx, -gy, 1.0])
    normal *= 0.15 * D / np.linalg.norm(normal)
    fig.add_trace(seta((px, py, pz), tuple(normal), "#0ea5e9", "vetor normal em P"))

    titulo = (
        f"<b>z = {sp.sstr(funcs['f_expr'])}</b> · ∇f(P) = ({gx:.3f}, {gy:.3f}) em P = ({px:g}, {py:g})"
        f"<br><sup>∫<sub>C</sub> f ds = {res.integral_escalar:.4f} · ∫<sub>C</sub> ∇f·dr = {res.integral_vetorial:.4f}"
        f" · f(B) − f(A) = {res.diferenca_potencial:.4f} · comprimento(C) = {res.comprimento:.4f}</sup>"
    )
    fig.update_layout(
        title=dict(text=titulo, x=0.5, font=dict(size=17)),
        template="plotly_white",
        width=1200, height=820,
        margin=dict(l=0, r=0, t=90, b=0),
        legend=dict(x=0.01, y=0.98, bgcolor="rgba(255,255,255,0.8)"),
        scene=dict(
            xaxis_title="x", yaxis_title="y", zaxis_title="z",
            aspectmode="manual", aspectratio=dict(x=1, y=(ymax - ymin) / (xmax - xmin), z=0.6),
            camera=dict(eye=dict(x=1.45, y=1.35, z=0.95)),
        ),
    )
    return fig


def seta(origem, vetor, cor, nome) -> go.Scatter3d:
    """Desenha um vetor como segmento + cone (via Scatter3d com marcador na ponta)."""
    ox, oy, oz = origem
    vx, vy, vz = vetor
    return go.Scatter3d(
        x=[ox, ox + vx], y=[oy, oy + vy], z=[oz, oz + vz], mode="lines+markers", name=nome,
        line=dict(color=cor, width=9), marker=dict(size=[0, 7], color=cor, symbol="diamond"),
        hoverinfo="name",
    )


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Gradiente e integral de linha em superfícies z = f(x, y).")
    p.add_argument("--f", default="sin(x)*cos(y)", help="função f(x, y) (padrão: sin(x)*cos(y))")
    p.add_argument("--x", default="1 + 2*cos(t)", help="componente x(t) da curva C")
    p.add_argument("--y", default="0.5 + 2*sin(t)", help="componente y(t) da curva C")
    p.add_argument("--t-range", nargs=2, type=float, default=[0.0, 2 * np.pi], metavar=("A", "B"),
                   help="intervalo de t (padrão: 0 2π)")
    p.add_argument("--point", nargs=2, type=float, default=[1.0, 2.0], metavar=("PX", "PY"),
                   help="ponto P onde o gradiente é desenhado (padrão: 1 2)")
    p.add_argument("--domain", nargs=4, type=float, default=[-4.0, 4.0, -4.0, 4.0],
                   metavar=("XMIN", "XMAX", "YMIN", "YMAX"), help="região do gráfico")
    p.add_argument("--html", default="gvli.html", help="arquivo HTML de saída (padrão: gvli.html)")
    p.add_argument("--png", default=None, help="também salva um PNG (requer o pacote 'kaleido')")
    p.add_argument("--no-show", action="store_true", help="não abre o navegador ao final")
    args = p.parse_args(argv)

    if args.t_range[1] <= args.t_range[0]:
        p.error("--t-range: B precisa ser maior que A")
    if args.domain[1] <= args.domain[0] or args.domain[3] <= args.domain[2]:
        p.error("--domain: use XMIN < XMAX e YMIN < YMAX")

    res, funcs = calcular(args)
    fx_expr, fy_expr = res.gradiente
    px, py, pz = res.ponto

    print("=" * 64)
    print(f"f(x, y)          = {funcs['f_expr']}")
    print(f"∇f(x, y)         = ({fx_expr}, {fy_expr})")
    print(f"P                = ({px:g}, {py:g}),  f(P) = {pz:.6f}")
    print(f"∇f(P)            = ({res.grad_ponto[0]:.6f}, {res.grad_ponto[1]:.6f})")
    print(f"|∇f(P)|          = {np.hypot(*res.grad_ponto):.6f}  (taxa máxima de variação)")
    print("-" * 64)
    print(f"C: r(t) = ({args.x}, {args.y}),  t ∈ [{args.t_range[0]:g}, {args.t_range[1]:g}]")
    print(f"comprimento(C)   = {res.comprimento:.6f}")
    print(f"∫_C f ds         = {res.integral_escalar:.6f}")
    print(f"∫_C ∇f · dr      = {res.integral_vetorial:.6f}")
    print(f"f(B) − f(A)      = {res.diferenca_potencial:.6f}   (Teorema Fundamental das Integrais de Linha)")
    print("=" * 64)

    fig = montar_figura(args, res, funcs)
    fig.write_html(args.html, include_plotlyjs=True)
    print(f"Gráfico interativo salvo em: {args.html}")

    if args.png:
        try:
            fig.write_image(args.png, scale=2)
            print(f"Imagem salva em: {args.png}")
        except Exception as erro:  # noqa: BLE001 - kaleido é opcional
            print(f"Aviso: não foi possível salvar o PNG ({erro}). Instale com: pip install kaleido",
                  file=sys.stderr)

    if not args.no_show:
        fig.show()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
