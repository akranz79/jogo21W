let deck = [];
let money = 100;
let wins = 0, losses = 0, draws = 0;
let currentBet = 0;
let playerScore = 0, dealerScore = 0;
let playerName = "Anônimo";
let playerHand = [];
let dealerHand = [];
let dealerRevealed = false;
let lastLevelName = "Iniciante";

const LEVELS = [
    { min: 0, name: "Iniciante" },
    { min: 500, name: "Apostador" },
    { min: 2000, name: "Profissional" },
    { min: 10000, name: "Magnata" },
    { min: 50000, name: "Lenda do Cassino" }
];

const CARD_IMG_URL = "https://deckofcardsapi.com/static/img/";

// Inicialização
window.onload = () => {
    playerName = prompt("Seu nome:", "Jogador 1") || "Anônimo";
    document.getElementById('player-name').innerText = playerName;
    resetDeck();
    updateUI();
};

function resetDeck() {
    const suits = ['H', 'D', 'C', 'S']; // Hearts, Diamonds, Clubs, Spades
    const values = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '0', 'J', 'Q', 'K'];
    deck = [];
    for (let s of suits) {
        for (let i = 0; i < values.length; i++) {
            // Armazena o código da carta (ex: 'AD' para Ás de Ouros) e seu valor numérico
            deck.push({ code: values[i] + s, value: i + 1 });
        }
    }
    // Shuffle básico
    deck.sort(() => Math.random() - 0.5);
}

function drawCard() {
    if (deck.length < 10) {
        alert("Embaralhando novo deck...");
        resetDeck();
    }
    return deck.pop();
}

// Função auxiliar para calcular o valor total de uma mão (lidando melhor com Áses)
function getHandScore(hand) {
    let score = 0;
    let aces = 0;
    hand.forEach(card => {
        let val = card.value;
        if (val > 10) score += 10;
        else if (val === 1) { aces++; score += 11; }
        else score += val;
    });
    while (score > 21 && aces > 0) { score -= 10; aces--; }
    return score;
}

function renderCards(containerId, hand, revealed = true) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';
    hand.forEach((card, index) => {
        const cardDiv = document.createElement('div');
        cardDiv.className = 'card';
        
        // Lógica de virada:
        // - Cartas do jogador sempre viradas (flipped)
        // - Cartas do dealer: a segunda em diante sempre virada. A primeira só se revealed for true.
        const shouldBeFlipped = (containerId === 'cards-jogador') || 
                                (containerId === 'cards-dealer' && (index > 0 || revealed));

        cardDiv.innerHTML = `
            <div class="card-inner">
                <div class="card-back">
                    <img src="https://deckofcardsapi.com/static/img/back.png" class="card-img-inner">
                </div>
                <div class="card-front">
                    <img src="${CARD_IMG_URL}${card.code}.png" class="card-img-inner">
                </div>
            </div>
        `;

        container.appendChild(cardDiv);
        
        // Um pequeno delay para disparar a animação de CSS se o elemento acabou de ser criado
        if (shouldBeFlipped) {
            setTimeout(() => cardDiv.classList.add('flipped'), 50);
        }
    });
}

function checkLevel() {
    const currentLevel = [...LEVELS].reverse().find(l => money >= l.min) || LEVELS[0];

    if (currentLevel.name !== lastLevelName) {
        // Pequeno delay para não bloquear a renderização do saldo antes do alert
        setTimeout(() => alert(`🎉 CONQUISTA: Você agora é um ${currentLevel.name}!`), 100);
        lastLevelName = currentLevel.name;
    }
    return currentLevel;
}

