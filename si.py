import math
import random

def print_board(b):
    def cell(i):
        return b[i] if b[i] != ' ' else str(i+1)
    print()
    print(f" {cell(0)} | {cell(1)} | {cell(2)} ")
    print("---+---+---")
    print(f" {cell(3)} | {cell(4)} | {cell(5)} ")
    print("---+---+---")
    print(f" {cell(6)} | {cell(7)} | {cell(8)} ")
    print()

def check_winner(b):
    wins = [(0,1,2),(3,4,5),(6,7,8),
            (0,3,6),(1,4,7),(2,5,8),
            (0,4,8),(2,4,6)]
    for a,s,c in wins:
        if b[a] == b[s] == b[c] and b[a] != ' ':
            return b[a]
    if ' ' not in b:
        return 'D'  # Draw
    return None

def available_moves(b):
    return [i for i,x in enumerate(b) if x == ' ']

def minimax(b, player, ai_player, human_player):
    winner = check_winner(b)
    if winner == ai_player:
        return 1
    if winner == human_player:
        return -1
    if winner == 'D':
        return 0

    moves = available_moves(b)
    if player == ai_player:
        best = -math.inf
        for m in moves:
            b[m] = ai_player
            score = minimax(b, human_player, ai_player, human_player)
            b[m] = ' '
            if score > best:
                best = score
        return best
    else:
        best = math.inf
        for m in moves:
            b[m] = human_player
            score = minimax(b, ai_player, ai_player, human_player)
            b[m] = ' '
            if score < best:
                best = score
        return best

def best_move(b, ai_player, human_player):
    best_score = -math.inf
    move = None
    for m in available_moves(b):
        b[m] = ai_player
        score = minimax(b, human_player, ai_player, human_player)
        b[m] = ' '
        if score > best_score:
            best_score = score
            move = m
    return move

def get_ai_move_by_difficulty(b, ai_player, human_player, difficulty):
    """Devuelve la jugada de la IA según la dificultad elegida.
    difficulty: '1' = Fácil (aleatorio), '2' = Medio (mezcla), '3' = Difícil (minimax perfecto)
    """
    moves = available_moves(b)
    if not moves:
        return None
    if difficulty == '1':
        # Fácil: movimiento totalmente aleatorio
        return random.choice(moves)
    elif difficulty == '2':
        # Medio: con probabilidad 0.65 toma la mejor jugada, si no elige aleatoria
        if random.random() < 0.65:
            m = best_move(b, ai_player, human_player)
            if m is not None:
                return m
        return random.choice(moves)
    else:
        # Difícil (por defecto): Minimax perfecto
        return best_move(b, ai_player, human_player)

def human_turn(b, human_player):
    while True:
        try:
            pos = input(f"Tu turno ({human_player}). Elige casilla (1-9) o q para salir: ").strip()
            if pos.lower() == 'q':
                print("Saliendo...")
                exit(0)
            pos = int(pos) - 1
            if pos not in range(9):
                print("Número inválido. Elige 1-9.")
                continue
            if b[pos] != ' ':
                print("Casilla ocupada. Elige otra.")
                continue
            return pos
        except ValueError:
            print("Entrada inválida. Escribe un número del 1 al 9.")

def main():
    print("3 en raya contra IA.")

    while True:
        board = [' '] * 9
        human_player = ''
        while human_player not in ('X','O'):
            human_player = input("¿Quieres ser X u O? (X empieza): ").upper().strip()
        ai_player = 'O' if human_player == 'X' else 'X'

        difficulty = ''
        while difficulty not in ('1','2','3'):
            print("Elige dificultad de la IA:")
            print("  1) Fácil  - movimientos aleatorios")
            print("  2) Medio  - mezcla: a veces óptima, a veces aleatoria")
            print("  3) Difícil- IA perfecta (Minimax)")
            difficulty = input("Selecciona 1, 2 o 3: ").strip()

        turn = 'X'  # X siempre empieza

        print_board(board)
        while True:
            if turn == human_player:
                pos = human_turn(board, human_player)
                board[pos] = human_player
            else:
                print(f"Turno de la IA ({ai_player})...")
                m = get_ai_move_by_difficulty(board, ai_player, human_player, difficulty)
                if m is None:
                    # fallback: choose first available
                    m = available_moves(board)[0]
                board[m] = ai_player

            print_board(board)
            winner = check_winner(board)
            if winner:
                if winner == 'D':
                    print("Empate.")
                else:
                    print("Gana la IA." if winner == ai_player else "¡Has ganado!")
                break
            turn = 'O' if turn == 'X' else 'X'

        again = input("¿Volver a jugar? (s/n): ").lower().strip()
        if again != 's':
            print("Hasta luego.")
            break

if __name__ == "__main__":
    main()