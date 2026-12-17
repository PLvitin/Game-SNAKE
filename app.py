import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np

# Configuração da página do Streamlit
st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Estilo customizado para deixar a interface mais limpa no celular e PC
st.markdown("""
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1rem;
        }
        h1 {
            text-align: center;
            color: #4CAF50;
            margin-bottom: 0.2rem;
        }
        .subtitle {
            text-align: center;
            color: #888;
            font-size: 0.9rem;
            margin-bottom: 1rem;
        }
    </style>
""", unsafe_allow_html=True)

st.title("🐍 Labirinto das Cobrinhas")
st.markdown("<p class='subtitle'>PC: <b>WASD</b> ou <b>Setas</b> | <b>C</b>: Cor | <b>Enter</b>: Reiniciar | Celular: Use os botões abaixo</p>", unsafe_allow_html=True)

# Inicializa uma estrutura de dados (simulando histórico/ranking com Pandas)
if "historico" not in st.session_state:
    st.session_state.historico = pd.DataFrame({
        "Eixo_X (Fase)": [1, 1, 2],
        "Eixo_Y (Frutas)": [5, 12, 20],
        "Eixo_Z (Velocidade)": [1.0, 1.4, 2.0]
    })

# Código completo do jogo em HTML5/JS/CSS embutido no Streamlit
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    * {
        box-sizing: border-box;
        touch-action: manipulation;
        user-select: none;
        -webkit-user-select: none;
    }
    body {
        margin: 0;
        padding: 0;
        background-color: transparent;
        display: flex;
        flex-direction: column;
        align-items: center;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        color: white;
    }
    .hud {
        display: flex;
        justify-content: space-between;
        width: 100%;
        max-width: 400px;
        background: #1e1e2e;
        padding: 10px 15px;
        border-radius: 10px 10px 0 0;
        border: 2px solid #313244;
        border-bottom: none;
        font-size: 1rem;
        font-weight: bold;
    }
    .canvas-container {
        position: relative;
        width: 100%;
        max-width: 400px;
        aspect-ratio: 1 / 1;
        border: 2px solid #313244;
        border-radius: 0 0 10px 10px;
        overflow: hidden;
        background-color: #11111b;
    }
    canvas {
        width: 100%;
        height: 100%;
        display: block;
    }
    /* Tela de Fim de Jogo */
    #overlay {
        position: absolute;
        top: 0; left: 0; width: 100%; height: 100%;
        background: rgba(17, 17, 27, 0.85);
        display: none;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        padding: 20px;
    }
    #overlay h2 {
        color: #f38ba8;
        font-size: 2rem;
        margin: 0 0 10px 0;
    }
    #overlay p {
        font-size: 1.2rem;
        margin: 0 0 20px 0;
    }
    .btn-restart {
        background: #a6e3a1;
        color: #11111b;
        border: none;
        padding: 12px 24px;
        font-size: 1.1rem;
        font-weight: bold;
        border-radius: 8px;
        cursor: pointer;
        box-shadow: 0 4px 0 #40a02b;
    }
    .btn-restart:active {
        transform: translateY(2px);
        box-shadow: 0 2px 0 #40a02b;
    }
    /* Controles Touch para Celular */
    .controls-wrapper {
        width: 100%;
        max-width: 400px;
        margin-top: 15px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
    }
    .dpad {
        display: grid;
        grid-template-columns: repeat(3, 52px);
        grid-template-rows: repeat(2, 52px);
        gap: 6px;
    }
    .ctrl-btn {
        background: #313244;
        color: white;
        border: 2px solid #45475a;
        border-radius: 10px;
        font-size: 1.2rem;
        font-weight: bold;
        display: flex;
        justify-content: center;
        align-items: center;
        cursor: pointer;
        box-shadow: 0 3px 0 #1e1e2e;
    }
    .ctrl-btn:active {
        background: #585b70;
        transform: translateY(2px);
        box-shadow: 0 1px 0 #1e1e2e;
    }
    .action-btns {
        display: flex;
        flex-direction: column;
        gap: 8px;
    }
    .action-btn {
        padding: 12px 16px;
        font-size: 0.9rem;
        background: #45475a;
        border: 2px solid #585b70;
        color: white;
        border-radius: 10px;
        font-weight: bold;
        cursor: pointer;
        box-shadow: 0 3px 0 #1e1e2e;
    }
    .action-btn:active {
        transform: translateY(2px);
        box-shadow: 0 1px 0 #1e1e2e;
    }
    .btn-color { border-color: #f9e2af; color: #f9e2af; }
    .btn-start { border-color: #89b4fa; color: #89b4fa; }
</style>
</head>
<body>

<div class="hud">
    <div>Placar: <span id="score" style="color: #a6e3a1;">0</span></div>
    <div>Velocidade: <span id="speed-display" style="color: #89b4fa;">1.0x</span></div>
    <div>Cor: <span id="color-name" style="color: #a6e3a1;">Verde</span></div>
</div>

<div class="canvas-container">
    <canvas id="gameCanvas" width="400" height="400"></canvas>
    <div id="overlay">
        <h2>FIM DE JOGO!</h2>
        <p>Você colidiu com você mesmo.<br>Placar final: <strong id="final-score">0</strong></p>
        <button class="btn-restart" onclick="resetGame()">🔄 Reiniciar Jogo</button>
    </div>
</div>

<!-- Controles Touch (Celular e Tablet) -->
<div class="controls-wrapper">
    <div class="dpad">
        <div></div>
        <button class="ctrl-btn" onclick="changeDir(0, -1)" aria-label="Cima">⬆️</button>
        <div></div>
        <button class="ctrl-btn" onclick="changeDir(-1, 0)" aria-label="Esquerda">⬅️</button>
        <button class="ctrl-btn" onclick="changeDir(0, 1)" aria-label="Baixo">⬇️</button>
        <button class="ctrl-btn" onclick="changeDir(1, 0)" aria-label="Direita">➡️</button>
    </div>
    <div class="action-btns">
        <button class="action-btn btn-color" onclick="changeColor()">🎨 Cor (C)</button>
        <button class="action-btn btn-start" onclick="startOrReset()">▶️ Iniciar / Reiniciar</button>
    </div>
</div>

<script>
    const canvas = document.getElementById("gameCanvas");
    const ctx = canvas.getContext("2d");
    const scoreEl = document.getElementById("score");
    const speedEl = document.getElementById("speed-display");
    const colorNameEl = document.getElementById("color-name");
    const overlay = document.getElementById("overlay");
    const finalScoreEl = document.getElementById("final-score");

    const gridSize = 20;
    const tileCount = canvas.width / gridSize;

    // Paleta de cores para a cobrinha (Tecla C)
    const snakeColors = [
        { name: "Verde", head: "#a6e3a1", body: "#40a02b" },
        { name: "Azul", head: "#89dceb", body: "#1e66f5" },
        { name: "Roxa", head: "#cba6f7", body: "#8839ef" },
        { name: "Laranja", head: "#fab387", body: "#fe640b" },
        { name: "Rosa", head: "#f5c2e7", body: "#ea76cb" }
    ];
    let currentColorIdx = 0;

    // Frutas variadas
    const fruits = ["🍎", "🍌", "🍓", "🍇", "🍉", "🍒", "🍊"];
    let currentFruit = { x: 15, y: 10, emoji: "🍎" };

    // Estado do jogo
    let snake = [{ x: 10, y: 10 }];
    let dx = 0;
    let dy = 0;
    let nextDx = 0;
    let nextDy = 0;
    let score = 0;
    let isRunning = false;
    let isGameOver = false;
    let baseDelay = 220; // Começa devagar (ms por movimento)
    let currentDelay = baseDelay;
    let gameLoopTimeout = null;

    // Obstáculos do labirinto (paredes internas simples e abertas para atravessar as bordas se desejar)
    const mazeWalls = [
        {x: 4, y: 4}, {x: 5, y: 4}, {x: 6, y: 4},
        {x: 13, y: 4}, {x: 14, y: 4}, {x: 15, y: 4},
        {x: 4, y: 15}, {x: 5, y: 15}, {x: 6, y: 15},
        {x: 13, y: 15}, {x: 14, y: 15}, {x: 15, y: 15}
    ];

    function spawnFruit() {
        let valid = false;
        while (!valid) {
            let fx = Math.floor(Math.random() * tileCount);
            let fy = Math.floor(Math.random() * tileCount);
            let onSnake = snake.some(s => s.x === fx && s.y === fy);
            let onWall = mazeWalls.some(w => w.x === fx && w.y === fy);
            if (!onSnake && !onWall) {
                currentFruit = {
                    x: fx,
                    y: fy,
                    emoji: fruits[Math.floor(Math.random() * fruits.length)]
                };
                valid = true;
            }
        }
    }

    function changeColor() {
        currentColorIdx = (currentColorIdx + 1) % snakeColors.length;
        const c = snakeColors[currentColorIdx];
        colorNameEl.textContent = c.name;
        colorNameEl.style.color = c.head;
        draw();
    }

    function changeDir(newDx, newDy) {
        if (isGameOver) return;
        // Impede dar ré direta se a cobra já tem tamanho > 1
        if (snake.length > 1 && newDx === -dx && newDy === -dy) return;
        nextDx = newDx;
        nextDy = newDy;
        if (!isRunning) {
            isRunning = true;
            dx = nextDx;
            dy = nextDy;
        }
    }

    function startOrReset() {
        if (isGameOver) {
            resetGame();
        } else if (!isRunning) {
            changeDir(1, 0); // Inicia indo para a direita
        } else {
            resetGame();
        }
    }

    function resetGame() {
        clearTimeout(gameLoopTimeout);
        snake = [{ x: 10, y: 10 }];
        dx = 0;
        dy = 0;
        nextDx = 0;
        nextDy = 0;
        score = 0;
        currentDelay = baseDelay;
        isRunning = false;
        isGameOver = false;
        scoreEl.textContent = "0";
        speedEl.textContent = "1.0x";
        overlay.style.display = "none";
        spawnFruit();
        draw();
        loop();
    }

    function update() {
        if (!isRunning || isGameOver) return;

        dx = nextDx;
        dy = nextDy;

        let head = { x: snake[0].x + dx, y: snake[0].y + dy };

        // Atravessa as bordas externas (wrap-around) para não morrer na parede externa
        if (head.x < 0) head.x = tileCount - 1;
        if (head.x >= tileCount) head.x = 0;
        if (head.y < 0) head.y = tileCount - 1;
        if (head.y >= tileCount) head.y = 0;

        // Colisão consigo mesma (Fim de Jogo)
        if (snake.some(segment => segment.x === head.x && segment.y === head.y)) {
            gameOver();
            return;
        }

        // Se bater no bloco interno do labirinto, apenas desliza/rebate ou encerra?
        // Como o pedido especificou "quando colidir com ela mesma o jogo se encerra",
        // os blocos do labirinto apenas servem de obstáculo visual/contorno (não matam, apenas não deixam entrar)
        if (mazeWalls.some(w => w.x === head.x && w.y === head.y)) {
            return; 
        }

        snake.unshift(head);

        // Verifica se comeu a fruta
        if (head.x === currentFruit.x && head.y === currentFruit.y) {
            score += 1;
            scoreEl.textContent = score;
            // Aumenta a velocidade progressivamente (diminui o delay até o limite de 60ms)
            currentDelay = Math.max(60, baseDelay - (score * 8));
            let speedMult = (baseDelay / currentDelay).toFixed(1);
            speedEl.textContent = speedMult + "x";
            spawnFruit();
        } else {
            snake.pop();
        }
    }

    function gameOver() {
        isGameOver = true;
        isRunning = false;
        finalScoreEl.textContent = score;
        overlay.style.display = "flex";
    }

    function draw() {
        // Fundo com grade sutil
        ctx.fillStyle = "#11111b";
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.strokeStyle = "#1e1e2e";
        ctx.lineWidth = 1;
        for (let i = 0; i < tileCount; i++) {
            ctx.beginPath();
            ctx.moveTo(i * gridSize, 0);
            ctx.lineTo(i * gridSize, canvas.height);
            ctx.stroke();
            ctx.beginPath();
            ctx.moveTo(0, i * gridSize);
            ctx.lineTo(canvas.width, i * gridSize);
            ctx.stroke();
        }

        // Desenha as paredes do labirinto
        ctx.fillStyle = "#45475a";
        ctx.strokeStyle = "#585b70";
        mazeWalls.forEach(w => {
            ctx.fillRect(w.x * gridSize + 1, w.y * gridSize + 1, gridSize - 2, gridSize - 2);
            ctx.strokeRect(w.x * gridSize + 1, w.y * gridSize + 1, gridSize - 2, gridSize - 2);
        });

        // Desenha a fruta
        ctx.font = "16px Arial";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(
            currentFruit.emoji,
            currentFruit.x * gridSize + gridSize / 2,
            currentFruit.y * gridSize + gridSize / 2 + 1
        );

        // Desenha a cobrinha
        const c = snakeColors[currentColorIdx];
        snake.forEach((segment, index) => {
            ctx.fillStyle = index === 0 ? c.head : c.body;
            ctx.beginPath();
            ctx.roundRect(
                segment.x * gridSize + 1,
                segment.y * gridSize + 1,
                gridSize - 2,
                gridSize - 2,
                index === 0 ? 6 : 4
            );
            ctx.fill();
        });

        // Mensagem inicial enquanto estiver parada
        if (!isRunning && !isGameOver) {
            ctx.fillStyle = "rgba(255, 255, 255, 0.7)";
            ctx.font = "bold 14px sans-serif";
            ctx.fillText("Pressione W, A, S, D ou Setas para começar", canvas.width / 2, 30);
        }
    }

    function loop() {
        update();
        draw();
        gameLoopTimeout = setTimeout(loop, currentDelay);
    }

    // Controles do Teclado
    window.addEventListener("keydown", (e) => {
        const key = e.key.toLowerCase();
        // Evita rolagem da página com as setas
        if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].includes(key)) {
            e.preventDefault();
        }

        if (key === "arrowup" || key === "w") changeDir(0, -1);
        else if (key === "arrowdown" || key === "s") changeDir(0, 1);
        else if (key === "arrowleft" || key === "a") changeDir(-1, 0);
        else if (key === "arrowright" || key === "d") changeDir(1, 0);
        else if (key === "c") changeColor();
        else if (key === "enter") resetGame();
    });

    // Inicia o jogo parado aguardando o primeiro comando
    spawnFruit();
    draw();
    loop();
</script>
</body>
</html>
"""

# Renderiza o jogo dentro do Streamlit
components.html(game_html, height=620, scrolling=False)

# Painel inferior demonstrando o uso de Pandas (estrutura tabular/3D de métricas)
with st.expander("📊 Tabela de Referência (Pandas - Eixos Fase / Frutas / Velocidade)"):
    st.dataframe(st.session_state.historico, use_container_width=True)
