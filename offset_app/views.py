from datetime import timedelta
from zoneinfo import ZoneInfo, available_timezones

from django.shortcuts import render
from django.utils import timezone

from .snake import BOARD_SIZE, create_initial_state


def time_offsets(request):
    timezone_name = request.GET.get("timezone", "UTC")
    timezone_choices = build_timezone_choices()
    valid_timezones = {choice["value"] for choice in timezone_choices}
    if timezone_name not in valid_timezones:
        timezone_name = "UTC"

    offset_hours = parse_offset_hours(request.GET.get("offset"))
    base_utc_time = timezone.now().astimezone(ZoneInfo("UTC"))
    selected_zone = ZoneInfo(timezone_name)
    selected_time = base_utc_time.astimezone(selected_zone)
    offset_ahead = selected_time + timedelta(hours=offset_hours)
    offset_before = selected_time - timedelta(hours=offset_hours)
    snake_state = create_initial_state(board_size=BOARD_SIZE)

    context = {
        "current_time": selected_time,
        "current_utc_time": base_utc_time,
        "board_size": BOARD_SIZE,
        "offset_hours": offset_hours,
        "timezone_from_query": "timezone" in request.GET,
        "selected_timezone": timezone_name,
        "timezone_choices": timezone_choices,
        "four_hours_ahead": offset_ahead,
        "four_hours_before": offset_before,
        "initial_state": {
            "snake": list(snake_state.snake),
            "direction": snake_state.direction,
            "food": list(snake_state.food),
            "score": snake_state.score,
            "game_over": snake_state.game_over,
        },
        "live_config": {
            "timezone": timezone_name,
            "offset_hours": offset_hours,
            "server_epoch_ms": int(base_utc_time.timestamp() * 1000),
            "timezone_from_query": "timezone" in request.GET,
        },
    }
    return render(request, "offset_app/time_display.html", context)


def snake_game(request):
    initial_state = create_initial_state(board_size=BOARD_SIZE)
    context = {
        "board_size": BOARD_SIZE,
        "initial_state": {
            "snake": list(initial_state.snake),
            "direction": initial_state.direction,
            "food": list(initial_state.food),
            "score": initial_state.score,
            "game_over": initial_state.game_over,
        },
    }
    return render(request, "offset_app/snake.html", context)


def parse_offset_hours(raw_value):
    try:
        offset_hours = int(raw_value or 4)
    except (TypeError, ValueError):
        return 4
    return min(max(offset_hours, 1), 24)


def build_timezone_choices():
    choices = [{"value": "UTC", "label": "UTC"}]
    for timezone_name in sorted(available_timezones()):
        if timezone_name == "UTC":
            continue
        choices.append(
            {
                "value": timezone_name,
                "label": timezone_name.replace("_", " "),
            }
        )
    return choices
