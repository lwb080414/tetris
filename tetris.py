# -*- coding: utf-8 -*-
"""
俄罗斯方块 (Tetris)
- 标准 10x20 棋盘
- 7 种经典方块
- 旋转 / 左右移动 / 软降 / 硬降
- 消行计分 / 等级提升 / 速度加快
- 下一块预览
- 暂停 / 重新开始
- 纯 tkinter 实现，零第三方依赖
"""

import random
import tkinter as tk

# ---------------------------------------------------------------------------
# 常量
# ---------------------------------------------------------------------------
COLS = 10          # 棋盘列数
ROWS = 20          # 棋盘行数
CELL = 30          # 每个格子像素大小
SIDE_PANEL = 6     # 右侧信息面板占用的格子宽度

# 每种方块的形状与颜色（颜色为 RGB 字符串，用于 Canvas fill）
SHAPES = {
    'I': [[1, 1, 1, 1]],
    'O': [[1, 1],
          [1, 1]],
    'T': [[0, 1, 0],
          [1, 1, 1]],
    'S': [[0, 1, 1],
          [1, 1, 0]],
    'Z': [[1, 1, 0],
          [0, 1, 1]],
    'J': [[1, 0, 0],
          [1, 1, 1]],
    'L': [[0, 0, 1],
          [1, 1, 1]],
}

COLORS = {
    'I': '#00d4d4',
    'O': '#f5e042',
    'T': '#a05ee8',
    'S': '#5ee85e',
    'Z': '#e85e5e',
    'J': '#5e8ce8',
    'L': '#e8a05e',
}

BG_COLOR      = '#10141a'
GRID_COLOR    = '#232a36'
PANEL_COLOR   = '#1a2029'
TEXT_COLOR    = '#e8ecf4'
MUTED_COLOR   = '#8b93a3'
HIGHLIGHT     = '#ffd24d'

# 每个等级对应的下落速度（毫秒）
LEVEL_SPEED = {
    1: 900, 2: 800, 3: 700, 4: 600, 5: 500,
    6: 400, 7: 333, 8: 280, 9: 233, 10: 200,
}


class Tetris:
    """俄罗斯方块核心逻辑（不依赖 GUI）"""

    def __init__(self):
        self.reset()

    def reset(self):
        self.board = [[0] * COLS for _ in range(ROWS)]
        self.score = 0
        self.lines = 0
        self.level = 1
        self.game_over = False
        self.current = self._spawn()
        self.next = self._spawn()
        self.paused = False

    # -- 生成方块 ----------------------------------------------------------
    def _spawn(self):
        """随机生成一个方块：类型 + 形状 + 初始位置"""
        name = random.choice(list(SHAPES.keys()))
        shape = [row[:] for row in SHAPES[name]]
        # 初始 x 位置：让方块大致居中
        x = (COLS - len(shape[0])) // 2
        return {'name': name, 'shape': shape, 'x': x, 'y': 0}

    def _new_piece(self):
        self.current = self.next
        self.next = self._spawn()
        # 若新方块一出生就与已有格子重叠 => 游戏结束
        if self._collides(self.current['shape'], self.current['x'], self.current['y']):
            self.game_over = True

    # -- 碰撞检测 ----------------------------------------------------------
    def _collides(self, shape, x, y):
        for r, row in enumerate(shape):
            for c, val in enumerate(row):
                if not val:
                    continue
                bx, by = x + c, y + r
                if bx < 0 or bx >= COLS or by >= ROWS:
                    return True
                if by >= 0 and self.board[by][bx]:
                    return True
        return False

    # -- 操作 ---------------------------------------------------------------
    def move(self, dx, dy):
        if self.game_over:
            return False
        if self._collides(self.current['shape'],
                          self.current['x'] + dx,
                          self.current['y'] + dy):
            return False
        self.current['x'] += dx
        self.current['y'] += dy
        return True

    def rotate(self):
        """顺时针旋转，带简单踢墙（尝试向左/向右偏移）"""
        if self.game_over:
            return
        shape = self.current['shape']
        rotated = [list(row) for row in zip(*shape[::-1])]
        for shift in (0, -1, 1, -2, 2):
            if not self._collides(rotated, self.current['x'] + shift, self.current['y']):
                self.current['shape'] = rotated
                self.current['x'] += shift
                return

    def hard_drop(self):
        if self.game_over:
            return
        while not self._collides(self.current['shape'],
                                 self.current['x'],
                                 self.current['y'] + 1):
            self.current['y'] += 1
        self._lock_piece()
        self._new_piece()
        self._check_game_over()

    def soft_drop(self):
        if self.game_over:
            return
        if not self.move(0, 1):
            self._lock_piece()
            self._new_piece()
            self._check_game_over()

    def tick(self):
        """重力下落一格，由定时器驱动"""
        if self.game_over or self.paused:
            return
        if not self.move(0, 1):
            self._lock_piece()
            self._new_piece()
            self._check_game_over()

    # -- 消行与锁定 ----------------------------------------------------------
    def _lock_piece(self):
        shape = self.current['shape']
        x, y = self.current['x'], self.current['y']
        for r, row in enumerate(shape):
            for c, val in enumerate(row):
                if val and 0 <= y + r < ROWS and 0 <= x + c < COLS:
                    self.board[y + r][x + c] = self.current['name']

    def _clear_lines(self):
        full = [r for r in range(ROWS) if all(self.board[r])]
        if not full:
            return
        for r in full:
            del self.board[r]
            self.board.insert(0, [0] * COLS)
        self.lines += len(full)
        # 计分：1/2/3/4 行分别 100/300/500/800 分，乘以等级
        bonus = {1: 100, 2: 300, 3: 500, 4: 800}.get(len(full), 100)
        self.score += bonus * self.level
        self.level = self.lines // 10 + 1

    def _check_game_over(self):
        if self.game_over:
            return
        if any(self.board[0]):
            self.game_over = True


