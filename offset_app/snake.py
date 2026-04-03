from __future__ import annotations

from dataclasses import dataclass
from random import Random


BOARD_SIZE = 12
START_LENGTH = 3

UP = "UP"
DOWN = "DOWN"
LEFT = "LEFT"
RIGHT = "RIGHT"

DIRECTION_VECTORS = {
    UP: (0, -1),
    DOWN: (0, 1),
    LEFT: (-1, 0),
    RIGHT: (1, 0),
}

OPPOSITE_DIRECTIONS = {
    UP: DOWN,
    DOWN: UP,
    LEFT: RIGHT,
    RIGHT: LEFT,
}


@dataclass(frozen=True)
class SnakeState:
    snake: tuple[tuple[int, int], ...]
    direction: str
    food: tuple[int, int]
    score: int = 0
    game_over: bool = False


def create_initial_state(
    board_size: int = BOARD_SIZE,
    rng: Random | None = None,
) -> SnakeState:
    mid = board_size // 2
    snake = ((mid, mid), (mid - 1, mid), (mid - 2, mid))
    food = random_food_position(snake, board_size, rng=rng)
    return SnakeState(snake=snake, direction=RIGHT, food=food)


def normalize_direction(current_direction: str, requested_direction: str | None) -> str:
    if requested_direction not in DIRECTION_VECTORS:
        return current_direction
    if OPPOSITE_DIRECTIONS[current_direction] == requested_direction:
        return current_direction
    return requested_direction


def advance_state(
    state: SnakeState,
    requested_direction: str | None = None,
    board_size: int = BOARD_SIZE,
    rng: Random | None = None,
) -> SnakeState:
    if state.game_over:
        return state

    direction = normalize_direction(state.direction, requested_direction)
    dx, dy = DIRECTION_VECTORS[direction]
    head_x, head_y = state.snake[0]
    new_head = (head_x + dx, head_y + dy)

    if not is_inside_board(new_head, board_size):
        return SnakeState(
            snake=state.snake,
            direction=direction,
            food=state.food,
            score=state.score,
            game_over=True,
        )

    ate_food = new_head == state.food
    body_to_check = state.snake if ate_food else state.snake[:-1]
    if new_head in body_to_check:
        return SnakeState(
            snake=state.snake,
            direction=direction,
            food=state.food,
            score=state.score,
            game_over=True,
        )

    if ate_food:
        new_snake = (new_head,) + state.snake
        if len(new_snake) == board_size * board_size:
            return SnakeState(
                snake=new_snake,
                direction=direction,
                food=new_head,
                score=state.score + 1,
                game_over=True,
            )
        new_food = random_food_position(new_snake, board_size, rng=rng)
        return SnakeState(
            snake=new_snake,
            direction=direction,
            food=new_food,
            score=state.score + 1,
            game_over=False,
        )

    new_snake = (new_head,) + state.snake[:-1]
    return SnakeState(
        snake=new_snake,
        direction=direction,
        food=state.food,
        score=state.score,
        game_over=False,
    )


def random_food_position(
    snake: tuple[tuple[int, int], ...],
    board_size: int = BOARD_SIZE,
    rng: Random | None = None,
) -> tuple[int, int]:
    available_cells = [
        (x, y)
        for y in range(board_size)
        for x in range(board_size)
        if (x, y) not in snake
    ]
    if not available_cells:
        raise ValueError("No available cells for food.")

    chooser = rng or Random()
    return available_cells[chooser.randrange(len(available_cells))]


def is_inside_board(position: tuple[int, int], board_size: int = BOARD_SIZE) -> bool:
    x, y = position
    return 0 <= x < board_size and 0 <= y < board_size
