import pygame
import sys
import random
from collections import deque

CELL_ROWS = 15
CELL_COLS = 25
TILE = 24

def generate_maze(cell_rows, cell_cols):
    grid_rows = cell_rows * 2 + 1
    grid_cols = cell_cols * 2 + 1
    grid = [['#' for _ in range(grid_cols)] for _ in range(grid_rows)]

    for r in range(cell_rows):
        for c in range(cell_cols):
            grid[r*2+1][c*2+1] = ' '

    visited = [[False]*cell_cols for _ in range(cell_rows)]
    stack = [(0, 0)]
    visited[0][0] = True

    dirs = [(-1,0, -1,0), (1,0, 1,0), (0,-1, 0,-1), (0,1, 0,1)]

    while stack:
        r, c = stack[-1]
        neighbors = []
        for dr, dc, wr, wc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < cell_rows and 0 <= nc < cell_cols and not visited[nr][nc]:
                neighbors.append((nr, nc, wr, wc))
        if neighbors:
            nr, nc, wr, wc = random.choice(neighbors)
            wall_r = r*2+1 + wr
            wall_c = c*2+1 + wc
            grid[wall_r][wall_c] = ' '
            visited[nr][nc] = True
            stack.append((nr, nc))
        else:
            stack.pop()

    return grid

def find_farthest_cell(grid):
    cell_rows = (len(grid)-1)//2
    cell_cols = (len(grid[0])-1)//2
    start = (0, 0)
    q = deque([start])
    dist = {start: 0}
    parent = {start: None}
    while q:
        r, c = q.popleft()
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < cell_rows and 0 <= nc < cell_cols and (nr, nc) not in dist:
                wall_r = r*2+1 + dr
                wall_c = c*2+1 + dc
                if grid[wall_r][wall_c] == ' ':
                    dist[(nr,nc)] = dist[(r,c)] + 1
                    parent[(nr,nc)] = (r,c)
                    q.append((nr,nc))
    farthest = max(dist.items(), key=lambda x: x[1])[0]
    return farthest, dist

def grid_coords_from_cell(cell_r, cell_c):
    return cell_c*2+1, cell_r*2+1

grid = generate_maze(CELL_ROWS, CELL_COLS)

start_cell = (0, 0)
start_x, start_y = grid_coords_from_cell(*start_cell)
grid[start_y][start_x] = 'P'

farthest_cell, distances = find_farthest_cell(grid)
end_x, end_y = grid_coords_from_cell(*farthest_cell)
grid[end_y][end_x] = 'E'

ROWS = len(grid)
COLS = len(grid[0])

pygame.init()
screen = pygame.display.set_mode((COLS * TILE, ROWS * TILE))
pygame.display.set_caption("Maze — guaranteed solvable")
clock = pygame.time.Clock()

px = py = None
for y in range(ROWS):
    for x in range(COLS):
        if grid[y][x] == 'P':
            px, py = x, y
            grid[y][x] = ' '
            break
    if px is not None:
        break

COLOR_BG = (80, 80, 80)
COLOR_WALL = (20, 20, 20)
COLOR_PLAYER = (0, 90, 255)
COLOR_EXIT = (0, 200, 0)

def draw():
    screen.fill(COLOR_BG)
    for y in range(ROWS):
        for x in range(COLS):
            cell = grid[y][x]
            rect = pygame.Rect(x*TILE, y*TILE, TILE, TILE)
            if cell == '#':
                pygame.draw.rect(screen, COLOR_WALL, rect)
            elif cell == 'E':
                pygame.draw.rect(screen, COLOR_EXIT, rect)
    pygame.draw.rect(screen, COLOR_PLAYER, (px*TILE, py*TILE, TILE, TILE))
    pygame.display.flip()

while True:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            dx = dy = 0
            if event.key in (pygame.K_w, pygame.K_UP): dy = -1
            elif event.key in (pygame.K_s, pygame.K_DOWN): dy = 1
            elif event.key in (pygame.K_a, pygame.K_LEFT): dx = -1
            elif event.key in (pygame.K_d, pygame.K_RIGHT): dx = 1

            nx = px + dx
            ny = py + dy
            if 0 <= ny < ROWS and 0 <= nx < COLS and grid[ny][nx] != '#':
                px, py = nx, ny
                if grid[ny][nx] == 'E':
                    print("Лабіринт пройдено!")
                    pygame.quit()
                    sys.exit()
    draw()