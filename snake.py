import random
import tkinter as tk


CELL_SIZE = 24
GRID_WIDTH = 24
GRID_HEIGHT = 18
BOARD_WIDTH = CELL_SIZE * GRID_WIDTH
BOARD_HEIGHT = CELL_SIZE * GRID_HEIGHT
TICK_MS = 120

BG_COLOR = "#11151c"
GRID_COLOR = "#1b2430"
SNAKE_COLOR = "#41d67a"
HEAD_COLOR = "#72f2a2"
FOOD_COLOR = "#ff6b6b"
TEXT_COLOR = "#f5f7fa"


class SnakeGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Snake")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        self.status_var = tk.StringVar()

        self.canvas = tk.Canvas(
            root,
            width=BOARD_WIDTH,
            height=BOARD_HEIGHT,
            bg=BG_COLOR,
            highlightthickness=0,
        )
        self.canvas.pack(padx=12, pady=(12, 6))

        self.status_label = tk.Label(
            root,
            textvariable=self.status_var,
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            font=("Microsoft YaHei UI", 11),
        )
        self.status_label.pack(pady=(0, 12))

        self.root.bind("<KeyPress>", self.on_key_press)

        self.after_id = None
        self.reset_game()

    def reset_game(self) -> None:
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        center_x = GRID_WIDTH // 2
        center_y = GRID_HEIGHT // 2
        self.snake = [
            (center_x, center_y),
            (center_x - 1, center_y),
            (center_x - 2, center_y),
        ]
        self.direction = (1, 0)
        self.pending_direction = self.direction
        self.food = self.spawn_food()
        self.score = 0
        self.game_over = False

        self.update_status("WASD 控制 | 空格重开")
        self.draw()
        self.schedule_tick()

    def spawn_food(self) -> tuple[int, int]:
        empty_cells = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in self.snake
        ]
        return random.choice(empty_cells)

    def on_key_press(self, event: tk.Event) -> None:
        key = event.keysym.lower()

        if key == "space":
            self.reset_game()
            return

        if self.game_over:
            return

        direction_map = {
            "w": (0, -1),
            "a": (-1, 0),
            "s": (0, 1),
            "d": (1, 0),
        }

        if key not in direction_map:
            return

        next_direction = direction_map[key]
        if next_direction == (-self.direction[0], -self.direction[1]):
            return

        self.pending_direction = next_direction

    def schedule_tick(self) -> None:
        self.after_id = self.root.after(TICK_MS, self.tick)

    def tick(self) -> None:
        if self.game_over:
            return

        self.direction = self.pending_direction
        next_head = (
            self.snake[0][0] + self.direction[0],
            self.snake[0][1] + self.direction[1],
        )

        hit_wall = not (0 <= next_head[0] < GRID_WIDTH and 0 <= next_head[1] < GRID_HEIGHT)
        hit_self = next_head in self.snake[:-1]
        if hit_wall or hit_self:
            self.game_over = True
            self.update_status(f"游戏结束，得分：{self.score} | 按空格重开")
            self.draw()
            return

        self.snake.insert(0, next_head)
        if next_head == self.food:
            self.score += 1
            if len(self.snake) == GRID_WIDTH * GRID_HEIGHT:
                self.game_over = True
                self.update_status(f"你赢了，得分：{self.score} | 按空格重开")
                self.draw()
                return
            self.food = self.spawn_food()
        else:
            self.snake.pop()

        self.update_status(f"得分：{self.score} | WASD 控制 | 空格重开")
        self.draw()
        self.schedule_tick()

    def update_status(self, text: str) -> None:
        self.status_var.set(text)

    def draw(self) -> None:
        self.canvas.delete("all")
        self.draw_grid()
        self.draw_food()
        self.draw_snake()

        if self.game_over:
            self.canvas.create_rectangle(
                80,
                BOARD_HEIGHT // 2 - 44,
                BOARD_WIDTH - 80,
                BOARD_HEIGHT // 2 + 44,
                fill="#000000",
                outline=TEXT_COLOR,
                width=2,
            )
            self.canvas.create_text(
                BOARD_WIDTH // 2,
                BOARD_HEIGHT // 2 - 10,
                text="Game Over",
                fill=TEXT_COLOR,
                font=("Microsoft YaHei UI", 22, "bold"),
            )
            self.canvas.create_text(
                BOARD_WIDTH // 2,
                BOARD_HEIGHT // 2 + 18,
                text="Press Space to Restart",
                fill=TEXT_COLOR,
                font=("Microsoft YaHei UI", 11),
            )

    def draw_grid(self) -> None:
        for x in range(0, BOARD_WIDTH, CELL_SIZE):
            self.canvas.create_line(x, 0, x, BOARD_HEIGHT, fill=GRID_COLOR)
        for y in range(0, BOARD_HEIGHT, CELL_SIZE):
            self.canvas.create_line(0, y, BOARD_WIDTH, y, fill=GRID_COLOR)

    def draw_food(self) -> None:
        x1, y1, x2, y2 = self.cell_bounds(self.food)
        self.canvas.create_oval(
            x1 + 4,
            y1 + 4,
            x2 - 4,
            y2 - 4,
            fill=FOOD_COLOR,
            outline="",
        )

    def draw_snake(self) -> None:
        for index, cell in enumerate(self.snake):
            x1, y1, x2, y2 = self.cell_bounds(cell)
            color = HEAD_COLOR if index == 0 else SNAKE_COLOR
            self.canvas.create_rectangle(
                x1 + 2,
                y1 + 2,
                x2 - 2,
                y2 - 2,
                fill=color,
                outline="",
            )

    @staticmethod
    def cell_bounds(cell: tuple[int, int]) -> tuple[int, int, int, int]:
        x, y = cell
        return (
            x * CELL_SIZE,
            y * CELL_SIZE,
            (x + 1) * CELL_SIZE,
            (y + 1) * CELL_SIZE,
        )


def main() -> None:
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