function updateUI() {
    const level = checkLevel();
    const container = document.querySelector('.container');
    
    // Otimização: Só altera classes se o nível mudou
    const levelIndex = LEVELS.indexOf(level);
    container.className = 'container'; // Reseta classes
    container.classList.add(`level-theme-${levelIndex}`);

    document.getElementById('stats').innerText = `Vitórias: ${wins} | Derrotas: ${losses} | Empates: ${draws}`;
    document.getElementById('wallet').innerText = `Saldo: R$ ${money}`;
    document.getElementById('level').innerText = `Patente: ${level.name}`;
    document.getElementById('score-jogador').innerText = `Sua Pontuação: ${playerScore}`;

    // Lógica de exibição do score do Dealer
    if (!dealerRevealed && dealerHand.length > 0) {
        const visibleScore = getHandScore([dealerHand[1]]);
        document.getElementById('score-dealer').innerText = `Dealer: ? + ${visibleScore}`;
    } else {
        document.getElementById('score-dealer').innerText = `Dealer: ${dealerScore > 0 ? dealerScore : '?'}`;
    }

    renderCards('cards-jogador', playerHand);
    renderCards('cards-dealer', dealerHand, dealerRevealed);

    const inGame = currentBet > 0;
    document.getElementById('btn-aposta').disabled = inGame;
    document.getElementById('btn-pedir').disabled = !inGame;
    document.getElementById('btn-parar').disabled = !inGame;
}

document.getElementById('btn-aposta').onclick = () => {
    let val = parseInt(prompt(`Quanto deseja apostar?\n(Saldo: R$${money})`));
    if (val > 0 && val <= money) {
        currentBet = val;
        money -= val;
        playerHand = [];
        dealerHand = [];
        dealerRevealed = false;

        // Distribuição inicial: 2 para jogador, 2 para dealer
        playerHand.push(drawCard(), drawCard());
        dealerHand.push(drawCard(), drawCard());

        playerScore = getHandScore(playerHand);
        dealerScore = getHandScore(dealerHand);

        updateUI();

        // Verifica se o jogador já começou com 21
        if (playerScore === 21) finalizarRodada();
    } else {
        alert("Aposta inválida!");
    }
};

document.getElementById('btn-pedir').onclick = () => {
    let card = drawCard();
    playerHand.push(card);
    playerScore = getHandScore(playerHand);
    updateUI();
    if (playerScore > 21) finalizarRodada();
};

document.getElementById('btn-parar').onclick = () => {
    while (dealerScore < 17) {
        let card = drawCard();
        dealerHand.push(card);
        dealerScore = getHandScore(dealerHand);
    }
    dealerRevealed = true;
    finalizarRodada();
};

function finalizarRodada() {
    dealerRevealed = true;
    let msg = "";
    if (playerScore > 21) {
        losses++;
        msg = "Você ESTOUROU! Dealer vence.";
    } else if (dealerScore > 21) {
        wins++;
        money += currentBet * 2;
        msg = "Dealer ESTOUROU! Você venceu!";
    } else if (playerScore > dealerScore) {
        wins++;
        money += currentBet * 2;
        msg = `Você venceu com ${playerScore}!`;
    } else if (dealerScore > playerScore) {
        losses++;
        msg = `Dealer venceu com ${dealerScore}.`;
    } else {
        draws++;
        money += currentBet;
        msg = "Empate!";
    }

    updateUI();
    
    setTimeout(() => {
        alert(msg);
        resetRoundState();
        updateUI();
        verificarFimDeJogo();
    }, 600); // Aguarda a animação das cartas terminar
}

function resetRoundState() {
    currentBet = 0;
    playerScore = 0;
    dealerScore = 0;
    playerHand = [];
    dealerHand = [];
    dealerRevealed = false;
}

function verificarFimDeJogo() {
    if (money <= 0) {
        alert("FALÊNCIA! Seu dinheiro acabou.");
        salvarNoRanking();
        location.reload(); // Reinicia o jogo
    }
}

function salvarNoRanking() {
    let ranking = JSON.parse(localStorage.getItem('ranking') || "[]");
    ranking.push({
        nome: playerName,
        vitorias: wins,
        dinheiro: money
    });
    localStorage.setItem('ranking', JSON.stringify(ranking));
    
    let rankingStr = "RANKING ATUAL:\n";
    ranking.forEach(r => {
        rankingStr += `${r.nome} | Vitórias: ${r.vitorias} | R$ ${r.dinheiro}\n`;
    });
    alert(rankingStr);
}
