import random
import sys

class Minesweeper:
    def __init__(self, rows=9, cols=9, mines=10):
        self.rows = rows
        self.cols = cols
        self.mines = min(mines, rows * cols - 1)
        self._init_board()

    def _init_board(self):
        self.mine_grid = [[False] * self.cols for _ in range(self.rows)]
        self.visible = [[False] * self.cols for _ in range(self.rows)]
        self.flagged = [[False] * self.cols for _ in range(self.rows)]
        self.adj = [[0] * self.cols for _ in range(self.rows)]
        self.first_move = True
        self.game_over = False
        self._place_mines_random()

    def _place_mines_random(self):
        # mines placed later on first move so first move is always safe
        pass

    def _place_mines_avoiding(self, safe_r, safe_c):
        # place mines avoiding the cell (safe_r, safe_c) and its neighbors
        positions = [(r, c) for r in range(self.rows) for c in range(self.cols)]
        # remove safe cell and neighbors
        safe_set = {(safe_r + dr, safe_c + dc) for dr in (-1,0,1) for dc in (-1,0,1)}
        positions = [p for p in positions if p not in safe_set]
        random.shuffle(positions)
        for i in range(self.mines):
            r, c = positions[i]
            self.mine_grid[r][c] = True
        self._compute_adjacency()

    def _compute_adjacency(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.mine_grid[r][c]:
                    self.adj[r][c] = -1
                    continue
                count = 0
                for dr in (-1,0,1):
                    for dc in (-1,0,1):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < self.rows and 0 <= nc < self.cols:
                            if self.mine_grid[nr][nc]:
                                count += 1
                self.adj[r][c] = count

    def reveal(self, r, c):
        if self.game_over or self.flagged[r][c] or self.visible[r][c]:
            return
        if self.first_move:
            self._place_mines_avoiding(r, c)
            self.first_move = False
        if self.mine_grid[r][c]:
            self.visible[r][c] = True
            self.game_over = True
            return
        self._flood_fill(r, c)
        if self._check_win():
            self.game_over = True

    def toggle_flag(self, r, c):
        if self.game_over or self.visible[r][c]:
            return
        self.flagged[r][c] = not self.flagged[r][c]

    def _flood_fill(self, r, c):
        stack = [(r,c)]
        while stack:
            cr, cc = stack.pop()
            if self.visible[cr][cc] or self.flagged[cr][cc]:
                continue
            self.visible[cr][cc] = True
            if self.adj[cr][cc] == 0:
                for dr in (-1,0,1):
                    for dc in (-1,0,1):
                        nr, nc = cr + dr, cc + dc
                        if 0 <= nr < self.rows and 0 <= nc < self.cols:
                            if not self.visible[nr][nc] and not self.mine_grid[nr][nc]:
                                stack.append((nr,nc))

    def _check_win(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if not self.mine_grid[r][c] and not self.visible[r][c]:
                    return False
        return True

    def reveal_all(self):
        for r in range(self.rows):
            for c in range(self.cols):
                self.visible[r][c] = True

    def display(self):
        # header
        sys.stdout.write("    ")
        for c in range(self.cols):
            sys.stdout.write(f"{c+1:2d} ")
        sys.stdout.write("\n   +" + "---"*self.cols + "+\n")
        for r in range(self.rows):
            sys.stdout.write(f"{r+1:2d} |")
            for c in range(self.cols):
                ch = "?"
                if self.visible[r][c]:
                    if self.mine_grid[r][c]:
                        ch = "*"
                    else:
                        ch = str(self.adj[r][c]) if self.adj[r][c] > 0 else " "
                else:
                    if self.flagged[r][c]:
                        ch = "F"
                    else:
                        ch = "#"
                sys.stdout.write(f" {ch} ")
            sys.stdout.write("|\n")
        sys.stdout.write("   +" + "---"*self.cols + "+\n")

def prompt_size():
    try:
        inp = input("Tamaño (filas columnas minas) [por defecto 9 9 10]: ").strip()
        if not inp:
            return 9,9,10
        parts = inp.split()
        if len(parts) == 1:
            r = int(parts[0]); return r, r, max(1, (r*r)//10)
        r, c, *rest = parts
        r = int(r); c = int(c)
        m = int(rest[0]) if rest else max(1, (r*c)//10)
        return r, c, m
    except Exception:
        print("Entrada inválida, usando valores por defecto.")
        return 9,9,10

def parse_command(s):
    s = s.strip().lower()
    if s in ("q","quit","salir"):
        return ("quit",)
    if s in ("h","help","?"):
        return ("help",)
    parts = s.split()
    if not parts:
        return None
    cmd = parts[0]
    if cmd in ("r","reveal","m","destapar"):
        if len(parts) >= 3:
            try:
                r = int(parts[1]) - 1
                c = int(parts[2]) - 1
                return ("reveal", r, c)
            except:
                return None
    if cmd in ("f","flag","bandera"):
        if len(parts) >= 3:
            try:
                r = int(parts[1]) - 1
                c = int(parts[2]) - 1
                return ("flag", r, c)
            except:
                return None
    # allow direct "r c" to reveal
    if len(parts) == 2:
        try:
            r = int(parts[0]) - 1
            c = int(parts[1]) - 1
            return ("reveal", r, c)
        except:
            pass
    return None

def print_help():
    print("Comandos:")
    print("  r fila col    - destapar casilla (ej: r 3 4)")
    print("  f fila col    - poner/quitar bandera")
    print("  fila col      - atajo para destapar")
    print("  q             - salir")
    print("  h             - ayuda")

def main():
    print("Buscaminas - consola")
    rows, cols, mines = prompt_size()
    game = Minesweeper(rows, cols, mines)
    print(f"Tablero {rows}x{cols} con {mines} minas. Usa 'h' para ayuda.")
    while True:
        game.display()
        if game.game_over:
            if game._check_win():
                print("¡Has ganado! 🎉")
            else:
                game.reveal_all()
                game.display()
                print("¡Boom! Has explotado. Fin del juego.")
            break
        s = input("Comando: ")
        cmd = parse_command(s)
        if not cmd:
            print("Comando no válido. Escribe 'h' para ayuda.")
            continue
        if cmd[0] == "quit":
            print("Saliendo.")
            break
        if cmd[0] == "help":
            print_help()
            continue
        if cmd[0] in ("reveal","flag"):
            _, r, c = cmd
            if not (0 <= r < game.rows and 0 <= c < game.cols):
                print("Coordenadas fuera de rango.")
                continue
            if cmd[0] == "reveal":
                game.reveal(r, c)
            else:
                game.toggle_flag(r, c)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrumpido. Adiós.")