class TetrisApp:
    """tkinter 界面封装"""

    def __init__(self, root):
        self.root = root
        self.game = Tetris()

        width = (COLS + SIDE_PANEL) * CELL
        height = ROWS * CELL
        self.root.title('俄罗斯方块 Tetris')
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=width, height=height,
                                bg=BG_COLOR, highlightthickness=0)
        self.canvas.pack()

        self.root.bind('<Left>', lambda e: self.game.move(-1, 0))
        self.root.bind('<Right>', lambda e: self.game.move(1, 0))
        self.root.bind('<Down>', lambda e: self.soft_drop())
        self.root.bind('<Up>', lambda e: self.game.rotate())
        self.root.bind('<space>', lambda e: self.hard_drop())
        self.root.bind('p', lambda e: self.toggle_pause())
        self.root.bind('r', lambda e: self.restart())

        # 初始重力定时器
        self.root.after(self._speed(), self._loop)

    # -- 速度与操作 ----------------------------------------------------------
    def _speed(self):
        return LEVEL_SPEED.get(self.game.level, 150)

    def _loop(self):
        if not self.game.game_over:
            self.game.tick()
            self._clear_lines()
            self.draw()
        else:
            self.draw()
        self.root.after(self._speed(), self._loop)

    def _clear_lines(self):
        # 逻辑消行放在 tick 之后统一处理
        self.game._clear_lines()

    def soft_drop(self):
        self.game.soft_drop()
        self.game.score += 1          # 软降小奖励
        self._clear_lines()
        self.draw()

    def hard_drop(self):
        before = self.game.current['y']
        self.game.hard_drop()
        dropped = self.game.current['y'] if not self.game.game_over else 0
        # 硬降奖励 = 下降格数
        self.game.score += 2
        self._clear_lines()
        self.draw()

    def toggle_pause(self):
        if self.game.game_over:
            return
        self.game.paused = not self.game.paused
        self.draw()

    def restart(self):
        self.game.reset()
        self.draw()

    # -- 绘制 ----------------------------------------------------------------
    def draw(self):
        c = self.canvas
        c.delete('all')
        g = self.game

        # 棋盘背景网格
        for r in range(ROWS):
            for col in range(COLS):
                x1, y1 = col * CELL, r * CELL
                x2, y2 = x1 + CELL, y1 + CELL
                c.create_rectangle(x1, y1, x2, y2, fill=BG_COLOR,
                                   outline=GRID_COLOR, width=1)

        # 已锁定方块
        for r in range(ROWS):
            for col in range(COLS):
                name = g.board[r][col]
                if name:
                    self._draw_block(col, r, COLORS[name])

        # 当前方块
        if not g.game_over:
            for r, row in enumerate(g.current['shape']):
                for col, val in enumerate(row):
                    if val:
                        bx = g.current['x'] + col
                        by = g.current['y'] + r
                        if by >= 0:
                            self._draw_block(bx, by, COLORS[g.current['name']])

        # 右侧面板
        self._draw_panel()

        # 提示 / 游戏结束遮罩
        if g.game_over:
            self._draw_overlay('游戏结束\nGame Over',
                               '按 R 重新开始')
        elif g.paused:
            self._draw_overlay('已暂停\nPaused', '按 P 继续')

    def _draw_block(self, x, y, color):
        x1, y1 = x * CELL, y * CELL
        x2, y2 = x1 + CELL, y1 + CELL
        self.canvas.create_rectangle(x1 + 1, y1 + 1, x2 - 1, y2 - 1,
                                     fill=color, outline='#000000', width=1)

    def _draw_panel(self):
        c = self.canvas
        g = self.game
        px = (COLS + 1) * CELL        # 面板起始 x
        py = CELL

        c.create_rectangle(px - CELL, 0, (COLS + SIDE_PANEL) * CELL, ROWS * CELL,
                           fill=PANEL_COLOR, outline=PANEL_COLOR)

        # 分数
        c.create_text(px, py, text='分数 SCORE', fill=MUTED_COLOR,
                      font=('Consolas', 10), anchor='nw')
        c.create_text(px, py + 20, text=str(g.score), fill=TEXT_COLOR,
                      font=('Consolas', 20), anchor='nw')

        # 行数
        c.create_text(px, py + 70, text='行数 LINES', fill=MUTED_COLOR,
                      font=('Consolas', 10), anchor='nw')
        c.create_text(px, py + 90, text=str(g.lines), fill=TEXT_COLOR,
                      font=('Consolas', 20), anchor='nw')

        # 等级
        c.create_text(px, py + 140, text='等级 LEVEL', fill=MUTED_COLOR,
                      font=('Consolas', 10), anchor='nw')
        c.create_text(px, py + 160, text=str(g.level), fill=HIGHLIGHT,
                      font=('Consolas', 20), anchor='nw')

        # 下一块预览
        c.create_text(px, py + 210, text='下一个 NEXT', fill=MUTED_COLOR,
                      font=('Consolas', 10), anchor='nw')
        next_shape = g.next['shape']
        nw = len(next_shape[0])
        off_x = px + (3 - nw) * CELL // 2
        off_y = py + 230
        for r, row in enumerate(next_shape):
            for col, val in enumerate(row):
                if val:
                    self._draw_block(off_x // CELL + col,
                                     off_y // CELL + r,
                                     COLORS[g.next['name']])

        # 操作说明
        tips = [
            ('← →', '移动'),
            ('↑', '旋转'),
            ('↓', '软降'),
            ('空格', '硬降'),
            ('P', '暂停'),
            ('R', '重开'),
        ]
        ty = py + 330
        c.create_text(px, ty, text='操作  Controls', fill=MUTED_COLOR,
                      font=('Consolas', 10), anchor='nw')
        for key, desc in tips:
            ty += 22
            c.create_text(px, ty, text=key, fill=TEXT_COLOR,
                          font=('Consolas', 10), anchor='nw')
            c.create_text(px + 70, ty, text=desc, fill=MUTED_COLOR,
                          font=('Consolas', 10), anchor='nw')

    def _draw_overlay(self, title, subtitle):
        c = self.canvas
        x0, y0 = 0, 0
        x1, y1 = COLS * CELL, ROWS * CELL
        c.create_rectangle(x0, y0, x1, y1, fill='#000000', stipple='gray50')
        c.create_text((x0 + x1) // 2, y0 + ROWS * CELL // 2 - 20,
                      text=title, fill=TEXT_COLOR, font=('Consolas', 28, 'bold'))
        c.create_text((x0 + x1) // 2, y0 + ROWS * CELL // 2 + 30,
                      text=subtitle, fill=MUTED_COLOR, font=('Consolas', 14))


def main():
    root = tk.Tk()
    app = TetrisApp(root)
    app.draw()
    root.mainloop()


if __name__ == '__main__':
    main()
