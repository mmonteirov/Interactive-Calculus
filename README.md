<h1 align="center">∇ Interactive Calculus</h1>

<p align="center">
  <b>Ferramentas interativas que criei para estudar Cálculo durante a graduação.</b><br>
  Digite uma função e veja somas parciais, trajetórias no espaço, vetores gradiente e integrais de linha ganharem forma.
</p>

<p align="center">
  <img alt="HTML5" src="https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white">
  <img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black">
  <img alt="Three.js" src="https://img.shields.io/badge/Three.js-000000?logo=threedotjs&logoColor=white">
  <img alt="Chart.js" src="https://img.shields.io/badge/Chart.js-FF6384?logo=chartdotjs&logoColor=white">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white">
  <img alt="SymPy" src="https://img.shields.io/badge/SymPy-3B5526?logo=sympy&logoColor=white">
  <img alt="Plotly" src="https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white">
  <img alt="Licença MIT" src="https://img.shields.io/badge/licen%C3%A7a-MIT-green">
</p>

<p align="center">
  <img src="docs/images/gradient-line-integral.png" alt="Superfície z = sin(x)cos(y) com vetor gradiente, plano tangente, campo gradiente e curva de integração" width="100%">
</p>

---

## 📖 Sobre o projeto

Quando cursei as disciplinas de **Cálculo**, percebi que conceitos como *gradiente*, *integral de linha*,
*curvatura* e *convergência de séries* ficavam muito mais claros quando eu conseguia **ver** o que estava
acontecendo. Por isso fui escrevendo pequenos programas para visualizar os exercícios e conferir as contas.

Este repositório reúne esses códigos, agora revisados, corrigidos e organizados, para que qualquer pessoa
possa usá-los para entender a beleza do Cálculo diferencial e integral. São **quatro ferramentas**:

