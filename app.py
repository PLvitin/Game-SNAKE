import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

# Configuração da página do Streamlit
st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="centered"
)

# Título e instruções
st.title("🐍 Labirinto das Cobrinhas")
st.markdown("""
**Controles:**
* **Setas direcionais (↑ ↓ ← →):** Movem a cobrinha pelo labirinto.
* **Tecla `A`:** Troca a cor da cobrinha instantaneamente.
* **Tecla `B`:** Reinicia o jogo a qualquer momento.
* **Objetivo:** Coma as frutas variadas (+1 ponto cada). Evite bater em si mesma ou nas paredes do labirinto!
""")

# Código do jogo embutido (HTML5 Canvas + JS) para rodar fluido na Web/Streamlit
# Mantém tudo em um único arquivo Python sem depender de drivers de vídeo locais (SDL/Pygame).
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
  body {
    background-color: #0e1117;
    color: #fafafa;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    margin: 0;
    padding: 10px;
  }
  .hud {
    display: flex;
    justify-content: space-between;
    width: 480px;
    margin-bottom: 10px;
    font-size: 18px;
    font-weight: bold;
    background: #262730;
    padding: 10px 16px;
    border-radius: 8px;
    box-sizing: border-box;
  }
  .game-wrapper {
    position: relative;
    width: 480px;
    height: 480px;
  }
  canvas {
    background-color: #161b22;
    border: 3px solid #30363d;
    border-radius: 8px;
    display: block;
    box-shadow: 0 8px 24px rgba(0,0,0,0.4);
  }
  .overlay {
    position: absolute;
    top: 0;
    left: 0;
    width: 480px;
    height: 480px;
    background: rgba(14, 17, 23, 0.85);
    display: none;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    border-radius: 8px;
    text-align: center;
  }
  .overlay h2 {
    color: #ff4b4b;
    font-size: 36px;
    margin: 0 0 10px 0;
  }
  .overlay p {
    font-size: 20px;
    margin: 0 0 20px 0;
  }
  button {
    background-color: #ff4b4b;
    color: white;
    border: none;
    padding: 12px 24px;
    font-size: 16px;
    font-weight: bold;
    border-radius: 6px;
    cursor: pointer;
    transition: background 0.2s;
  }
  button:hover {
    background-color: #ff3333;
  }
  .legend {
    margin-top: 10px;
    font-size: 13px;
    color: #a3a8b8;
  }
</style>
</head>
<body>

<div class="hud">
  <div>Placar: <span id="score">0</span></div>
  <div>Cor: <span id="colorName">Verde</span></div>
</div>

<div class="game-wrapper">
  <canvas id="gameCanvas" width="480" height="480"></canvas>
  <div id="gameOverOverlay" class="overlay">
    <h2>FIM DE JOGO</h2>
    <p>Pontuação final: <span id="finalScore">0</span></p>
    <button onclick="resetGame()">Reiniciar Jogo (B)</button>
  </div>
</div>

<div class="legend">Clique na área do jogo se as setas não responderem imediatamente.</div>

<script>
const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const scoreEl = document.getElementById("score");
const colorNameEl = document.getElementById("colorName");
const finalScoreEl = document.getElementById("finalScore");
const gameOverOverlay = document.getElementById("gameOverOverlay");

const GRID_SIZE = 24; // 20x20 blocos em 480px
const TILE_COUNT = canvas.width / GRID_SIZE;

// Paleta de cores para a tecla "A"
const snakeThemes = [
  { name: "Verde", head: "#2ecc71", body: "#27ae60" },
  { name: "Azul", head: "#3498db", body: "#2980b9" },
  { name: "Roxo", head: "#9b59b6", body: "#8e44ad" },
  { name: "Laranja", head: "#e67e22", body: "#d35400" },
  { name: "Rosa", head: "#ff6b81", body: "#e84393" }
];
let currentThemeIndex = 0;

// Frutas variadas
const fruitTypes = [
  { emoji: "🍎", name: "Maçã" },
  { emoji: "🍌", name: "Banana" },
  { emoji: "🍒", name: "Cereja" },
  { emoji: "🍓", name: "Morango" },
  { emoji: "🍇", name: "Uva" },
  { emoji: "🍉", name: "Melancia" }
];

// Paredes internas do labirinto (coordenadas em grade)
const mazeWalls = [
  // Cantos e obstáculos simétricos
  {x: 5, y: 4}, {x: 5, y: 5}, {x: 5, y: 6}, {x: 6, y: 4},
  {x: 14, y: 4}, {x: 14, y: 5}, {x: 14, y: 6}, {x: 13, y: 4},
  {x: 5, y: 15}, {x: 5, y: 14}, {x: 5, y: 13}, {x: 6, y: 15},
  {x: 14, y: 15}, {x: 14, y: 14}, {x: 14, y: 13}, {x: 13, y: 15},
  // Barreiras centrais laterais
  {x: 9, y: 9}, {x: 10, y: 9},
  {x: 9, y: 10}, {x: 10, y: 10}
];

let snake = [];
let dx = 1;
let dy = 0;
let nextDx = 1;
let nextDy = 0;
let fruit = { x: 0, y: 0, type: fruitTypes[0] };
let score = 0;
let gameOver = false;
let gameLoop = null;

function isWall(x, y) {
  return mazeWalls.some(w => w.x === x && w.y === y);
}

function isOnSnake(x, y) {
  return snake.some(part => part.x === x && part.y === y);
}

