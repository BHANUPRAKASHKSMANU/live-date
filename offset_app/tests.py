from django.test import TestCase
from django.urls import reverse

from .snake import DOWN, LEFT, RIGHT, UP, SnakeState, advance_state, create_initial_state, random_food_position


class SnakeLogicTests(TestCase):
    def test_initial_state_starts_with_three_segments(self):
        state = create_initial_state(board_size=12)

        self.assertEqual(state.direction, RIGHT)
        self.assertEqual(len(state.snake), 3)
        self.assertNotIn(state.food, state.snake)

    def test_advance_moves_head_forward(self):
        state = SnakeState(
            snake=((5, 5), (4, 5), (3, 5)),
            direction=RIGHT,
            food=(1, 1),
        )

        next_state = advance_state(state, board_size=12)

        self.assertEqual(next_state.snake, ((6, 5), (5, 5), (4, 5)))
        self.assertEqual(next_state.score, 0)
        self.assertFalse(next_state.game_over)

    def test_snake_grows_and_scores_when_it_eats_food(self):
        state = SnakeState(
            snake=((5, 5), (4, 5), (3, 5)),
            direction=RIGHT,
            food=(6, 5),
        )

        next_state = advance_state(state, board_size=12)

        self.assertEqual(next_state.snake, ((6, 5), (5, 5), (4, 5), (3, 5)))
        self.assertEqual(next_state.score, 1)
        self.assertFalse(next_state.game_over)
        self.assertNotIn(next_state.food, next_state.snake)

    def test_wall_collision_sets_game_over(self):
        state = SnakeState(
            snake=((11, 2), (10, 2), (9, 2)),
            direction=RIGHT,
            food=(0, 0),
        )

        next_state = advance_state(state, board_size=12)

        self.assertTrue(next_state.game_over)

    def test_self_collision_sets_game_over(self):
        state = SnakeState(
            snake=((2, 2), (3, 2), (3, 3), (2, 3), (1, 3), (1, 2)),
            direction=RIGHT,
            food=(0, 0),
        )

        next_state = advance_state(state, requested_direction=DOWN, board_size=5)

        self.assertTrue(next_state.game_over)

    def test_food_spawns_in_only_remaining_cell(self):
        snake = (
            (0, 0), (1, 0), (2, 0),
            (0, 1), (1, 1), (2, 1),
            (0, 2), (1, 2),
        )

        food = random_food_position(snake, board_size=3)

        self.assertEqual(food, (2, 2))


class SnakePageTests(TestCase):
    def test_snake_page_renders(self):
        response = self.client.get(reverse("snake_game"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Snake")


class TimeOffsetPageTests(TestCase):
    def test_time_page_renders_with_default_values(self):
        response = self.client.get(reverse("time_offsets"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Timezone Dashboard")
        self.assertContains(response, 'value="4"')
        self.assertContains(response, "UTC")

    def test_time_page_accepts_custom_timezone_and_offset(self):
        response = self.client.get(reverse("time_offsets"), {"timezone": "Asia/Kolkata", "offset": "10"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Asia/Kolkata")
        self.assertContains(response, 'value="10"')

    def test_invalid_offset_falls_back_to_default(self):
        response = self.client.get(reverse("time_offsets"), {"offset": "bad"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'value="4"')