| Ferramenta | Conteúdo de Cálculo | Tecnologia |
|---|---|---|
| [∇ Gradiente e Integral de Linha](#-gradiente-e-integral-de-linha) | Derivadas parciais, gradiente, plano tangente, curvas de nível, ∫<sub>C</sub> f ds, ∫<sub>C</sub> ∇f · dr, integral dupla | HTML + Three.js |
| [➰ Funções Vetoriais](#-funções-vetoriais) | Curvas paramétricas, velocidade, aceleração, triedro de Frenet, curvatura, torção, comprimento de arco | HTML + Three.js |
| [∑ Visualizador de Séries](#-visualizador-de-séries) | Somas parciais e testes de convergência (termo geral, razão, p-série, Leibniz, Cauchy) | HTML + Chart.js |
| [🐍 Gradiente e Integral de Linha em Python](#-versão-em-python) | O mesmo estudo do gradiente com derivadas simbólicas | Python + SymPy + Plotly |

---

## ∇ Gradiente e Integral de Linha

📂 [`gradient-line-integral/index.html`](gradient-line-integral/index.html)

Plote qualquer superfície **z = f(x, y)** e explore-a em 3D:

- **Clique em qualquer ponto** da superfície para ver o vetor **∇f(P) = (f<sub>x</sub>, f<sub>y</sub>)**, a direção de subida
  máxima, o **vetor normal** e o **plano tangente** (com a equação calculada).
- No "piso" do gráfico aparecem o **mapa de curvas de nível** e o **campo gradiente**: dá para ver que ∇f é sempre
  perpendicular às curvas de nível.
- Defina uma curva **C: r(t) = (x(t), y(t))** e o app calcula o **comprimento**, a integral de linha escalar
  **∫<sub>C</sub> f ds** e a integral de linha vetorial **∫<sub>C</sub> ∇f · dr**, conferindo o
  **Teorema Fundamental das Integrais de Linha**: ∫<sub>C</sub> ∇f · dr = f(B) − f(A).
- Calcula a **integral dupla** ∬<sub>R</sub> f dA (com sinal e em módulo) pela regra de Simpson 2D.

<p align="center">
  <img src="docs/images/gradient-saddle.png" alt="Sela x² − y² com gradiente no ponto clicado e resultados" width="49%">
  <img src="docs/images/gradient-ripple.png" alt="Gaussiana com elipse sobre a superfície, vetor gradiente e normal" width="49%">
</p>

---

## ➰ Funções Vetoriais

📂 [`vector-functions/index.html`](vector-functions/index.html)

Desenhe trajetórias **r(t) = (x(t), y(t), z(t))** no espaço e analise o movimento em qualquer instante:

- Curva colorida pela **rapidez |v|**, com animação do ponto ao longo da trajetória (▶).
- Vetores **velocidade v = r′** e **aceleração a = r″**, e o **triedro de Frenet (T, N, B)**.
- **Curvatura κ**, **raio de curvatura**, **torção τ**, componentes **tangencial e normal** da aceleração
  e o **círculo osculador**.
- **Comprimento de arco** (parcial e total) e as **derivadas simbólicas** de cada componente.
- Curvas prontas: hélice, nó de trevo, espiral cônica, cúbica torcida, Lissajous 3D…

<p align="center">
  <img src="docs/images/vector-trefoil.png" alt="Nó de trevo com velocidade, aceleração, triedro de Frenet e círculo osculador" width="100%">
</p>

---

## ∑ Visualizador de Séries

📂 [`series-calculator/index.html`](series-calculator/index.html)

Digite o termo geral **aₙ** e veja:

- O gráfico das **somas parciais Sₙ** e dos primeiros termos **aₙ** (positivos em azul, negativos em vermelho).
- O veredito **Convergente / Divergente / Inconclusiva**, com a **justificativa pelo teste usado**: termo geral,
  teste da razão, comparação com p-séries, critério de Leibniz ou critério de Cauchy.
- Exemplos clássicos com um clique: harmônica, harmônica alternada, geométrica, 1/n!, telescópica…

<p align="center">
  <img src="docs/images/series-calculator.png" alt="Visualizador de séries para 1/n²" width="100%">
</p>
<p align="center">
  <img src="docs/images/series-alternating.png" alt="Série harmônica alternada convergindo para ln 2" width="100%">
</p>

> ℹ️ O computador soma só uma quantidade finita de termos, então o veredito é uma **estimativa numérica**
> baseada nos testes de convergência. Casos limítrofes (como Σ 1/(n·ln n)) aparecem como *inconclusivos*.

---

## 🐍 Versão em Python

📂 [`python/gradient_line_integral.py`](python/gradient_line_integral.py)

Versão em Python do estudo de gradiente e integral de linha: usa **SymPy** para derivar f simbolicamente e
**Plotly** para gerar um gráfico 3D interativo (HTML) com a superfície, as curvas de nível, o campo gradiente,
o vetor ∇f no ponto escolhido e a curva C. Também mostra os resultados no terminal:

```text
f(x, y)          = sin(x)*cos(y)
∇f(x, y)         = (cos(x)*cos(y), -sin(x)*sin(y))
P                = (1, 2),  f(P) = -0.350175
∇f(P)            = (-0.224845, -0.765147)
comprimento(C)   = 12.566371
∫_C f ds         = -1.823920
∫_C ∇f · dr      = 0.000000
f(B) − f(A)      = 0.000000   (Teorema Fundamental das Integrais de Linha)
```

<p align="center">
  <img src="docs/images/python-plotly.png" alt="Gráfico Plotly gerado pelo script Python" width="100%">
</p>

---

## 🚀 Como usar

### Ferramentas web (HTML)

Não precisa instalar nada. Basta clonar o repositório e abrir o `index.html` no navegador
(é preciso estar conectado à internet, pois as bibliotecas são carregadas por CDN):

```bash
git clone https://github.com/mmonteirov/Interactive-Calculus.git
```

```bash
cd Interactive-Calculus
```

Depois abra `index.html` (página inicial com as três ferramentas) ou diretamente a pasta de cada uma.

> 💡 Dá para publicar tudo de graça com o **GitHub Pages**: em *Settings → Pages*, escolha a branch `main`
> e a pasta `/ (root)`. O site fica em `https://mmonteirov.github.io/Interactive-Calculus/`.

### Script Python

```bash
pip install -r python/requirements.txt
```

```bash
python python/gradient_line_integral.py
```

Todos os parâmetros podem ser alterados pela linha de comando:

```bash
python python/gradient_line_integral.py --f "x^2 - y^2" --domain -2 2 -2 2 --point 1 0.5 --x "t" --y "t^2 - 1" --t-range -1.5 1.5
```

| Opção | Significado | Padrão |
|---|---|---|
| `--f` | função f(x, y) | `sin(x)*cos(y)` |
| `--x`, `--y` | componentes da curva C | `1 + 2*cos(t)`, `0.5 + 2*sin(t)` |
| `--t-range A B` | intervalo do parâmetro t | `0 2π` |
| `--point PX PY` | ponto onde o gradiente é desenhado | `1 2` |
| `--domain XMIN XMAX YMIN YMAX` | região do gráfico | `-4 4 -4 4` |
| `--html` / `--png` | arquivos de saída (PNG requer `pip install kaleido`) | `gvli.html` |
| `--no-show` | não abre o navegador | — |

### ✍️ Como escrever as funções

As três ferramentas aceitam a notação usada em sala de aula:

| Escreva | Significa |
|---|---|
| `x^2`, `sqrt(x)`, `abs(x)` | potência, raiz quadrada, módulo |
| `sen(x)` ou `sin(x)`, `cos(x)`, `tg(x)` ou `tan(x)` | funções trigonométricas |
| `ln(x)` ou `log(x)`, `exp(x)` ou `e^x` | logaritmo natural e exponencial |
| `pi`, `e` | constantes π e e |
| `factorial(n)` | n! (útil nas séries) |

---

## 🗂️ Estrutura do repositório

```text
Interactive-Calculus/
├── index.html                    # página inicial com links para as ferramentas
├── gradient-line-integral/       # ∇ gradiente, integrais de linha e integral dupla (Three.js)
├── vector-functions/             # ➰ funções vetoriais e triedro de Frenet (Three.js)
├── series-calculator/            # ∑ séries e testes de convergência (Chart.js)
├── python/
│   ├── gradient_line_integral.py # 🐍 versão em Python (SymPy + Plotly)
│   └── requirements.txt
├── assets/
│   ├── css/style.css             # estilo compartilhado
│   └── js/                       # utilitários numéricos e de Three.js compartilhados
└── docs/images/                  # capturas de tela usadas neste README
```

## 🧮 Métodos numéricos usados

- **Derivadas**: simbólicas (math.js no navegador, SymPy no Python), com diferenças centrais como reserva.
- **Integrais simples** (comprimento de arco e integrais de linha): regra de Simpson composta.
- **Integral dupla**: regra de Simpson 2D.
- **Convergência de séries**: combinação de testes clássicos aplicados à "cauda" da série.

---

## 📬 Contato

Se este material te ajudou nos estudos, deixe uma ⭐ no repositório e me chame no LinkedIn!

Distribuído sob a licença **MIT**: veja [`LICENSE`](LICENSE).