function spawnFruit() {
  let valid = false;
  let fx, fy;
  while (!valid) {
    fx = Math.floor(Math.random() * TILE_COUNT);
    fy = Math.floor(Math.random() * TILE_COUNT);
    if (!isWall(fx, fy) && !isOnSnake(fx, fy)) {
      valid = true;
    }
  }
  const randomFruit = fruitTypes[Math.floor(Math.random() * fruitTypes.length)];
  fruit = { x: fx, y: fy, type: randomFruit };
}

function resetGame() {
  snake = [
    { x: 3, y: 10 },
    { x: 2, y: 10 },
    { x: 1, y: 10 }
  ];
  dx = 1;
  dy = 0;
  nextDx = 1;
  nextDy = 0;
  score = 0;
  gameOver = false;
  scoreEl.textContent = score;
  gameOverOverlay.style.display = "none";
  spawnFruit();

  if (gameLoop) clearInterval(gameLoop);
  gameLoop = setInterval(update, 130);
}

function triggerGameOver() {
  gameOver = true;
  clearInterval(gameLoop);
  finalScoreEl.textContent = score;
  gameOverOverlay.style.display = "flex";
}

function update() {
  if (gameOver) return;

  dx = nextDx;
  dy = nextDy;

  const head = { x: snake[0].x + dx, y: snake[0].y + dy };

  // Colisão com bordas do mapa
  if (head.x < 0 || head.x >= TILE_COUNT || head.y < 0 || head.y >= TILE_COUNT) {
    triggerGameOver();
    return;
  }

  // Colisão com paredes do labirinto
  if (isWall(head.x, head.y)) {
    triggerGameOver();
    return;
  }

  // Colisão com o próprio corpo
  if (isOnSnake(head.x, head.y)) {
    triggerGameOver();
    return;
  }

  snake.unshift(head);

  // Verificar se comeu a fruta
  if (head.x === fruit.x && head.y === fruit.y) {
    score += 1;
    scoreEl.textContent = score;
    spawnFruit();
  } else {
    snake.pop();
  }

  draw();
}

function draw() {
  // Fundo quadriculado sutil
  ctx.fillStyle = "#161b22";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.strokeStyle = "#21262d";
  for (let i = 0; i < TILE_COUNT; i++) {
    ctx.beginPath();
    ctx.moveTo(i * GRID_SIZE, 0);
    ctx.lineTo(i * GRID_SIZE, canvas.height);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(0, i * GRID_SIZE);
    ctx.lineTo(canvas.width, i * GRID_SIZE);
    ctx.stroke();
  }

  // Desenhar paredes do labirinto
  ctx.fillStyle = "#484f58";
  mazeWalls.forEach(w => {
    ctx.fillRect(w.x * GRID_SIZE + 1, w.y * GRID_SIZE + 1, GRID_SIZE - 2, GRID_SIZE - 2);
  });

  // Desenhar fruta
  ctx.font = "20px serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(
    fruit.type.emoji,
    fruit.x * GRID_SIZE + GRID_SIZE / 2,
    fruit.y * GRID_SIZE + GRID_SIZE / 2 + 1
  );

  // Desenhar cobrinha
  const theme = snakeThemes[currentThemeIndex];
  snake.forEach((part, index) => {
    ctx.fillStyle = index === 0 ? theme.head : theme.body;
    ctx.beginPath();
    ctx.roundRect(
      part.x * GRID_SIZE + 2,
      part.y * GRID_SIZE + 2,
      GRID_SIZE - 4,
      GRID_SIZE - 4,
      5
    );
    ctx.fill();
  });
}

// Captura de teclas
window.addEventListener("keydown", (e) => {
  // Impede que as setas rolem a página do Streamlit
  if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(e.key)) {
    e.preventDefault();
  }

  if (e.key === "ArrowUp" && dy !== 1) {
    nextDx = 0; nextDy = -1;
  } else if (e.key === "ArrowDown" && dy !== -1) {
    nextDx = 0; nextDy = 1;
  } else if (e.key === "ArrowLeft" && dx !== 1) {
    nextDx = -1; nextDy = 0;
  } else if (e.key === "ArrowRight" && dx !== -1) {
    nextDx = 1; nextDy = 0;
  } else if (e.key.toLowerCase() === "a") {
    // Trocar cor da cobrinha
    currentThemeIndex = (currentThemeIndex + 1) % snakeThemes.length;
    colorNameEl.textContent = snakeThemes[currentThemeIndex].name;
    if (!gameOver) draw();
  } else if (e.key.toLowerCase() === "b") {
    // Reiniciar jogo
    resetGame();
  }
});

// Inicia o jogo
resetGame();
</script>
</body>
</html>
"""

# Renderiza o jogo no Streamlit
components.html(game_html, height=580)

# Seção informativa usando Pandas (tabela de referência das frutas e pontuação)
st.divider()
st.subheader("Tabela de Frutas e Pontuação")
df_frutas = pd.DataFrame([
    {"Ícone": "🍎", "Fruta": "Maçã", "Pontos": 1},
    {"Ícone": "🍌", "Fruta": "Banana", "Pontos": 1},
    {"Ícone": "🍒", "Fruta": "Cereja", "Pontos": 1},
    {"Ícone": "🍓", "Fruta": "Morango", "Pontos": 1},
    {"Ícone": "🍇", "Fruta": "Uva", "Pontos": 1},
    {"Ícone": "🍉", "Fruta": "Melancia", "Pontos": 1},
])
st.dataframe(df_frutas, hide_index=True, use_container_width=True)
